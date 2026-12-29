"""Testes do pipeline com registros inventados, em uma sessão Spark temporária."""

import copy
import csv

import pytest
from pyspark.errors import PySparkException
from pyspark.sql import functions as F

from src import bronze, conferir_variaveis as cv, contagens, ouro, pipeline, prata
from src.baixar_ibge import gravar_manifesto
from src.config import RAIZ
from src.tabelas import ErroPipeline, ler, ler_sem_spark
from tests.registros import DA_ENTREVISTA, REGISTRO_2013, REGISTRO_2019, montar_registro

CONTEUDO = cv.carregar_variaveis(RAIZ / "config" / "variaveis.yaml")
ITENS = CONTEUDO["derivadas"]["phq9"]["itens"]


def phq9(*codigos):
    return dict(zip(ITENS, codigos, strict=True))


def sem_entrevista(registro, **mudancas):
    return {n: v for n, v in registro.items() if n not in DA_ENTREVISTA} | mudancas


DOMICILIO_FECHADO = {
    "uf": "11", "estrato": "1110011", "upa": "1100001", "domicilio": "0109",
    "ano": "2013", "tipo_entrevista": "02", "renda_domiciliar": "00000000",
}
REGISTROS = {
    2013: [
        REGISTRO_2013,
        REGISTRO_2013 | {"domicilio": "0102", "sexo": "2", "cor_raca": "9",
                         "freq_religiao": "3", "uf": "53", **phq9(*"444444444")},
        # Pensionista: a renda do domicílio vem como um ponto, a marca do SAS.
        REGISTRO_2013 | {"domicilio": "0103", "condicao_domicilio": "17",
                         "componentes_domicilio": ".", "renda_domiciliar": ".",
                         "renda_per_capita": ".", **phq9(*"333331111")},
        # Selecionado que recusou, outro morador e domicílio fechado: não entram.
        sem_entrevista(REGISTRO_2013, domicilio="0104", entrevista_individual="2", peso="."),
        sem_entrevista(REGISTRO_2013, morador="02", selecionado="0"),
        DOMICILIO_FECHADO,
    ],
    2019: [
        REGISTRO_2019 | {"idade": "017", "freq_religiao": "6"},
        REGISTRO_2019 | {"domicilio": "0102", "idade": "018", **phq9(*"433331111")},
        REGISTRO_2019 | {"domicilio": "0103", "idade": "060", "phq3_sono": "9",
                         "apto_responder": "2", "informante": "1"},
        # Peso grande: ocupa o lugar das últimas casas decimais.
        REGISTRO_2019 | {"domicilio": "0104", "apto_responder": "9", "peso": "113277.5123456",
                         "renda_domiciliar": "00000000", "renda_per_capita": "00000000"},
    ],
}


def preparar(config, registros):
    """Grava os arquivos inventados e devolve o conteúdo do YAML ajustado a eles."""
    conteudo = copy.deepcopy(CONTEUDO)
    manifesto = {}
    for numero, linhas in registros.items():
        arquivos = conteudo["anos"][numero]["arquivos"]
        arquivos["registros"] = len(linhas)
        arquivo = config["caminhos"]["brutos"] / arquivos["microdados"]
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_bytes("".join(
            montar_registro(conteudo["anos"][numero], **linha) for linha in linhas
        ).encode("ascii"))
        nome_zip = f"{numero}/{arquivo.parent.name}.zip"
        manifesto[nome_zip] = {"arquivo": nome_zip, "url": f"https://exemplo/{nome_zip}",
                               "baixado_em": "2026-12-29T00:00:00Z", "sha256": "0" * 64}
    gravar_manifesto(config["caminhos"]["manifesto"], manifesto)
    return conteudo


@pytest.fixture(scope="module")
def executado(spark, config_temporaria):
    conteudo = preparar(config_temporaria, REGISTROS)
    pipeline.executar(spark, config_temporaria, conteudo)
    return conteudo


@pytest.fixture(scope="module")
def base(executado, config_temporaria):
    return ler_sem_spark(config_temporaria, "ouro", ouro.BASE).set_index(["ano", "id_pessoa"])


@pytest.fixture(scope="module")
def entrevistas(executado, config_temporaria):
    tabela = ler_sem_spark(config_temporaria, "prata", prata.TABELA)
    return tabela.set_index(["ano", "id_pessoa"])


def pessoa(tabela, ano, domicilio):
    upa = {2013: "1100001", 2019: "110000016"}[ano]
    return tabela.loc[(ano, f"{ano}-{upa}-{domicilio}-01")]


def test_bronze_guarda_tudo_com_ano_e_origem(executado, spark, config_temporaria):
    linhas = ler(spark, config_temporaria, "bronze", bronze.TABELA).collect()

    esperado = {
        (numero, montar_registro(CONTEUDO["anos"][numero], **registro).rstrip("\r\n"))
        for numero, registros in REGISTROS.items() for registro in registros
    }
    assert len(linhas) == 10
    assert {(linha["ano"], linha["registro"]) for linha in linhas} == esperado
    assert {(linha["arquivo"], linha["url"]) for linha in linhas} == {
        (ano["arquivos"]["microdados"], f"https://exemplo/{numero}/{nome}.zip")
        for (numero, ano), nome in zip(
            CONTEUDO["anos"].items(), ("PNS_2013", "PNS_2019_20220525"))
    }


def test_prata_so_tem_quem_deu_entrevista_individual(entrevistas):
    assert len(entrevistas) == 7
    assert sorted(entrevistas.loc[2013].index.str[13:17]) == ["0101", "0102", "0103"]


@pytest.mark.parametrize("item", ITENS)
def test_cada_item_do_phq9_vem_da_propria_pergunta(spark, item):
    codigos = {nome: "1" for nome in ITENS} | {item: "4"}

    linha = prata.montar(em_bronze(spark, 2013, codigos), so_um_ano(2013)).first()

    assert {nome: linha[nome] for nome in ITENS} == {n: 3 if n == item else 0 for n in ITENS}


def test_rotulos_da_participacao_dizem_o_que_o_grupo_e(executado, config_temporaria):
    tabela = ler_sem_spark(config_temporaria, "ouro", ouro.CATEGORIAS)
    rotulos = dict(zip(zip(tabela["variavel"], tabela["valor"]), tabela["rotulo"]))

    assert {c: r for c, r in rotulos.items() if c[0].startswith("participacao_")} == {
        ("participacao_principal", "frequente"): "Pelo menos uma vez por semana",
        ("participacao_principal", "infrequente"): "De 2 a 3 vezes por mês ou menos",
        ("participacao_alternativo", "frequente"): "Pelo menos 2 a 3 vezes por mês",
        ("participacao_alternativo", "infrequente"): "Algumas vezes no ano ou menos",
        ("participacao_alguma_vez", "participa"): "Pelo menos uma vez no ano",
        ("participacao_alguma_vez", "nao_participa"): "Nenhuma vez no ano",
    }


def test_populacao_usa_o_peso_calibrado(executado, config_temporaria):
    tabela = ler_sem_spark(config_temporaria, "ouro", ouro.CONTAGENS)
    populacao = tabela[tabela["medida"] == "na análise: população representada (soma dos pesos)"]

    # 3 x 150 em 2013; 150 + 150 + 113277,51 em 2019. Sem calibração daria 300.
    assert dict(zip(populacao["ano"], populacao["valor"])) == {2013: 450, 2019: 113578}


@pytest.mark.parametrize("registros", [
    [REGISTRO_2013, REGISTRO_2013],
    [REGISTRO_2013 | {"peso": "."}],
], ids=["chave repetida", "sem peso"])
def test_executar_recusa_antes_de_gravar(spark, config_temporaria, registros):
    config = config_recusada(config_temporaria)
    conteudo = preparar(config, {2013: registros, 2019: [REGISTRO_2019]})

    with pytest.raises(ErroPipeline, match="prata"):
        pipeline.executar(spark, config, conteudo)

    assert not spark.catalog.databaseExists(config["esquemas"]["bronze"])


def test_executar_recusa_regra_alterada(spark, config_temporaria):
    conteudo = copy.deepcopy(CONTEUDO)
    conteudo["derivadas"]["phq9"]["corte"] = 11

    with pytest.raises(ErroPipeline, match="corte"):
        pipeline.executar(spark, config_recusada(config_temporaria), conteudo)


def config_recusada(config):
    """Outros esquemas e arquivos, para não mexer no que os demais testes leem."""
    config = copy.deepcopy(config)
    config["esquemas"] = {camada: f"recusa_{camada}" for camada in config["esquemas"]}
    pasta = config["caminhos"]["brutos"].parent / "recusa"
    for nome in ("brutos", "manifesto", "contagens"):
        config["caminhos"][nome] = pasta / nome
    return config


def test_prata_tem_tipos_e_textos_legiveis(entrevistas):
    linha = pessoa(entrevistas, 2013, "0101")
    assert (linha["sexo"], linha["uf"], linha["cor_raca"]) == ("Homem", "Rondônia", "Parda")
    assert linha["freq_religiao"] == "Uma vez por semana"
    assert (linha["idade"], linha["renda_domiciliar"], linha["peso"]) == (40, 1000, 150.0)
    assert pessoa(entrevistas, 2019, "0104")["peso"] == 113277.5123456
    assert linha.isna()["apto_responder"]  # pergunta que só existe em 2019


def test_phq9_soma_pontos_de_0_a_27_com_corte_em_10(entrevistas):
    def resultado(ano, domicilio):
        linha = pessoa(entrevistas, ano, domicilio)
        return linha["phq9_total"], linha["sintomas_depressivos"]

    assert resultado(2013, "0101") == (0, False)
    assert resultado(2013, "0102") == (27, True)
    assert resultado(2013, "0103") == (10, True)
    assert resultado(2019, "0101") == (0, False)
    # 3 + 2 x 4 = 11
    assert resultado(2019, "0102") == (11, True)


def test_phq9_com_item_ignorado_fica_sem_total(entrevistas):
    linha = pessoa(entrevistas, 2019, "0103").isna()

    assert linha["phq3_sono"] and linha["phq9_total"] and linha["sintomas_depressivos"]


@pytest.mark.parametrize(("itens", "total", "sintomas"), [
    ("333321111", 9, False), ("333331111", 10, True),
])
def test_corte_do_phq9(spark, itens, total, sintomas):
    tabela = prata.montar(em_bronze(spark, 2013, phq9(*itens)), so_um_ano(2013)).first()

    assert (tabela["phq9_total"], tabela["sintomas_depressivos"]) == (total, sintomas)


def test_ausentes_viram_nulo_e_renda_zero_continua_zero(base):
    assert pessoa(base, 2013, "0102").isna()["cor_raca"]
    sem_renda = pessoa(base, 2013, "0103").isna()
    assert sem_renda["renda_per_capita"] and sem_renda["faixa_renda"]
    zero = pessoa(base, 2019, "0104")
    assert (zero["renda_per_capita"], zero["faixa_renda"]) == (0, "Até ¼ salário mínimo")


def test_ouro_mantem_menores_de_18_marcados_fora_da_analise(base):
    assert len(base) == 7
    menor, maior = pessoa(base, 2019, "0101"), pessoa(base, 2019, "0102")
    assert (menor["faixa_etaria"], menor["na_analise"]) == ("15 a 17 anos", False)
    assert (maior["faixa_etaria"], maior["na_analise"]) == ("18 a 24 anos", True)
    assert pessoa(base, 2019, "0103")["faixa_etaria"] == "60 anos ou mais"


def test_ouro_agrupa_participacao_regiao_e_escolaridade(base):
    linha = pessoa(base, 2013, "0102")  # de 2 a 3 vezes por mês, Distrito Federal
    assert linha["participacao_principal"] == "infrequente"
    assert linha["participacao_alternativo"] == "frequente"
    assert linha["participacao_alguma_vez"] == "participa"
    assert linha["regiao"] == "Centro-Oeste"
    assert linha["escolaridade_grupo"] == "Médio completo e superior incompleto"
    assert pessoa(base, 2019, "0101")["participacao_alguma_vez"] == "nao_participa"


def test_contagens_por_camada(executado, spark, config_temporaria):
    with open(config_temporaria["caminhos"]["contagens"], encoding="utf-8") as arquivo:
        linhas = list(csv.DictReader(arquivo))
    valores = {(x["camada"], x["ano"], x["medida"]): int(x["valor"]) if x["valor"] else None
               for x in linhas}

    assert valores["bronze", "2013", "registros"] == 6
    assert valores["bronze", "2013", "moradores selecionados"] == 4
    for camada in ("bronze", "prata", "ouro"):
        assert valores[camada, "2013", "entrevistas individuais"] == 3
        assert valores[camada, "2019", "entrevistas individuais"] == 4
    assert valores["prata", "2019", "menos de 18 anos"] == 1
    assert valores["ouro", "2019", "na análise: pessoas"] == 3
    # Uma pessoa sem PHQ-9: de 1 a 9, a contagem fica em branco. Zero continua zero.
    assert valores["ouro", "2019", "na análise: sem PHQ-9"] is None
    assert valores["ouro", "2013", "na análise: sem PHQ-9"] == 0
    # A tabela da ouro e o CSV são a mesma coisa.
    tabela = ler(spark, config_temporaria, "ouro", ouro.CONTAGENS).collect()
    assert {(x["camada"], str(x["ano"]), x["medida"]): x["valor"] for x in tabela} == valores


def test_repetir_o_pipeline_da_o_mesmo_resultado(executado, spark, config_temporaria):
    tabelas = [("bronze", bronze.TABELA), ("prata", prata.TABELA), ("ouro", ouro.BASE),
               ("ouro", ouro.CATEGORIAS), ("ouro", ouro.CONTAGENS)]

    def retrato():
        # Linhas ordenadas e tipos: a ordem dentro do arquivo não é garantida.
        conteudo = {
            nome: sorted(map(repr, ler(spark, config_temporaria, *nome).collect()))
            for nome in tabelas
        }
        return conteudo, config_temporaria["caminhos"]["contagens"].read_bytes()

    antes = retrato()
    pipeline.executar(spark, config_temporaria, executado)

    assert retrato() == antes


# Regras e erros, sem gravar tabelas


def so_um_ano(numero):
    return CONTEUDO | {"anos": {numero: CONTEUDO["anos"][numero]}}


def em_bronze(spark, numero, *mudancas):
    """Tabela no formato da bronze, com um registro para cada conjunto de mudanças."""
    modelo = {2013: REGISTRO_2013, 2019: REGISTRO_2019}[numero]
    linhas = [
        (numero, montar_registro(CONTEUDO["anos"][numero], **(modelo | m)).rstrip("\r\n"))
        for m in mudancas
    ]
    return spark.createDataFrame(linhas, "ano int, registro string")


@pytest.mark.parametrize(("campo", "valor"), [
    ("freq_religiao", "7"), ("phq3_sono", "0"), ("uf", "99"), ("sexo", "3"), ("idade", "4X"),
])
def test_valor_nao_previsto_interrompe(spark, campo, valor):
    tabela = prata.montar(em_bronze(spark, 2013, {campo: valor}), so_um_ano(2013))

    with pytest.raises(PySparkException, match="não previsto|CAST_INVALID_INPUT"):
        tabela.collect()


@pytest.mark.parametrize("numero", [2013, 2019])
def test_quem_respondeu_igual_a_regra_da_conferencia(spark, numero):
    """Compara com a versão em Python puro, em todas as combinações possíveis."""
    outra = {2013: "deficiencia_intelectual", 2019: "apto_responder"}[numero]
    respostas = [
        {"informante": a, outra: b} for a in ("", "1", "2", "3") for b in ("", "1", "2", "9")
    ]
    regras = CONTEUDO["derivadas"]["quem_respondeu"][numero]
    dados = spark.createDataFrame(respostas, f"informante string, {outra} string")

    obtido = dados.select("*", prata.quem_respondeu(regras).alias("quem")).collect()

    assert len(obtido) == 16
    for linha in obtido:
        assert linha["quem"] == cv.quem_respondeu(linha.asDict(), regras)


def test_faixa_de_renda_igual_a_regra_da_conferencia(spark):
    regras = CONTEUDO["derivadas"]
    rotulos = CONTEUDO["anos"][2019]["variaveis"]["faixa_renda"]["categorias"]
    limites = regras["faixas_salario_minimo"]
    casos = [
        (ano, int(limite * salario * pessoas) + soma, pessoas)
        for ano, salario in regras["salario_minimo"].items()
        for limite in limites for pessoas in (1, 3, 7) for soma in (0, 1)
    ]
    dados = spark.createDataFrame(
        casos, "ano int, renda_domiciliar int, componentes_domicilio int")

    obtido = dados.select("*", ouro._faixa_renda(regras, rotulos).alias("faixa")).collect()

    assert len(obtido) == len(casos)
    for ano, renda, pessoas, faixa in obtido:
        codigo = cv.faixa_salario_minimo(renda, pessoas, regras["salario_minimo"][ano], limites)
        assert faixa == rotulos[codigo]


def test_bronze_recusa_registro_faltando_ou_cortado(spark):
    conteudo = so_um_ano(2013)
    inteiro = em_bronze(spark, 2013, {})
    with pytest.raises(ErroPipeline, match="diferentes do previsto"):
        bronze.conferir(inteiro, conteudo)  # 1 registro em vez de 222.385

    conteudo = copy.deepcopy(conteudo)
    conteudo["anos"][2013]["arquivos"]["registros"] = 1
    bronze.conferir(inteiro, conteudo)
    cortado = inteiro.withColumn("registro", F.expr("left(registro, 1483)"))
    with pytest.raises(ErroPipeline, match="1483"):
        bronze.conferir(cortado, conteudo)


def test_contagens_publicadas_nao_isolam_poucas_pessoas():
    linhas = [("ouro", 2013, f"na análise: {medida}", valor) for medida, valor in (
        ("pessoas", 60202), ("40 a 59 anos", 20435), ("sem cor ou raça informada", 3),
        ("sem faixa de renda (não se aplica)", 11), ("sem PHQ-9", 0),
        ("quem respondeu: outra pessoa", 292), ("quem respondeu: não dá para saber", 4))]
    linhas.append(("bronze", 2013, "registros", 6))

    publicadas = [linha[3] for linha in contagens.publicar(linhas, CONTEUDO)]
    assert publicadas == [60202, 20440, None, 10, 0, 292, None, 6]


def test_contagens_recusam_camadas_diferentes():
    camadas = {"bronze": {"entrevistas individuais": 3}, "prata": {"entrevistas individuais": 2}}

    with pytest.raises(ErroPipeline, match="diferentes entre as camadas"):
        contagens._conciliar(2013, camadas)


def test_categorias_do_dicionario_iguais_nos_dois_anos():
    """A ouro usa os textos de 2019; em 2013 eles precisam ser os mesmos."""
    de_2013, de_2019 = (CONTEUDO["anos"][n]["variaveis"] for n in (2013, 2019))

    for nome in ("uf", "cor_raca", "escolaridade", "freq_religiao"):
        assert de_2013[nome]["categorias"] == de_2019[nome]["categorias"]
    assert de_2013["sexo"]["categorias"] == {"1": "Masculino", "2": "Feminino"}
    assert de_2019["sexo"]["categorias"] == CONTEUDO["rotulos"]["sexo"]


def test_faixas_etarias_sem_buraco_e_rotulos_completos():
    regras, rotulos = CONTEUDO["derivadas"], CONTEUDO["rotulos"]
    faixas = list(regras["faixas_etarias"].values())
    assert all(b[0] == a[1] + 1 for a, b in zip(faixas, faixas[1:]))
    assert faixas[0][0] == min(regras["idade_minima_amostra"].values())
    assert regras["idade_minima"] in [minima for minima, _ in faixas]
    for nome, grupos in regras["participacao_religiosa"].items():
        assert rotulos[f"participacao_{nome}"].keys() == grupos.keys()
    for classes in regras["quem_respondeu"].values():
        assert classes.keys() | {"indeterminado"} == rotulos["quem_respondeu"].keys()
