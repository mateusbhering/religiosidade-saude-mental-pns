"""Testes da conferência das variáveis.

Os que leem os arquivos do IBGE são pulados, com aviso, se eles não existirem.
"""

import copy
from collections import Counter
from itertools import chain, combinations

import pytest
import yaml

from src import conferir_variaveis as cv
from src.config import RAIZ, carregar_config

CAMINHOS = carregar_config()["caminhos"]
CONTEUDO = cv.carregar_variaveis(RAIZ / "config" / "variaveis.yaml")
ANOS = CONTEUDO["anos"]
DERIVADAS = CONTEUDO["derivadas"]

por_ano = pytest.mark.parametrize("numero", list(ANOS))

LINHAS_DICIONARIO = [
    ["DICIONÁRIO", "", "", "", "", "", ""],
    ["Posição inicial ", "Tamanho", "Código\nda\nvariável", "Quesito", "", "", ""],
    ["MÓDULO X", "", "", "", "", "", ""],
    [1.0, 2.0, "X001", "X1", "Pergunta\ncom  quebra ", 1.0, "Sim"],
    ["", "", "", "", "", "02", " Não"],
    ["", "", "", "", "", "99 ", "Ignorado"],
    ["", "", "", "", "", "", "Não aplicável"],
    [3.0, "3", "x002 ", "", "Idade", "000 a 130", "Idade (em anos)"],
    [6.0, 14.0, "X003", "", "Peso", "5 dígitos e 8 casas decimais", "Peso"],
    [20.0, 5.0, "X004", "", "Domínio", "", "Nota sem código"],
]
INPUT_SAS = """data X;
INFILE '...' LRECL=24 missover;
@000001     X001      \t$2.   /*Pergunta*/
@00003\tX002\t3.
@000006     X003     \t\t14.8  /*Peso*/
@000020     X004     \t$5.
;"""


# Leitura dos documentos


def test_dicionario_junta_categorias_ausentes_e_faixa():
    lido = cv.interpretar_dicionario(LINHAS_DICIONARIO)

    assert list(lido) == ["X001", "X002", "X003", "X004"]
    assert lido["X001"] == {
        "posicao": 1, "largura": 2, "quesito": "X1", "rotulo": "Pergunta com quebra",
        "categorias": {"01": "Sim", "02": "Não"},
        "ausentes": {"99": "Ignorado", "": "Não aplicável"},
        "faixa": None, "linha": 4,
    }
    assert lido["X002"]["faixa"] == [0, 130]
    assert lido["X004"]["categorias"] == {}


def test_input_sas_le_tipo_largura_e_decimais():
    lido, largura = cv.interpretar_input(INPUT_SAS)

    assert largura == 24
    assert lido["X001"]["texto"] and not lido["X002"]["texto"]
    assert lido["X003"] == {
        "posicao": 6, "largura": 14, "texto": False, "casas_decimais": 8, "linha": 5,
    }


def test_codigo_repetido_e_recusado():
    with pytest.raises(cv.ErroDocumento, match="duas vezes"):
        cv.interpretar_dicionario(LINHAS_DICIONARIO + [LINHAS_DICIONARIO[3]])
    with pytest.raises(cv.ErroDocumento, match="duas vezes"):
        cv.interpretar_input(INPUT_SAS + "\n@25 X001 $1.")


def test_layouts_acusam_buraco_e_posicao_diferente():
    dicionario = cv.interpretar_dicionario(LINHAS_DICIONARIO)
    input_sas, largura = cv.interpretar_input(INPUT_SAS)
    assert cv.comparar_layouts(dicionario, input_sas, largura) == []

    input_sas["X003"]["posicao"] = 7

    erros = " ".join(cv.comparar_layouts(dicionario, input_sas, largura))
    assert "X003: posição ou largura difere" in erros
    assert "X003: começa em 7, esperado 6" in erros


# Comparação do YAML com os documentos


@pytest.fixture
def ano_pequeno():
    return {
        "arquivos": {"largura_registro": 24},
        "variaveis": {
            "resposta": {
                "codigo": "X001", "quesito": "X1", "posicao": 1, "largura": 2,
                "tipo": "categoria", "rotulo": "Pergunta com quebra",
                "categorias": {"01": "Sim", "02": "Não"},
                "ausentes": {"99": "Ignorado", "": "Não aplicável"},
                "linha_dicionario": 4, "linha_input": 3,
            },
        },
    }


def comparar(ano):
    return cv.comparar_documentos(
        ano, cv.interpretar_dicionario(LINHAS_DICIONARIO), *cv.interpretar_input(INPUT_SAS)
    )


def test_yaml_correto_nao_tem_divergencia(ano_pequeno):
    assert comparar(ano_pequeno) == []


@pytest.mark.parametrize(
    ("campo", "valor", "esperado"),
    [
        ("codigo", "X999", "não existe no dicionário"),
        ("posicao", 2, "posicao no YAML é 2"),
        ("largura", 1, "largura no YAML é 1"),
        ("tipo", "inteiro", "tipo de texto"),
        ("rotulo", "Outra pergunta", "rotulo"),
        ("categorias", {"01": "Não", "02": "Sim"}, "categorias"),
        ("ausentes", {}, "ausentes"),
        ("linha_input", 9, "linha_input"),
    ],
)
def test_yaml_errado_e_acusado(ano_pequeno, campo, valor, esperado):
    ano_pequeno["variaveis"]["resposta"][campo] = valor

    assert esperado in " ".join(comparar(ano_pequeno))


# Conteúdo do YAML, sem depender dos dados


def test_codigos_e_posicoes_lidos_a_mao():
    """Valores copiados dos documentos por leitura direta, sem o programa."""
    esperado = {
        2013: {"peso": ("V00291", 1405, 14), "upa": ("UPA_PNS", 10, 7),
               "selecionado": ("V0025", 40, 1), "freq_religiao": ("M019", 551, 1),
               "phq3_sono": ("N010", 560, 1), "phq9_morte": ("N018", 568, 1),
               "escolaridade": ("VDD004A", 1458, 1), "idade": ("C008", 115, 3),
               "deficiencia_intelectual": ("G001", 257, 1)},
        2019: {"peso": ("V00291", 1426, 14), "upa": ("UPA_PNS", 10, 9),
               "selecionado": ("V0025A", 33, 1), "freq_religiao": ("M01901", 556, 1),
               "phq3_sono": ("N010", 564, 1), "phq9_morte": ("N018", 572, 1),
               "escolaridade": ("VDD004A", 1514, 1), "idade": ("C008", 117, 3)},
    }
    for numero, variaveis in esperado.items():
        for nome, valores in variaveis.items():
            var = ANOS[numero]["variaveis"][nome]
            assert (var["codigo"], var["posicao"], var["largura"]) == valores


def test_religiao_tem_as_mesmas_categorias_nos_dois_anos():
    categorias = [ano["variaveis"]["freq_religiao"]["categorias"] for ano in ANOS.values()]

    assert categorias[0] == categorias[1]


@por_ano
def test_agrupamentos_cobrem_cada_categoria_uma_vez(numero):
    codigos = sorted(ANOS[numero]["variaveis"]["freq_religiao"]["categorias"])

    for grupos in DERIVADAS["participacao_religiosa"].values():
        assert sorted(chain.from_iterable(grupos.values())) == codigos


@por_ano
def test_regioes_cobrem_cada_uf_uma_vez(numero):
    codigos = sorted(ANOS[numero]["variaveis"]["uf"]["categorias"])

    assert sorted(chain.from_iterable(DERIVADAS["regiao"].values())) == codigos


@por_ano
def test_phq9_tem_nove_itens_em_ordem(numero):
    itens = DERIVADAS["phq9"]["itens"]
    variaveis = ANOS[numero]["variaveis"]

    assert [int(nome[3]) for nome in itens] == list(range(1, 10))
    assert {variaveis[nome]["codigo"] for nome in itens} == {
        f"N0{n}" for n in range(10, 19)
    }
    for nome in itens:
        assert variaveis[nome]["categorias"].keys() == DERIVADAS["phq9"]["pontos"].keys()


def test_yaml_tem_as_regras_e_variaveis_exigidas():
    assert cv.conferir_regras(CONTEUDO) == []


def _apagar(*nomes):
    def mutar(conteudo):
        for nome in nomes:
            del conteudo["anos"][2013]["variaveis"][nome]
    return mutar


def _regra(*caminho, valor):
    def mutar(conteudo):
        alvo = conteudo["derivadas"]
        for chave in caminho[:-1]:
            alvo = alvo[chave]
        alvo[caminho[-1]] = valor
    return mutar


def _trocar_sono_e_humor(conteudo):
    variaveis = conteudo["anos"][2019]["variaveis"]
    variaveis["phq3_sono"], variaveis["phq2_humor"] = (
        variaveis["phq2_humor"], variaveis["phq3_sono"])


def _aceitar_nove_como_excecao(conteudo):
    conteudo["anos"][2013]["variaveis"]["phq3_sono"]["excecoes_no_dado"] = {"9": "?"}


def _apagar_2013(conteudo):
    del conteudo["anos"][2013]


MUTACOES_DO_YAML = {
    "corte 11": (_regra("phq9", "corte", valor=11), "phq9.corte: no YAML é 11"),
    "pontos sem subtrair 1": (
        _regra("phq9", "pontos", valor={"1": 1, "2": 2, "3": 3, "4": 4}), "phq9.pontos.1"),
    "pontos com o código 9": (_regra("phq9", "pontos", "9", valor=0), "phq9.pontos.9"),
    "oito itens": (
        _regra("phq9", "itens", valor=cv.REGRAS["phq9"]["itens"][:8]), "phq9.itens"),
    "idade mínima 15": (_regra("idade_minima", valor=15), "idade_minima: no YAML é 15"),
    "UF em outra região": (
        _regra("regiao", "Sul", valor=["41", "42", "43", "50"]), "regiao.Sul"),
    "regiões com nomes trocados": (
        _regra("regiao", "Norte", valor=cv.REGRAS["regiao"]["Sul"]), "regiao.Norte"),
    "principal igual ao alternativo": (
        _regra("participacao_religiosa", "principal", "frequente", valor=["1", "2", "3"]),
        "principal.frequente"),
    "principal invertido": (
        _regra("participacao_religiosa", "principal", valor={
            "frequente": ["3", "4", "5", "6"], "infrequente": ["1", "2"]}),
        "principal.infrequente"),
    "salário mínimo de outro ano": (
        _regra("salario_minimo", 2019, valor=954), "salario_minimo.2019"),
    "limite de renda": (
        _regra("faixas_salario_minimo", valor=[0.25, 0.5, 1, 2, 3, 4]), "faixas_salario"),
    "terceiro contado como próprio": (
        _regra("quem_respondeu", 2019, "proprio", valor=[{"apto_responder": ["1", "2"]}]),
        "quem_respondeu.2019.proprio"),
    "sem sexo": (_apagar("sexo"), "2013.sexo: falta"),
    "sem escolaridade": (_apagar("escolaridade"), "2013.escolaridade: falta"),
    "sem cor ou raça": (_apagar("cor_raca"), "2013.cor_raca: falta"),
    "sem as três": (_apagar("sexo", "escolaridade", "cor_raca"), "2013.cor_raca: falta"),
    "sem 2013": (_apagar_2013, "variaveis.2013: falta"),
    "itens do PHQ-9 trocados": (_trocar_sono_e_humor, "2019.phq2_humor"),
    "exceção inventada": (_aceitar_nove_como_excecao, "phq3_sono.excecoes_no_dado"),
}


@pytest.mark.parametrize(
    ("mutar", "esperado"), MUTACOES_DO_YAML.values(), ids=MUTACOES_DO_YAML
)
def test_yaml_adulterado_reprova_o_programa(mutar, esperado, tmp_path, monkeypatch, capsys):
    """Roda o programa inteiro: tem de terminar com erro e dizer onde está o problema."""
    conteudo = copy.deepcopy(CONTEUDO)
    mutar(conteudo)
    adulterado = tmp_path / "variaveis.yaml"
    adulterado.write_text(yaml.safe_dump(conteudo, allow_unicode=True), encoding="utf-8")
    monkeypatch.setattr(
        cv, "carregar_config", lambda: {"caminhos": CAMINHOS | {"variaveis": adulterado}}
    )

    assert cv.main([]) == 1
    assert esperado in capsys.readouterr().out


@por_ano
def test_toda_variavel_tem_regra_de_preenchimento(numero):
    assert set(ANOS[numero]["variaveis"]) <= set(cv.GRUPO_DA_VARIAVEL)


@por_ano
def test_tabela_da_documentacao_esta_atualizada(numero):
    documento = (RAIZ / "docs" / "variaveis.md").read_text(encoding="utf-8")

    assert cv.gerar_tabela(ANOS[numero]) in documento, (
        "rode python -m src.conferir_variaveis --tabela e atualize docs/variaveis.md"
    )


# Conferência dos microdados, com registros inventados


def montar_registro(ano, /, **valores):
    linha = [" "] * ano["arquivos"]["largura_registro"]
    for nome, valor in valores.items():
        var = ano["variaveis"][nome]
        inicio = var["posicao"] - 1
        linha[inicio : inicio + var["largura"]] = valor.rjust(var["largura"])
    return "".join(linha) + "\r\n"


DA_ENTREVISTA = {
    "entrevista_individual": "1", "freq_religiao": "2",
    **{nome: "1" for nome in DERIVADAS["phq9"]["itens"]},
    "peso_sem_calibracao": "100.00000000", "peso": "150.00000000",
    "projecao": "150.00000000", "pos_estrato": "11112",
}
DO_MORADOR = {
    "tipo_entrevista": "01", "selecionado": "1", "morador": "01",
    "condicao_domicilio": "01", "sexo": "1", "idade": "040", "cor_raca": "4",
    "escolaridade": "5", "componentes_domicilio": "02",
}


@pytest.fixture
def registro_2013():
    return DO_MORADOR | DA_ENTREVISTA | dict(
        uf="11", estrato="1110011", upa="1100001", domicilio="0101", ano="2013",
        deficiencia_intelectual="2",
        renda_domiciliar="00001000", renda_per_capita="00000500",
    )


@pytest.fixture
def registro_2019():
    return DO_MORADOR | DA_ENTREVISTA | dict(
        uf="11", estrato="1110011", upa="110000016", domicilio="0101", ano="2019",
        apto_responder="1", faixa_renda="3",
        renda_domiciliar="00001000", renda_per_capita="00000500",
    )


def conferir(numero, *registros):
    ano = copy.deepcopy(ANOS[numero])
    ano["arquivos"]["registros"] = len(registros)
    linhas = [montar_registro(ano, **registro) for registro in registros]
    return cv.conferir_microdados(linhas, numero, ano, DERIVADAS)


@por_ano
def test_registro_valido_passa(numero, request):
    erros, resumo = conferir(numero, request.getfixturevalue(f"registro_{numero}"))

    assert erros == []
    assert resumo["entrevistas individuais"] == 1
    assert resumo["população representada"] == 150


def test_ponto_isolado_conta_como_ausente(registro_2013):
    # Morador que recusou a entrevista individual: em 2013 o peso vem como ponto.
    outro = {n: v for n, v in registro_2013.items() if n not in DA_ENTREVISTA}
    outro |= {"domicilio": "0102", "entrevista_individual": "2",
              "peso": ".       ", "projecao": "."}

    assert conferir(2013, registro_2013, outro)[0] == []


def test_domicilio_sem_entrevista(registro_2013):
    # Em 2013 a renda do domicílio não entrevistado vem como zero, não em branco.
    campos = ("uf", "estrato", "upa", "ano")
    vazio = {nome: registro_2013[nome] for nome in campos}
    vazio |= {"domicilio": "0102", "tipo_entrevista": "03", "renda_domiciliar": "00000000"}

    erros, resumo = conferir(2013, registro_2013, vazio)
    assert erros == []
    assert resumo["renda domiciliar 0 em domicílio sem entrevista"] == 1

    erros, _ = conferir(2013, registro_2013, vazio | {"renda_domiciliar": "00000900"})
    assert "renda_domiciliar: preenchido fora do grupo" in " ".join(erros)


def test_crianca_sem_escolaridade_e_aceita_mas_adulto_nao(registro_2013):
    crianca = {n: v for n, v in registro_2013.items() if n not in DA_ENTREVISTA}
    crianca |= {"morador": "02", "condicao_domicilio": "04", "selecionado": "0",
                "idade": "004", "escolaridade": ""}
    assert conferir(2013, registro_2013, crianca)[0] == []

    erros, _ = conferir(2013, registro_2013, crianca | {"idade": "005"})
    assert "escolaridade: vazio no grupo" in " ".join(erros)


@pytest.mark.parametrize(
    ("campo", "valor", "esperado"),
    [
        ("freq_religiao", "7", "freq_religiao: valor '7' não previsto"),
        ("idade", "131", "idade: valor '131' não previsto"),
        ("idade", "8", "menos de 18 anos"),
        ("idade", "", "idade: vazio no grupo"),
        ("sexo", "", "sexo: vazio no grupo"),
        ("escolaridade", "", "escolaridade: vazio no grupo"),
        ("cor_raca", "", "cor_raca: vazio no grupo"),
        ("deficiencia_intelectual", "", "deficiencia_intelectual: vazio no grupo"),
        ("phq3_sono", "9", "phq3_sono: '9' não é resposta válida"),
        ("phq9_morte", "", "phq9_morte: vazio no grupo"),
        ("freq_religiao", "", "freq_religiao: vazio no grupo"),
        ("entrevista_individual", "2", "peso: preenchido fora do grupo"),
        ("peso", "151.00000000", "peso calibrado não se reconstrói"),
        ("peso", "", "peso: vazio no grupo"),
        ("peso", "0.00000000", "sem valor positivo"),
        ("selecionado", "0", "não foi selecionado"),
        ("uf", "12", "outra UF"),
        ("ano", "2019", "ano de referência"),
        ("renda_per_capita", "00000501", "renda per capita não é"),
        ("renda_per_capita", "", "renda_per_capita: vazio no grupo"),
        ("componentes_domicilio", "00", "componentes_domicilio: valor '00' não previsto"),
        ("condicao_domicilio", "17", "renda_domiciliar: preenchido fora do grupo"),
    ],
)
def test_registro_invalido_e_acusado(registro_2013, campo, valor, esperado):
    erros, _ = conferir(2013, registro_2013 | {campo: valor})

    assert esperado in " ".join(erros)


@pytest.mark.parametrize(
    ("campo", "valor", "esperado"),
    [
        # O dicionário de 2019 prevê o 9, mas ele não vale pontos no PHQ-9.
        ("phq3_sono", "9", "phq3_sono: '9' não é resposta válida"),
        ("idade", "8", "menos de 15 anos"),
        ("sexo", "", "sexo: vazio no grupo"),
        ("escolaridade", "", "escolaridade: vazio no grupo"),
        ("cor_raca", "", "cor_raca: vazio no grupo"),
        ("faixa_renda", "2", "difere de VDF004"),
        ("faixa_renda", "", "faixa_renda: vazio no grupo"),
    ],
)
def test_registro_invalido_de_2019_e_acusado(registro_2019, campo, valor, esperado):
    erros, _ = conferir(2019, registro_2019 | {campo: valor})

    assert esperado in " ".join(erros)


def test_ignorado_em_cor_ou_raca_e_aceito_e_contado(registro_2019):
    erros, resumo = conferir(2019, registro_2019 | {"cor_raca": "9"})

    assert erros == []
    assert resumo["18+: cor ou raça ignorada"] == 1


def test_faixa_de_renda_nao_arredonda():
    limites = DERIVADAS["faixas_salario_minimo"]

    def faixa(renda, componentes):
        return cv.faixa_salario_minimo(renda, componentes, 998, limites)

    # 998 / 4 = 249,50. Com 748 reais para 3 pessoas são 249,33: faixa 1.
    assert faixa(748, 3) == "1"
    # Com 749 são 249,67, acima do limite, embora VDF003 traga 250.
    assert faixa(749, 3) == "2"
    # 1.497 para 3 pessoas são exatos 499 = meio salário: ainda na faixa 2.
    assert (faixa(1497, 3), faixa(1498, 3)) == ("2", "3")
    # 2.995 para 3 são 998,33: faixa 4, embora VDF003 traga 998, um salário exato.
    assert faixa(2995, 3) == "4"
    assert (faixa(0, 1), faixa(4990, 1), faixa(4991, 1)) == ("1", "6", "7")


@pytest.mark.parametrize(
    ("numero", "respostas", "esperado"),
    [
        (2013, {"informante": "1", "deficiencia_intelectual": "1"}, "proprio"),
        (2013, {"informante": "1", "deficiencia_intelectual": "2"}, "proprio"),
        (2013, {"informante": "", "deficiencia_intelectual": "2"}, "proprio"),
        (2013, {"informante": "2", "deficiencia_intelectual": "1"}, "outra_pessoa"),
        (2013, {"informante": "3", "deficiencia_intelectual": "2"}, "outra_pessoa"),
        (2013, {"informante": "", "deficiencia_intelectual": "1"}, "indeterminado"),
        (2019, {"apto_responder": "1", "informante": ""}, "proprio"),
        (2019, {"apto_responder": "2", "informante": "1"}, "outra_pessoa"),
        (2019, {"apto_responder": "2", "informante": "2"}, "outra_pessoa"),
        (2019, {"apto_responder": "9", "informante": ""}, "indeterminado"),
        (2019, {"apto_responder": "", "informante": ""}, "indeterminado"),
        (2019, {"apto_responder": "", "informante": "1"}, "indeterminado"),
    ],
)
def test_quem_respondeu(numero, respostas, esperado):
    assert cv.quem_respondeu(respostas, DERIVADAS["quem_respondeu"][numero]) == esperado


def test_chave_repetida_e_acusada(registro_2013):
    erros, _ = conferir(2013, registro_2013, registro_2013)

    assert "chave de pessoa repetida (1 vez(es))" in erros


# Arquivos do IBGE


def exigir_arquivos(numero, *tipos):
    for tipo in tipos:
        arquivo = CAMINHOS["brutos"] / ANOS[numero]["arquivos"][tipo]
        if not arquivo.exists():
            pytest.skip(f"falta {arquivo.name}: rode python -m src.baixar_ibge")


@por_ano
def test_yaml_confere_com_dicionario_e_input_do_ibge(numero):
    exigir_arquivos(numero, "dicionario", "input_sas")
    dicionario, input_sas, largura = cv.ler_documentos(ANOS[numero], CAMINHOS["brutos"])

    assert cv.comparar_documentos(ANOS[numero], dicionario, input_sas, largura) == []
    assert cv.comparar_layouts(dicionario, input_sas, largura) == []


@por_ano
def test_yaml_confere_com_os_microdados(numero):
    exigir_arquivos(numero, "microdados")
    with cv.abrir_microdados(ANOS[numero], CAMINHOS["brutos"]) as linhas:
        erros, resumo = cv.conferir_microdados(linhas, numero, ANOS[numero], DERIVADAS)

    assert erros == []
    # 2013: tabelas 6 e 7 do plano amostral. 2019: contagem do próprio arquivo.
    esperado = {2013: (64348, 60202), 2019: (94114, 90846)}[numero]
    assert (
        resumo["domicílios com entrevista"], resumo["entrevistas individuais"]
    ) == esperado
    assert resumo["estratos com uma só UPA"] == 0
    # Pessoas de 18 anos ou mais; os mesmos números de docs/variaveis.md.
    esperado = {2013: (59899, 292, 11), 2019: (86853, 1644, 34)}[numero]
    assert tuple(
        resumo[f"18+: respondeu {quem}"]
        for quem in ("proprio", "outra_pessoa", "indeterminado")
    ) == esperado
    if numero == 2013:
        assert resumo["18+: informante preenchido sem deficiência intelectual"] == 208
        assert resumo["18+: das quais, outra pessoa"] == 92
        assert resumo["renda domiciliar 0 em domicílio sem entrevista"] == 16839


@por_ano
def test_so_o_agrupamento_alternativo_reproduz_os_artigos(numero):
    """Compara a distribuição da participação com a publicada; não lê o PHQ-9.

    Fontes: jovens, Tabela 1 de Oliveira e colegas (2024); idosos, Tabela 1 do
    PMC11805524. Testa todos os agrupamentos possíveis das seis categorias.
    """
    exigir_arquivos(numero, "microdados")
    # grupo: (idade mínima, máxima, só aptos, total da amostra, % que participa)
    publicado = {
        2013: {"jovens": (18, 24, False, 7823, 42.5)},
        2019: {"jovens": (18, 24, True, 8047, 39.1), "idosos": (60, 130, False, 22728, 48.5)},
    }[numero]
    nomes = ("entrevista_individual", "idade", "peso", "freq_religiao", "apto_responder")
    variaveis = {n: v for n, v in ANOS[numero]["variaveis"].items() if n in nomes}
    pesos = {grupo: Counter() for grupo in publicado}
    pessoas = {grupo: Counter() for grupo in publicado}
    with cv.abrir_microdados(ANOS[numero], CAMINHOS["brutos"]) as linhas:
        for linha in linhas:
            r = {nome: cv.recortar(linha, var) for nome, var in variaveis.items()}
            if r["entrevista_individual"] != "1":
                continue
            for grupo, (minima, maxima, so_aptos, *_) in publicado.items():
                if minima <= int(r["idade"]) <= maxima and (
                    not so_aptos or r["apto_responder"] == "1"
                ):
                    pesos[grupo][r["freq_religiao"]] += float(r["peso"])
                    pessoas[grupo][r["freq_religiao"]] += 1

    alternativo = tuple(DERIVADAS["participacao_religiosa"]["alternativo"]["frequente"])
    for grupo, (*_, total, percentual) in publicado.items():
        assert pessoas[grupo].total() == total
        reproduzem = [
            codigos
            for tamanho in range(1, 6)
            for codigos in combinations("123456", tamanho)
            if round(100 * sum(pesos[grupo][c] for c in codigos) / pesos[grupo].total(), 1)
            == percentual
        ]
        assert reproduzem == [alternativo]
    if numero == 2019:
        # A tabela dos idosos traz também o número de participantes frequentes.
        assert sum(pessoas["idosos"][c] for c in alternativo) == 10892
