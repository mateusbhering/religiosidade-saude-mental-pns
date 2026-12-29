"""Testes das tabelas geradas pelo pipeline com os microdados do IBGE.

Leem os arquivos Delta sem Spark. São pulados, com aviso, se as tabelas não existirem.
"""

import csv

import pandas as pd
import pytest

from src import bronze, conferir_variaveis as cv, ouro, prata
from src.config import carregar_config
from src.sigilo import contagem_publicavel
from src.tabelas import ler_sem_spark, pasta_local

CONFIG = carregar_config()
CAMINHOS = CONFIG["caminhos"]
CONTEUDO = cv.carregar_variaveis(CAMINHOS["variaveis"])
REGRAS = CONTEUDO["derivadas"]
ITENS = REGRAS["phq9"]["itens"]
# Podem faltar: cor ou raça ignorada e quem não entra na renda do domicílio.
PODEM_FALTAR = {"cor_raca", "faixa_renda", "renda_per_capita"}

por_ano = pytest.mark.parametrize("numero", list(CONTEUDO["anos"]))


def ler(camada, tabela, colunas=None):
    if not pasta_local(CONFIG, camada, tabela).exists():
        pytest.skip(f"falta a tabela {camada}.{tabela}: rode python -m src.pipeline")
    return ler_sem_spark(CONFIG, camada, tabela, colunas)


@pytest.fixture(scope="module")
def entrevistas():
    return ler("prata", prata.TABELA)


@pytest.fixture(scope="module")
def base():
    return ler("ouro", ouro.BASE)


@pytest.fixture(scope="module")
def categorias():
    return ler("ouro", ouro.CATEGORIAS)


# PHQ-9


def test_phq9_entre_0_e_27(entrevistas, base):
    assert entrevistas[ITENS].isin([0, 1, 2, 3]).all(axis=None)
    for tabela in (entrevistas, base):
        assert tabela["phq9_total"].between(0, 27).all()
        assert (tabela["sintomas_depressivos"] == (tabela["phq9_total"] >= 10)).all()
    assert (entrevistas["phq9_total"] == entrevistas[ITENS].sum(axis=1)).all()


# Chaves


def test_chaves_unicas(entrevistas, base):
    chave = ["ano", "uf", "estrato", "upa", "domicilio", "morador"]
    assert entrevistas[chave].notna().all(axis=None)
    assert not entrevistas.duplicated(chave).any()
    # Um selecionado por domicílio.
    assert not entrevistas.duplicated(chave[:-1]).any()
    for tabela in (entrevistas, base):
        assert tabela["id_pessoa"].notna().all()
        assert tabela["id_pessoa"].is_unique
    assert set(base["id_pessoa"]) == set(entrevistas["id_pessoa"])


# Categorias


def test_categorias_validas(base, categorias):
    assert not categorias.duplicated(["variavel", "valor"]).any()
    assert not categorias.duplicated(["variavel", "ordem"]).any()
    de_texto = set(base.select_dtypes("object")) - {"id_pessoa", "estrato", "upa", "pos_estrato"}
    assert set(categorias["variavel"]) == de_texto
    for nome, grupo in categorias.groupby("variavel"):
        # Nenhum valor estranho e nenhuma categoria que nunca aparece.
        assert set(base[nome].dropna()) == set(grupo["valor"]), nome


def test_so_faltam_valores_onde_e_esperado(base):
    faltam = base.isna().sum()
    assert set(faltam[faltam > 0].index) == PODEM_FALTAR


def test_grupos_vem_das_respostas_certas(base):
    """Cada resposta original leva a um grupo só, e ao grupo da regra."""
    textos = CONTEUDO["anos"][2019]["variaveis"]["freq_religiao"]["categorias"]
    for nome, grupos in REGRAS["participacao_religiosa"].items():
        pares = set(zip(base["freq_religiao"], base[f"participacao_{nome}"]))
        assert pares == {(textos[c], g) for g, codigos in grupos.items() for c in codigos}
    assert (base["na_analise"] == (base["idade"] >= 18)).all()


# Contagem por camada


@por_ano
def test_linhas_por_camada(numero, entrevistas, base):
    registros = ler("bronze", bronze.TABELA, ["ano"])
    # 2013: tabela 7 do plano amostral. 2019: contagem do próprio arquivo do IBGE.
    esperado = {2013: (222385, 60202, 60202), 2019: (293726, 90846, 88531)}[numero]

    na_analise = base[base["na_analise"]]
    for tabela, linhas in zip((registros, entrevistas, na_analise), esperado, strict=True):
        assert (tabela["ano"] == numero).sum() == linhas
    assert (base["ano"] == numero).sum() == esperado[1]


def test_contagens_versionadas_estao_atualizadas(base):
    tabela = ler("ouro", ouro.CONTAGENS)
    with open(CAMINHOS["contagens"], encoding="utf-8") as arquivo:
        linhas = [(x["camada"], int(x["ano"]), x["medida"], int(x["valor"]) if x["valor"] else None)
                  for x in csv.DictReader(arquivo)]

    da_tabela = [(*linha[:3], None if pd.isna(linha[3]) else int(linha[3]))
                 for linha in tabela.itertuples(index=False, name=None)]
    assert sorted(linhas, key=lambda x: x[:3]) == sorted(da_tabela, key=lambda x: x[:3])
    valores = {linha[:3]: linha[3] for linha in linhas}
    for ano, grupo in base[base["na_analise"]].groupby("ano"):
        assert valores["ouro", ano, "na análise: pessoas"] == len(grupo)
        for faixa, total in grupo["faixa_etaria"].value_counts().items():
            assert valores["ouro", ano, f"na análise: {faixa}"] == contagem_publicavel(total)


# Pesos e desenho


@por_ano
def test_populacao_representada(numero):
    """Valores conferidos na revisão, a partir do peso calibrado (V00291)."""
    contagens = ler("ouro", ouro.CONTAGENS)
    linha = contagens[(contagens["ano"] == numero)
                      & (contagens["medida"] == "na análise: população representada (soma dos pesos)")]

    assert linha["valor"].item() == {2013: 145572210, 2019: 159171311}[numero]


def test_pesos_sem_nulos_e_positivos(entrevistas, base):
    for tabela in (entrevistas, base):
        for nome in ("peso", "peso_sem_calibracao", "projecao"):
            assert tabela[nome].notna().all()
            assert (tabela[nome] > 0).all()


def test_pesos_somam_a_projecao_de_cada_pos_estrato(base):
    grupos = base.groupby(["ano", "pos_estrato"])
    assert (grupos["projecao"].nunique() == 1).all()
    assert grupos["peso"].sum().to_numpy() == pytest.approx(
        grupos["projecao"].first().to_numpy(), rel=1e-6)


def test_desenho_completo_na_ouro(base):
    desenho = base.groupby("ano").agg(estratos=("estrato", "nunique"), upas=("upa", "nunique"))
    assert desenho.loc[2013].tolist() == [575, 6055]
    assert desenho.loc[2019].tolist() == [574, 8027]
    assert (base.groupby(["ano", "upa"])["estrato"].nunique() == 1).all()
    assert (base.groupby(["ano", "estrato"])["upa"].nunique() >= 2).all()


# Conferência com uma segunda leitura do arquivo do IBGE


@por_ano
def test_ouro_igual_a_leitura_direta_do_microdado(numero, base, entrevistas):
    """Refaz a base em Python puro, com as funções da conferência, e compara tudo."""
    ano = CONTEUDO["anos"][numero]
    if not (CAMINHOS["brutos"] / ano["arquivos"]["microdados"]).exists():
        pytest.skip("faltam os microdados: rode python -m src.baixar_ibge")
    entrevista = ano["variaveis"]["entrevista_individual"]
    with cv.abrir_microdados(ano, CAMINHOS["brutos"]) as linhas:
        esperado = pd.DataFrame(
            _refazer({n: cv.recortar(linha, v) for n, v in ano["variaveis"].items()}, numero)
            for linha in linhas if cv.recortar(linha, entrevista) == "1"
        ).set_index("id_pessoa").sort_index()

    obtido = base[base["ano"] == numero].set_index("id_pessoa").sort_index()

    pd.testing.assert_frame_equal(
        obtido[[c for c in esperado.columns if c not in ITENS]],
        esperado.drop(columns=ITENS), check_dtype=False, check_exact=True)
    # Item a item: dois itens trocados não mudariam o total.
    itens = entrevistas[entrevistas["ano"] == numero].set_index("id_pessoa").sort_index()
    pd.testing.assert_frame_equal(itens[ITENS], esperado[ITENS], check_dtype=False)


def _refazer(r, numero):
    variaveis = CONTEUDO["anos"][numero]["variaveis"]

    def texto(nome):
        return variaveis[nome]["categorias"].get(r[nome])

    def grupo(nome, regra):
        return next(g for g, codigos in regra.items() if r[nome] in codigos)

    idade = int(r["idade"])
    phq9 = sum(int(r[item]) - 1 for item in ITENS)
    tem_renda = r["componentes_domicilio"] != ""
    faixa = tem_renda and cv.faixa_salario_minimo(
        int(r["renda_domiciliar"]), int(r["componentes_domicilio"]),
        REGRAS["salario_minimo"][numero], REGRAS["faixas_salario_minimo"])
    faixas_renda = CONTEUDO["anos"][2019]["variaveis"]["faixa_renda"]["categorias"]
    return {
        "id_pessoa": "-".join((str(numero), r["upa"], r["domicilio"], r["morador"])),
        **{nome: r[nome] for nome in ("estrato", "upa", "pos_estrato")},
        **{nome: float(r[nome]) for nome in ("peso", "peso_sem_calibracao", "projecao")},
        "idade": idade,
        "sexo": {"1": "Homem", "2": "Mulher"}[r["sexo"]],
        **{nome: texto(nome) for nome in ("cor_raca", "escolaridade", "uf", "freq_religiao")},
        "renda_per_capita": float(r["renda_per_capita"]) if tem_renda else None,
        "faixa_renda": faixas_renda[faixa] if tem_renda else None,
        "quem_respondeu": cv.quem_respondeu(r, REGRAS["quem_respondeu"][numero]),
        "phq9_total": phq9,
        # A posição de cada item é conferida pelo código N0.. contra o dicionário.
        **{item: int(r[item]) - 1 for item in ITENS},
        "sintomas_depressivos": phq9 >= 10,
        "na_analise": idade >= 18,
        "faixa_etaria": next(
            f for f, (menor, maior) in REGRAS["faixas_etarias"].items() if menor <= idade <= maior),
        "regiao": grupo("uf", REGRAS["regiao"]),
        "escolaridade_grupo": grupo("escolaridade", REGRAS["escolaridade_grupo"]),
        **{f"participacao_{nome}": grupo("freq_religiao", grupos)
           for nome, grupos in REGRAS["participacao_religiosa"].items()},
    }


def test_faixa_de_renda_igual_a_do_ibge_em_2019(entrevistas, base):
    oficial = entrevistas.query("ano == 2019").set_index("id_pessoa")["faixa_renda_ibge"]
    calculada = base.query("ano == 2019").set_index("id_pessoa")["faixa_renda"]

    pd.testing.assert_series_equal(calculada.sort_index(), oficial.sort_index(), check_names=False)


def test_aptos_de_2019_sao_os_que_responderam_por_si(entrevistas):
    """A comparação com o estudo de jovens usa M00203 = 1; na ouro, é quem_respondeu."""
    de_2019 = entrevistas.query("ano == 2019")

    assert ((de_2019["apto_responder"] == "Sim") == (de_2019["quem_respondeu"] == "proprio")).all()
    jovens = de_2019[de_2019["idade"].between(18, 24)]
    assert (jovens["quem_respondeu"] == "proprio").sum() == 8047
