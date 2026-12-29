"""Confere os arquivos versionados em resultados/ e os números citados nos textos."""

import re

import numpy as np
import pandas as pd
import pytest

from src import analise, investigar_idosos, ouro, resumo, sigilo
from src.config import RAIZ, carregar_config
from src.tabelas import ler_sem_spark, pasta_local

CONFIG = carregar_config()
PASTA = CONFIG["caminhos"]["resultados"]
CSV = {nome: pd.read_csv(PASTA / f"{nome}.csv") for nome in analise.ESQUEMAS}
VALIDACAO = pd.read_csv(PASTA / "validacao_desenho.csv")
IDOSOS = pd.read_csv(PASTA / "investigacao_idosos.csv")
CONTAGENS = pd.read_csv(PASTA / "contagens.csv").set_index(["camada", "ano", "medida"])["valor"]
RESUMO = (PASTA / "resumo.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("nome", analise.ESQUEMAS)
def test_csv_igual_a_ouro(nome):
    if not pasta_local(CONFIG, "ouro", nome).exists():
        pytest.skip(f"falta a tabela ouro.{nome}: rode python -m src.analise")
    gravada, csv = ler_sem_spark(CONFIG, "ouro", nome), CSV[nome]
    textos = [c for c in csv if gravada[c].dtype == object]
    gravada, csv = (
        t.assign(**{c: t[c].astype(object).where(t[c].notna(), "") for c in textos})
        .sort_values([*textos, *(["ano"] if "ano" in t else [])]).reset_index(drop=True)
        for t in (gravada, csv))
    assert list(gravada.columns) == list(csv.columns)
    for coluna in gravada:
        if coluna in textos:
            assert (gravada[coluna] == csv[coluna]).all(), coluna
        else:
            np.testing.assert_allclose(gravada[coluna].astype(float), csv[coluna].astype(float),
                                       rtol=1e-5, err_msg=coluna)


def test_arquivos_versionados_nao_revelam_uma_pessoa():
    """Sem os microdados: só com o que está no repositório."""
    for nome, tabela in CSV.items():
        if "amostra" in tabela and nome != "analise_sensibilidade":
            assert set(tabela["amostra"]) <= set(sigilo.AMOSTRAS), nome
    assert sigilo._conferir_arredondamento(CSV) == []
    tabela = CSV["analise_prevalencia"]
    chave = ["ano", "agrupamento", "participacao", "variavel", "grupo"]
    principal = tabela[tabela["amostra"] == "principal"].set_index(chave)["n"]
    proprio = tabela[tabela["amostra"] == "so_proprio"].set_index(chave)["n"]
    assert len(proprio) > 30
    assert ((principal - proprio).dropna() >= 10).all()


def test_arquivos_de_contagem_nao_revelam_poucas_pessoas():
    """Regressão: contagens.csv trazia as 1 a 9 pessoas sem cor ou raça, e os dois davam restos."""
    assert not CONTAGENS.between(1, 9).any()
    for medida in ("18 a 24 anos", "25 a 39 anos", "40 a 59 anos", "60 anos ou mais",
                   "sem cor ou raça informada", "sem faixa de renda (não se aplica)"):
        valores = CONTAGENS[:, :, f"na análise: {medida}"].dropna()
        assert (valores % 10 == 0).all(), medida
    assert (IDOSOS["n"] % 10 == 0).all()
    assert "n_publicado" not in IDOSOS


def test_nenhum_par_de_partes_publicadas_isola_poucas_pessoas():
    """Com os microdados: refaz cada parte publicada e compara todos os pares."""
    if not pasta_local(CONFIG, "ouro", ouro.BASE).exists():
        pytest.skip("falta a ouro.base_analitica: rode python -m src.pipeline")
    base = ler_sem_spark(CONFIG, "ouro", ouro.BASE)
    assert sigilo.conferir(CSV, base, analise.carregar_plano(CONFIG)) == []


def test_resumo_vem_dos_csvs():
    assert resumo.montar(CSV, analise.carregar_plano(CONFIG)) == RESUMO


def test_total_de_pessoas_igual_ao_do_pipeline():
    tabela = CSV["analise_prevalencia"]
    total = tabela[(tabela["agrupamento"] == "nenhum") & (tabela["variavel"] == "total")]
    for _, linha in total.iterrows():
        def contado(medida):
            return CONTAGENS["ouro", linha["ano"], f"na análise: {medida}"]

        assert linha["n"] == pytest.approx(contado("pessoas"), abs=5)
        assert linha["populacao"] == pytest.approx(
            contado("população representada (soma dos pesos)"), abs=5000)


def test_literatura_reproduzida_menos_a_razao_ajustada():
    tabela = CSV["analise_literatura"]
    tabela = tabela[tabela["filtro_do_artigo"]]
    assert len(tabela) == 25
    assert list(tabela.loc[~tabela["valor_igual"], "medida"]) == ["rp_ajustada"]

    # IC simétrico dos jovens: só dois limites se afastam mais de 0,1 dos publicados.
    jovens = tabela[tabela["estudo"] == "jovens"]
    longe = [
        (linha["ano"], linha["participacao"], lado)
        for _, linha in jovens.iterrows() for lado in ("inf", "sup")
        if abs(round(linha[f"projeto_ic_simetrico_{lado}"], 1)
               - linha[f"publicado_ic_{lado}"]) > 0.101
    ]
    assert longe == [(2013, "frequente", "inf"), (2013, "infrequente", "sup")]


def test_validacao_do_erro_padrao():
    svy = VALIDACAO[VALIDACAO["metodo"] == "svy"]
    assert len(svy) == 32
    assert svy["projeto"].to_numpy() == pytest.approx(svy["outro"].to_numpy(), rel=1e-5)
    assert svy["razao_ep"].to_numpy() == pytest.approx(1, abs=1e-5)

    bootstrap = VALIDACAO[VALIDACAO["metodo"].str.startswith("bootstrap")]
    distancia = (bootstrap["razao_ep"] - 1).abs()
    amarela = bootstrap["grupo"] == "Amarela"
    assert distancia[~amarela].max() < 0.05
    assert distancia[amarela].max() < 0.12


def test_validacao_e_da_analise_atual():
    associacao = CSV["analise_associacao"]
    associacao = associacao[(associacao["amostra"] == "principal")
                            & (associacao["agrupamento"] == "principal")]
    for _, linha in VALIDACAO[VALIDACAO["medida"].str.startswith("log ")].iterrows():
        atual = associacao[(associacao["ano"] == linha["ano"])
                           & (associacao["grupo"] == linha["grupo"])
                           & (associacao["medida"] == linha["medida"].removeprefix("log "))]
        # A tabela publicada tem 2 e 3 casas; a validação, seis algarismos.
        assert atual["estimativa"].item() == pytest.approx(np.exp(linha["projeto"]), abs=0.00501)
        assert atual["erro_padrao"].item() == pytest.approx(linha["ep_projeto"], abs=0.000501)


def test_investigacao_dos_idosos_parte_do_resultado_do_projeto():
    literatura = CSV["analise_literatura"].set_index("medida")["projeto"]
    do_artigo = IDOSOS[IDOSOS["agrupamento"] == "alternativo"].set_index("item")["estimativa"]

    assert do_artigo["sem ajuste"] == pytest.approx(literatura["rp_bruta"], abs=0.00501)
    assert do_artigo["ajuste do projeto"] == pytest.approx(literatura["rp_ajustada"], abs=0.00501)


def test_variaveis_do_artigo_dos_idosos_refeitas_com_as_mesmas_contagens():
    distribuicao = IDOSOS[IDOSOS["tipo"] == "distribuicao_pct"].set_index("item")
    diferentes = distribuicao[~distribuicao["n_igual_ao_artigo"].astype(bool)]
    assert list(diferentes.index) == ["duas doenças ou mais"]
    renda = distribuicao["n"][distribuicao.index.str.startswith("renda")]
    assert list(renda) == [10250, 8900, 3570]  # à dezena; a igualdade usa o n exato
    iguais = distribuicao.drop(index="duas doenças ou mais")
    assert (iguais["estimativa"].round(1) == iguais["publicado"]).all()
    final = IDOSOS[(IDOSOS["agrupamento"] == "alternativo")
                   & (IDOSOS["item"] == investigar_idosos.MODELO_FINAL)].iloc[0]
    assert list(final[["estimativa", "ic_inf", "ic_sup"]]) == pytest.approx(
        [1.21372, 1.07816, 1.36633], abs=1e-5)  # obtidos à parte pelo revisor


def _numeros_com_ic_gerados():
    razoes = IDOSOS[IDOSOS["tipo"] != "distribuicao_pct"]
    gerados = RESUMO + " ".join(
        resumo.com_ic(*(linha[f"{prefixo}{c}"] for c in colunas))
        for _, linha in razoes.iterrows()
        for prefixo, colunas in (("", ("estimativa", "ic_inf", "ic_sup")),
                                 ("inversa", ("", "_ic_inf", "_ic_sup")))
    )
    # As sensibilidades dos subgrupos estão na tabela, mas não no resumo.
    gerados += " ".join(
        resumo.com_ic(
            linha["estimativa"], linha["ic_inf"], linha["ic_sup"],
            1 if linha["medida"] == "diferenca_pp" else 2,
        )
        for _, linha in CSV["analise_associacao"].iterrows()
    )
    gerados += " ".join(
        resumo.com_ic(linha["prevalencia_pct"], linha["ic_inf"], linha["ic_sup"], 1)
        for _, linha in CSV["analise_prevalencia"].iterrows()
    )
    return gerados


def _numeros_com_ic_citados(texto):
    """Extrai 'valor (inf a sup)', aceitando também '%' e prefixo 'IC 95%:'."""
    padrao = (
        r"(-?\d+,\d+)%?\s*\((?:IC(?:\s*de)?\s*95%[:\s]*)?"
        r"(-?\d+,\d+)%?\s*(?:a|[–—])\s*(-?\d+,\d+)%?\)"
    )
    return [f"{v} ({inf} a {sup})" for v, inf, sup in re.findall(padrao, texto)]


def test_numeros_do_texto_saem_dos_resultados():
    """Todo "valor (limite a limite)" de docs/analise.md está nos arquivos gerados."""
    texto = (RAIZ / "docs" / "analise.md").read_text(encoding="utf-8")
    gerados = _numeros_com_ic_gerados()
    # As linhas "publicado" e "projeto" da comparação também estão no resumo.
    citados = _numeros_com_ic_citados(texto)

    assert len(citados) > 30
    assert [numero for numero in citados if numero not in gerados] == []


@pytest.mark.parametrize(("arquivo", "minimo"), [
    ("README.md", 8),
    ("RELATORIO.md", 20),
])
def test_numeros_com_ic_de_readme_e_relatorio_saem_dos_resultados(arquivo, minimo):
    """Todo número com IC do projeto em README.md e RELATORIO.md existe em resultados/.

    No README.md, a seção 'O que a literatura diz' resume estudos externos fora da PNS
    (conferidos à parte em docs/referencias.md) e por isso é excluída desta checagem.
    """
    texto = (RAIZ / arquivo).read_text(encoding="utf-8")
    if arquivo == "README.md":
        texto = re.sub(
            r"\n## O que a literatura diz\n.*?(?=\n## )", "\n", texto, flags=re.DOTALL
        )
    gerados = _numeros_com_ic_gerados()
    citados = _numeros_com_ic_citados(texto)

    assert len(citados) >= minimo
    assert [numero for numero in citados if numero not in gerados] == []


def test_trechos_de_codigo_de_aprenda_existem():
    """Todo bloco Python de APRENDA.md existe nos módulos de src/ e seus ICs em resultados/."""
    texto = (RAIZ / "APRENDA.md").read_text(encoding="utf-8")
    fontes = "\n".join(
        p.read_text(encoding="utf-8") for p in sorted((RAIZ / "src").glob("*.py"))
    )
    blocos = [b.rstrip("\n") for b in re.findall(r"```python\n(.*?)```", texto, flags=re.DOTALL)]
    assert len(blocos) >= 10
    assert [b[:60] for b in blocos if b not in fontes] == []

    gerados = _numeros_com_ic_gerados()
    citados = _numeros_com_ic_citados(texto)
    assert [numero for numero in citados if numero not in gerados] == []


def test_afirmacoes_do_texto_sobre_os_testes():
    testes = CSV["analise_testes"]
    idade = testes[(testes["variavel"] == "faixa_etaria") & (testes["desfecho"] == "sintomas")]
    principal = idade[idade["amostra"] == "principal"]
    # 3 cortes x 2 anos x 3 contas, mais a comparação das RP de modelos separados.
    assert len(principal) == 20 and (principal["p_valor"] < 0.05).all()
    separado = principal[principal["modelo"] == "ajustado_separado"].set_index("ano")["p_valor"]
    assert separado.to_dict() == {2013: 0.0425, 2019: 0.00446}
    proprio = idade[(idade["amostra"] == "so_proprio") & (idade["ano"] == 2019)
                    & (idade["escala"] == "razao")].set_index("modelo")["p_valor"].round(3)
    assert proprio.to_dict() == {"bruto": 0.084, "ajustado": 0.031}

    outras = testes[(testes["agrupamento"] == "principal") & testes["q_valor"].notna()]
    assert (outras[outras["desfecho"] == "sintomas"]["q_valor"] > 0.05).all()
    phq9 = outras[(outras["desfecho"] == "phq9") & (outras["modelo"] == "ajustado")
                  & (outras["q_valor"] < 0.05)]
    assert set(zip(phq9["ano"], phq9["variavel"])) == {
        (2019, v) for v in ("faixa_renda", "escolaridade_grupo", "cor_raca", "regiao")}

    participa = CSV["analise_prevalencia"]
    participa = participa[(participa["amostra"] == "principal") & (participa["ano"] == 2019)
                          & (participa["agrupamento"] == "principal")
                          & (participa["participacao"] == "frequente")]
    parte = participa.set_index("grupo")["participacao_pct"].round(1)
    assert (parte["Mulher"], parte["Homem"]) == (43.0, 31.3)


# As afirmações principais, cada uma com a chave da linha de onde sai:
# ano, variável, grupo, medida, "estimativa (IC)", e p e q como aparecem no texto.
AFIRMACOES = [
    (2013, "total", "Todos", "rp_bruta", "1,10 (1,00 a 1,21)", "p = 0,049", None),
    (2013, "total", "Todos", "rp_ajustada", "0,98 (0,89 a 1,08)", None, None),
    (2019, "total", "Todos", "rp_bruta", "0,99 (0,92 a 1,06)", "p = 0,775", None),
    (2019, "total", "Todos", "rp_ajustada", "0,89 (0,83 a 0,95)", None, None),
    (2013, "faixa_etaria", "60 anos ou mais", "rp_ajustada", "0,78 (0,64 a 0,95)", None, "q = 0,105"),
    (2019, "faixa_etaria", "60 anos ou mais", "rp_ajustada", "0,72 (0,63 a 0,83)", None, "q < 0,001"),
    (2019, "faixa_etaria", "60 anos ou mais", "diferenca_pp", "-2,2 (-3,5 a -0,8)", None, "q = 0,051"),
    (2013, "faixa_etaria", "18 a 24 anos", "rp_bruta", "1,37 (1,03 a 1,82)", None, None),
    (2013, "regiao", "Norte", "rp_bruta", "1,42 (1,15 a 1,75)", None, None),
    (2019, "faixa_renda", "Até ¼ salário mínimo", "rp_bruta", "1,37 (1,13 a 1,67)", None, None),
]


@pytest.mark.parametrize("afirmacao", AFIRMACOES, ids=lambda a: "-".join(map(str, a[:4])))
def test_afirmacao_principal_sai_da_linha_certa(afirmacao):
    ano, variavel, grupo, medida, valor, p, q = afirmacao
    tabela = CSV["analise_associacao"]
    linha = tabela[(tabela["ano"] == ano) & (tabela["amostra"] == "principal")
                   & (tabela["agrupamento"] == "principal") & (tabela["desfecho"] == "sintomas")
                   & (tabela["variavel"] == variavel) & (tabela["grupo"] == grupo)
                   & (tabela["medida"] == medida)]
    assert len(linha) == 1
    linha = linha.iloc[0]
    assert resumo.com_ic(linha["estimativa"], linha["ic_inf"], linha["ic_sup"],
                         1 if medida == "diferenca_pp" else 2) == valor
    assert p is None or resumo.p_com_sinal(linha["p_valor"]) == p
    assert q is None or resumo.p_com_sinal(linha["q_valor"], "q") == q
    relatorio = (RAIZ / "RELATORIO.md").read_text(encoding="utf-8")
    for trecho in (valor, p, q):
        assert trecho is None or trecho in relatorio


def test_q_dos_idosos_esta_ligado_a_medida_certa():
    """Regressão: o q < 0,001 da RP ajustada aparecia junto da diferença bruta."""
    relatorio = (RAIZ / "RELATORIO.md").read_text(encoding="utf-8")
    assert re.search(r"RP ajustada de 2019 resiste \(`q < 0,001`\), mas a de 2013 não "
                     r"\(`q = 0,105`\), e a diferença bruta de 2019 .{0,20}\(`q = 0,051`\)", relatorio)
    leia = (RAIZ / "README.md").read_text(encoding="utf-8")
    assert "Só a de 2019 resiste" in leia and "em 2013, q = 0,105" in leia


def test_subgrupos_que_resistem_a_correcao():
    tabela = CSV["analise_associacao"]
    tabela = tabela[(tabela["amostra"] == "principal") & (tabela["agrupamento"] == "principal")
                    & (tabela["desfecho"] == "sintomas") & (tabela["q_valor"] < 0.05)]
    ajustada = tabela[tabela["medida"] == "rp_ajustada"]
    assert set(zip(ajustada["ano"], ajustada["grupo"])) == {
        (2019, "60 anos ou mais"), (2019, "Mais de 1 até 2 salários mínimos"),
        (2019, "Médio completo e superior incompleto"), (2019, "Branca")}
    assert (ajustada["estimativa"] < 1).all()
    bruta = tabela[(tabela["medida"] == "rp_bruta") & (tabela["estimativa"] > 1)]
    assert set(zip(bruta["ano"], bruta["grupo"])) == {
        (2013, "Norte"), (2019, "Até ¼ salário mínimo")}


def test_entre_18_e_59_anos_nada_na_razao_ajustada():
    tabela = CSV["analise_associacao"]
    faixas = tabela[(tabela["amostra"] == "principal") & (tabela["agrupamento"] == "principal")
                    & (tabela["variavel"] == "faixa_etaria") & (tabela["medida"] == "rp_ajustada")
                    & (tabela["grupo"] != "60 anos ou mais")]
    assert len(faixas) == 6 and (faixas["p_valor"] > 0.05).all()  # o IC publicado é arredondado


def test_literatura_24_de_25_valores_e_so_5_intervalos():
    tabela = CSV["analise_literatura"]
    tabela = tabela[tabela["filtro_do_artigo"]]
    assert (len(tabela), tabela["valor_igual"].sum(), tabela["ic_igual"].sum()) == (25, 24, 5)
    relatorio = (RAIZ / "RELATORIO.md").read_text(encoding="utf-8")
    assert "das 25 estimativas pontuais comparadas, 24" in relatorio
    assert "idênticos em só 5 das 25" in relatorio


def test_afirmacoes_do_texto_sobre_a_sensibilidade():
    sintese = CSV["analise_sensibilidade"].set_index(["amostra", "conjunto", "medida"])
    faixas = sintese.xs("total e faixas etárias", level="conjunto")
    for amostra in ("ajuste_fino", "sem_pos_estratificacao", "sem_maior_peso"):
        assert (faixas.loc[amostra]["maior_mudanca"] <= 0.03).all()
    associacao = CSV["analise_associacao"]
    indigenas = associacao[(associacao["grupo"] == "Indígena") & (associacao["ano"] == 2013)
                           & (associacao["agrupamento"] == "principal")
                           & (associacao["medida"] == "rp_ajustada")]
    assert indigenas.set_index("amostra").loc[
        ["principal", "ajuste_fino"], "estimativa"].tolist() == [0.81, 1.21]
    # A RP bruta de 2013 está na fronteira de 0,05.
    total = associacao[(associacao["variavel"] == "total") & (associacao["ano"] == 2013)
                       & (associacao["agrupamento"] == "principal")
                       & (associacao["medida"] == "rp_bruta")].set_index("amostra")["p_valor"]
    assert total["principal"] == 0.0494 and total["sem_pos_estratificacao"] == 0.0522
