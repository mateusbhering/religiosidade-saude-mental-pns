"""Confere config/variaveis.yaml contra a documentação e os microdados da PNS.

Uso:
    python -m src.conferir_variaveis            confere documentos e microdados
    python -m src.conferir_variaveis --tabela   imprime as tabelas de docs/variaveis.md

Primeiro confere as regras analíticas e as variáveis exigidas contra a cópia guardada
neste arquivo; se algo mudou, para aí. Depois, para cada ano, faz três conferências:

1. o YAML contra o dicionário (.xls): posição, largura, texto, categorias;
2. o YAML contra o arquivo de leitura SAS: posição, largura, tipo, decimais;
3. o YAML contra os microdados: valores observados, preenchimento, chaves, pesos
   e renda.

Termina com código 1 se houver qualquer divergência.
"""

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

from src.config import carregar_config

# Descrições que o dicionário usa para valores sem informação.
DESCRICOES_AUSENTE = {"Não aplicável", "Ignorado", "Não informado"}
# Nos microdados, a falta de valor é um campo em branco ou, nas variáveis
# numéricas de 2013, um ponto isolado (o "missing" do SAS).
MARCAS_VAZIO = {"", "."}
CODIFICACAO = "latin-1"

# Regras analíticas

# Cópia das regras de config/variaveis.yaml. A repetição é proposital: uma troca
# acidental no YAML (corte 11 no lugar de 10) não daria erro em nenhum outro lugar.
ITENS_PHQ9 = {
    "phq1_interesse": "N012", "phq2_humor": "N016", "phq3_sono": "N010",
    "phq4_energia": "N011", "phq5_apetite": "N014", "phq6_fracasso": "N017",
    "phq7_concentracao": "N013", "phq8_movimento": "N015", "phq9_morte": "N018",
}
REGRAS = {
    "idade_minima": 18,
    "idade_minima_amostra": {2013: 18, 2019: 15},
    "faixas_etarias": {
        "15 a 17 anos": [15, 17], "18 a 24 anos": [18, 24], "25 a 39 anos": [25, 39],
        "40 a 59 anos": [40, 59], "60 anos ou mais": [60, 130],
    },
    "escolaridade_grupo": {
        "Sem instrução e fundamental incompleto": ["1", "2"],
        "Fundamental completo e médio incompleto": ["3", "4"],
        "Médio completo e superior incompleto": ["5", "6"],
        "Superior completo": ["7"],
    },
    "regiao": {
        "Norte": ["11", "12", "13", "14", "15", "16", "17"],
        "Nordeste": ["21", "22", "23", "24", "25", "26", "27", "28", "29"],
        "Sudeste": ["31", "32", "33", "35"],
        "Sul": ["41", "42", "43"],
        "Centro-Oeste": ["50", "51", "52", "53"],
    },
    "salario_minimo": {2013: 678, 2019: 998},
    "faixas_salario_minimo": [0.25, 0.5, 1, 2, 3, 5],
    "quem_respondeu": {
        2013: {
            "proprio": [
                {"informante": ["1"]},
                {"informante": [""], "deficiencia_intelectual": ["2"]},
            ],
            "outra_pessoa": [{"informante": ["2", "3"]}],
        },
        2019: {
            "proprio": [{"apto_responder": ["1"], "informante": [""]}],
            "outra_pessoa": [{"apto_responder": ["2"], "informante": ["1", "2"]}],
        },
    },
    "phq9": {
        "itens": list(ITENS_PHQ9),
        "pontos": {"1": 0, "2": 1, "3": 2, "4": 3},
        "corte": 10,
    },
    "participacao_religiosa": {
        "principal": {"frequente": ["1", "2"], "infrequente": ["3", "4", "5", "6"]},
        "alternativo": {"frequente": ["1", "2", "3"], "infrequente": ["4", "5", "6"]},
        "alguma_vez": {"participa": ["1", "2", "3", "4", "5"], "nao_participa": ["6"]},
    },
}

# Variáveis que cada ano precisa ter, com o código do IBGE.
_NOS_DOIS_ANOS = {
    "uf": "V0001", "estrato": "V0024", "upa": "UPA_PNS", "domicilio": "V0006_PNS",
    "tipo_entrevista": "V0015", "ano": "V0020", "morador": "C00301",
    "condicao_domicilio": "C004", "sexo": "C006", "idade": "C008", "cor_raca": "C009",
    "escolaridade": "VDD004A", "entrevista_individual": "M001", **ITENS_PHQ9,
    "peso_sem_calibracao": "V0029", "peso": "V00291", "projecao": "V00292",
    "pos_estrato": "V00293", "componentes_domicilio": "VDC001",
    "renda_domiciliar": "VDF002", "renda_per_capita": "VDF003",
}
VARIAVEIS = {
    2013: _NOS_DOIS_ANOS | {
        "selecionado": "V0025", "deficiencia_intelectual": "G001",
        "informante": "M003", "freq_religiao": "M019",
    },
    2019: _NOS_DOIS_ANOS | {
        "selecionado": "V0025A", "apto_responder": "M00203", "informante": "M00302",
        "freq_religiao": "M01901", "faixa_renda": "VDF004",
    },
}
# Únicos valores fora do dicionário aceitos nos dados.
EXCECOES = {(2013, "renda_domiciliar"): {"00000000"}, (2013, "renda_per_capita"): {"00000000"}}

# Quem deve ter cada campo preenchido. Fora do grupo, o campo tem de estar vazio.
PREENCHIMENTO = {
    "todos os registros": (
        "uf", "estrato", "upa", "domicilio", "tipo_entrevista", "ano"),
    "moradores": (
        "morador", "selecionado", "condicao_domicilio", "sexo", "idade", "cor_raca",
        "deficiencia_intelectual"),
    "moradores de 5 anos ou mais": ("escolaridade",),
    "moradores que entram na renda do domicílio": (
        "componentes_domicilio", "renda_domiciliar", "renda_per_capita", "faixa_renda"),
    "entrevistas individuais": (
        "peso_sem_calibracao", "peso", "projecao", "pos_estrato", "freq_religiao",
        *ITENS_PHQ9),
}
# Podem faltar dentro do grupo, mas não aparecer fora dele.
PREENCHIMENTO_PARCIAL = {
    "moradores selecionados": ("entrevista_individual",),
    "entrevistas individuais": ("informante", "apto_responder"),
}
GRUPO_DA_VARIAVEL = {
    nome: (grupo, obrigatorio)
    for obrigatorio, grupos in ((True, PREENCHIMENTO), (False, PREENCHIMENTO_PARCIAL))
    for grupo, nomes in grupos.items()
    for nome in nomes
}
# Na entrevista individual, precisam de resposta: "Ignorado" não serve. Em cor ou
# raça o "Ignorado" existe, é aceito e contado.
EXIGEM_RESPOSTA = ("sexo", "escolaridade", "freq_religiao", *ITENS_PHQ9)


class ErroDocumento(Exception):
    """O dicionário ou o input SAS não tem o formato esperado."""


def carregar_variaveis(arquivo):
    """Lê o YAML das variáveis."""
    return yaml.safe_load(Path(arquivo).read_text(encoding="utf-8"))


def limpar(texto):
    """Junta espaços repetidos e quebras de linha."""
    return re.sub(r"\s+", " ", str(texto)).strip()


def conferir_regras(conteudo):
    """Compara as regras e a lista de variáveis do YAML com a cópia deste arquivo."""
    erros = []
    _comparar("leitura.codificacao", conteudo["leitura"]["codificacao"], CODIFICACAO, erros)
    _comparar("leitura.marcas_vazio", set(conteudo["leitura"]["marcas_vazio"]),
              MARCAS_VAZIO, erros)
    _comparar("derivadas", conteudo["derivadas"], REGRAS, erros)
    codigos = {
        numero: {nome: var.get("codigo") for nome, var in ano["variaveis"].items()}
        for numero, ano in conteudo["anos"].items()
    }
    _comparar("variaveis", codigos, VARIAVEIS, erros)
    for numero, ano in conteudo["anos"].items():
        for nome, var in ano["variaveis"].items():
            _comparar(f"{numero}.{nome}.excecoes_no_dado",
                      set(var.get("excecoes_no_dado", {})),
                      EXCECOES.get((numero, nome), set()), erros)
    return erros


def _comparar(caminho, no_yaml, esperado, erros):
    if isinstance(no_yaml, dict) and isinstance(esperado, dict):
        for chave in [*esperado, *(c for c in no_yaml if c not in esperado)]:
            if chave not in no_yaml:
                erros.append(f"{caminho}.{chave}: falta no YAML")
            elif chave not in esperado:
                erros.append(f"{caminho}.{chave}: não previsto")
            else:
                _comparar(f"{caminho}.{chave}", no_yaml[chave], esperado[chave], erros)
    elif no_yaml != esperado:
        erros.append(f"{caminho}: no YAML é {no_yaml!r}, esperado {esperado!r}")


# Leitura dos documentos


def ler_dicionario(arquivo, aba):
    """Lê o dicionário .xls e devolve {código: descrição da variável}."""
    # Importado aqui: o pipeline usa este módulo sem precisar do leitor de .xls.
    import xlrd

    planilha = xlrd.open_workbook(arquivo).sheet_by_name(aba)
    return interpretar_dicionario(
        planilha.row_values(linha) for linha in range(planilha.nrows)
    )


def interpretar_dicionario(linhas):
    """Interpreta as linhas: posição, tamanho, código, nº, texto, tipo, descrição.

    A linha com código abre uma variável; as seguintes, sem código, trazem as
    demais categorias. Títulos de módulo ocupam só a primeira coluna.
    """
    variaveis = {}
    atual = None
    for numero, celulas in enumerate(linhas, start=1):
        posicao, largura, codigo, quesito, texto, tipo, descricao = celulas[:7]
        codigo = limpar(codigo).upper()  # o SAS não diferencia maiúsculas
        if codigo and _inteiro(posicao) is not None:
            if codigo in variaveis:
                raise ErroDocumento(f"{codigo} aparece duas vezes no dicionário")
            atual = variaveis[codigo] = {
                "posicao": _inteiro(posicao),
                "largura": _inteiro(largura),
                "quesito": limpar(quesito),
                "rotulo": limpar(texto),
                "categorias": {},
                "ausentes": {},
                "faixa": None,
                "linha": numero,
            }
        elif limpar(posicao):
            atual = None  # título de módulo ou cabeçalho
        if atual is not None:
            _acrescentar_valor(atual, tipo, limpar(descricao))
    return variaveis


def _acrescentar_valor(variavel, tipo, descricao):
    valor = _inteiro(tipo)
    texto = limpar(tipo)
    if valor is not None:
        # O Excel guarda 1.0; no microdado o código tem zeros à esquerda.
        codigo = str(valor).zfill(variavel["largura"])
    elif not texto and descricao in DESCRICOES_AUSENTE:
        codigo = ""
    else:
        faixa = re.fullmatch(r"(\d+) a (\d+)", texto)
        if faixa:
            variavel["faixa"] = [int(faixa[1]), int(faixa[2])]
        return
    destino = "ausentes" if descricao in DESCRICOES_AUSENTE else "categorias"
    variavel[destino][codigo] = descricao


def _inteiro(celula):
    """Converte 3.0, "3" ou "03" em 3; devolve None para qualquer outro texto."""
    achado = re.fullmatch(r"(\d+)(\.0)?", limpar(celula))
    return int(achado[1]) if achado else None


def ler_input_sas(arquivo):
    """Lê o arquivo de leitura SAS: ({código: formato}, largura do registro)."""
    return interpretar_input(Path(arquivo).read_text(encoding=CODIFICACAO))


def interpretar_input(texto):
    variaveis = {}
    for numero, linha in enumerate(texto.splitlines(), start=1):
        achado = re.match(r"\s*@(\d+)\s+(\w+)\s+(\$?)\s*(\d+)\.(\d*)", linha)
        if not achado:
            continue
        posicao, codigo, cifrao, largura, decimais = achado.groups()
        codigo = codigo.upper()
        if codigo in variaveis:
            raise ErroDocumento(f"{codigo} aparece duas vezes no input SAS")
        variaveis[codigo] = {
            "posicao": int(posicao),
            "largura": int(largura),
            "texto": bool(cifrao),
            "casas_decimais": int(decimais or 0),
            "linha": numero,
        }
    registro = re.search(r"LRECL=(\d+)", texto)
    if not registro or not variaveis:
        raise ErroDocumento("O input SAS não tem LRECL ou variáveis")
    return variaveis, int(registro[1])


# Conferência com os documentos


def comparar_documentos(ano, dicionario, input_sas, largura_registro):
    """Compara as variáveis do YAML com os dois documentos.

    Devolve a lista de divergências; vazia quando tudo confere.
    """
    erros = []

    def exigir(nome, campo, no_yaml, no_documento, fonte):
        if no_yaml != no_documento:
            erros.append(
                f"{nome}: {campo} no YAML é {no_yaml!r}, no {fonte} é {no_documento!r}"
            )

    exigir("arquivo", "largura_registro", ano["arquivos"]["largura_registro"],
           largura_registro, "input SAS")
    for nome, var in ano["variaveis"].items():
        codigo = var["codigo"]
        no_dic, no_sas = dicionario.get(codigo), input_sas.get(codigo)
        if no_dic is None or no_sas is None:
            falta = "dicionário" if no_dic is None else "input SAS"
            erros.append(f"{nome}: {codigo} não existe no {falta}")
            continue
        for campo in ("posicao", "largura", "rotulo"):
            exigir(nome, campo, var[campo], no_dic[campo], "dicionário")
        exigir(nome, "quesito", var.get("quesito", ""), no_dic["quesito"], "dicionário")
        exigir(nome, "faixa", var.get("faixa"), no_dic["faixa"], "dicionário")
        for campo in ("categorias", "ausentes"):
            exigir(nome, campo, var.get(campo, {}), no_dic[campo], "dicionário")
        exigir(nome, "linha_dicionario", var["linha_dicionario"], no_dic["linha"],
               "dicionário")
        for campo in ("posicao", "largura"):
            exigir(nome, campo, var[campo], no_sas[campo], "input SAS")
        exigir(nome, "casas_decimais", var.get("casas_decimais", 0),
               no_sas["casas_decimais"], "input SAS")
        exigir(nome, "tipo de texto", var["tipo"] in ("texto", "categoria"),
               no_sas["texto"], "input SAS")
        exigir(nome, "linha_input", var["linha_input"], no_sas["linha"], "input SAS")
    return erros


def comparar_layouts(dicionario, input_sas, largura_registro):
    """Compara o dicionário inteiro com o input inteiro, inclusive o que não é usado.

    Também confere se as variáveis cobrem o registro sem buraco nem sobreposição.
    """
    erros = [
        f"{codigo}: só existe em um dos documentos"
        for codigo in sorted(dicionario.keys() ^ input_sas.keys())
    ]
    for codigo in dicionario.keys() & input_sas.keys():
        a, b = dicionario[codigo], input_sas[codigo]
        if (a["posicao"], a["largura"]) != (b["posicao"], b["largura"]):
            erros.append(f"{codigo}: posição ou largura difere entre os documentos")
    esperada = 1
    for codigo, var in sorted(input_sas.items(), key=lambda par: par[1]["posicao"]):
        if var["posicao"] != esperada:
            erros.append(f"{codigo}: começa em {var['posicao']}, esperado {esperada}")
        esperada = var["posicao"] + var["largura"]
    if esperada - 1 != largura_registro:
        erros.append(f"as variáveis somam {esperada - 1}, e o LRECL é {largura_registro}")
    return erros


# Conferência com os microdados


def recortar(linha, var):
    """Extrai o valor de uma variável; devolve "" quando não há informação."""
    valor = linha[var["posicao"] - 1 : var["posicao"] - 1 + var["largura"]].strip()
    return "" if valor in MARCAS_VAZIO else valor


def valor_previsto(valor, var):
    """Diz se o valor está nas categorias, nos ausentes ou na faixa do YAML.

    Só confere o dicionário. Se o valor serve como resposta é outra pergunta: ver
    _conferir_preenchimento e _conferir_respostas.
    """
    if valor == "" or valor in var.get("excecoes_no_dado", {}):
        return True
    if valor in var.get("categorias", {}) or valor in var.get("ausentes", {}):
        return True
    if var.get("faixa"):
        minimo, maximo = var["faixa"]
        return valor.isdigit() and minimo <= int(valor) <= maximo
    if var.get("categorias"):
        return False
    if var["tipo"] == "decimal":
        # Um número grande ocupa o lugar das últimas casas decimais.
        return re.fullmatch(rf"\d+\.\d{{1,{var['casas_decimais']}}}", valor) is not None
    return valor.isdigit()


def conferir_microdados(linhas, numero_ano, ano, derivadas):
    """Percorre o microdado e devolve (divergências, resumo com contagens).

    Não cruza religião com sintomas depressivos: só confere valores e pesos.
    """
    variaveis, arquivos = ano["variaveis"], ano["arquivos"]
    largura = arquivos["largura_registro"]
    fora, contagem = Counter(), Counter()
    chaves, estrato_da_upa, upas_do_estrato = set(), {}, defaultdict(set)
    pesos, soma_bruta = [], Counter()

    for linha in linhas:
        linha = linha.rstrip("\r\n")
        contagem["registros"] += 1
        if len(linha) != largura:
            fora[f"registro com largura diferente de {largura}"] += 1
            continue
        r = {nome: recortar(linha, var) for nome, var in variaveis.items()}
        for nome, valor in r.items():
            if not valor_previsto(valor, variaveis[nome]):
                fora[f"{nome}: valor {valor!r} não previsto"] += 1

        chave = tuple(r[c] for c in ("uf", "estrato", "upa", "domicilio", "morador"))
        fora["chave de pessoa repetida"] += chave in chaves
        chaves.add(chave)
        fora["ano de referência diferente"] += r["ano"] != str(numero_ano)
        fora["UPA em mais de um estrato"] += (
            estrato_da_upa.setdefault(r["upa"], r["estrato"]) != r["estrato"]
        )
        fora["UPA ou estrato de outra UF"] += not (
            r["upa"][:2] == r["estrato"][:2] == r["uf"]
        )
        contagem["domicílios com entrevista"] += r["condicao_domicilio"] == "01"
        contagem["moradores selecionados"] += r["selecionado"] == "1"
        _conferir_preenchimento(r, numero_ano, fora, contagem)
        _conferir_renda(r, numero_ano, derivadas, fora)

        realizada = r["entrevista_individual"] == "1"
        fora["entrevista individual de quem não foi selecionado"] += (
            realizada and r["selecionado"] != "1"
        )
        if not realizada:
            continue

        contagem["entrevistas individuais"] += 1
        _conferir_respostas(r, numero_ano, variaveis, derivadas, fora, contagem)
        upas_do_estrato[r["estrato"]].add(r["upa"])
        bruto, projecao, peso = (
            _decimal(r[nome]) for nome in ("peso_sem_calibracao", "projecao", "peso")
        )
        if not (bruto and projecao and peso):
            fora["peso ou projeção sem valor positivo"] += 1
            continue
        soma_bruta[r["pos_estrato"]] += bruto
        pesos.append((r["pos_estrato"], bruto, projecao, peso))

    # Peso calibrado = peso sem calibração x projeção / soma no pós-estrato.
    for pos_estrato, bruto, projecao, peso in pesos:
        esperado = bruto * projecao / soma_bruta[pos_estrato]
        fora["peso calibrado não se reconstrói"] += abs(esperado / peso - 1) > 1e-6

    contagem["estratos"] = len(upas_do_estrato)
    contagem["UPAs com entrevista individual"] = sum(map(len, upas_do_estrato.values()))
    contagem["estratos com uma só UPA"] = sum(
        len(upas) == 1 for upas in upas_do_estrato.values()
    )
    contagem["pós-estratos"] = len(soma_bruta)
    contagem["maior peso"] = round(max((peso for *_, peso in pesos), default=0), 1)
    contagem["população representada"] = round(sum(peso for *_, peso in pesos))
    if contagem["registros"] != arquivos["registros"]:
        fora[f"registros: esperado {arquivos['registros']}"] += 1
    erros = [f"{motivo} ({vezes} vez(es))" for motivo, vezes in fora.items() if vezes]
    return erros, dict(contagem)


def _decimal(texto):
    return float(texto) if re.fullmatch(r"\d+(\.\d+)?", texto) else None


def _tem_renda(r):
    # Pensionistas, empregados domésticos e parentes destes ficam sem renda.
    return r["tipo_entrevista"] == "01" and r["condicao_domicilio"] not in ("17", "18", "19")


def _conferir_preenchimento(r, numero_ano, fora, contagem):
    """Confere se cada campo está preenchido em quem deveria, e só neles."""
    morador = r["tipo_entrevista"] == "01"
    idade = _inteiro(r["idade"])
    pertence = {
        "todos os registros": True,
        "moradores": morador,
        "moradores de 5 anos ou mais": morador and idade is not None and idade >= 5,
        "moradores que entram na renda do domicílio": _tem_renda(r),
        "moradores selecionados": r["selecionado"] == "1",
        "entrevistas individuais": r["entrevista_individual"] == "1",
    }
    if (numero_ano, r["renda_domiciliar"], morador) == (2013, "00000000", False):
        # Zero que não é renda: o domicílio não foi entrevistado.
        contagem["renda domiciliar 0 em domicílio sem entrevista"] += 1
        r = r | {"renda_domiciliar": ""}
    for nome, valor in r.items():
        grupo, obrigatorio = GRUPO_DA_VARIAVEL[nome]
        if valor and not pertence[grupo]:
            fora[f"{nome}: preenchido fora do grupo ({grupo})"] += 1
        elif not valor and obrigatorio and pertence[grupo]:
            fora[f"{nome}: vazio no grupo ({grupo})"] += 1


def _conferir_respostas(r, numero_ano, variaveis, derivadas, fora, contagem):
    """Confere a entrevista individual: respostas utilizáveis, idade e informante."""
    for nome in EXIGEM_RESPOSTA:
        # Diferente de valor_previsto: aqui um código de "Ignorado" não basta.
        if r[nome] and r[nome] not in variaveis[nome]["categorias"]:
            fora[f"{nome}: {r[nome]!r} não é resposta válida"] += 1
    idade = _inteiro(r["idade"])
    minima = derivadas["idade_minima_amostra"][numero_ano]
    if idade is None or idade < minima:
        fora[f"entrevista individual com menos de {minima} anos ou sem idade"] += 1
        return

    contagem["renda não aplicável"] += r["renda_per_capita"] == ""
    contagem["renda igual a zero"] += _inteiro(r["renda_per_capita"]) == 0
    if idade < derivadas["idade_minima"]:
        return
    contagem["entrevistas individuais, 18 anos ou mais"] += 1
    contagem["18+: cor ou raça ignorada"] += r["cor_raca"] == "9"
    quem = quem_respondeu(r, derivadas["quem_respondeu"][numero_ano])
    contagem[f"18+: respondeu {quem}"] += 1
    if numero_ano == 2013 and r["deficiencia_intelectual"] == "2" and r["informante"]:
        contagem["18+: informante preenchido sem deficiência intelectual"] += 1
        contagem["18+: das quais, outra pessoa"] += quem == "outra_pessoa"


def quem_respondeu(r, regras):
    """Classifica a entrevista: proprio, outra_pessoa ou indeterminado."""
    for classe, alternativas in regras.items():
        for condicoes in alternativas:
            if all(r[nome] in aceitos for nome, aceitos in condicoes.items()):
                return classe
    return "indeterminado"


def faixa_salario_minimo(renda_domiciliar, componentes, minimo, limites):
    """Faixa de renda per capita, com os códigos de VDF004.

    Multiplica o limite em vez de dividir a renda, para não arredondar nada.
    """
    return str(1 + sum(
        renda_domiciliar > limite * minimo * componentes for limite in limites
    ))


def _conferir_renda(r, numero_ano, derivadas, fora):
    total, componentes, per_capita = (
        _inteiro(r[nome])
        for nome in ("renda_domiciliar", "componentes_domicilio", "renda_per_capita")
    )
    if not _tem_renda(r) or None in (total, componentes, per_capita) or not componentes:
        return  # a falta e os valores inválidos são acusados em outra conferência
    # Arredondamento do IBGE: meio real para cima, feito aqui só com inteiros.
    fora["renda per capita não é renda / componentes"] += (
        per_capita != (2 * total + componentes) // (2 * componentes)
    )
    if "faixa_renda" in r:
        fora["faixa de renda calculada difere de VDF004"] += r["faixa_renda"] != (
            faixa_salario_minimo(total, componentes, derivadas["salario_minimo"][numero_ano],
                                 derivadas["faixas_salario_minimo"])
        )


# Tabelas da documentação


def gerar_tabela(ano):
    """Monta a tabela Markdown de um ano."""
    linhas = [
        "| Nome no projeto | Código | Quesito | Posição | Largura | Tipo | "
        "Texto no dicionário | Categorias ou faixa | Ausentes | Linha no dicionário | "
        "Linha no input |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for nome, var in ano["variaveis"].items():
        categorias = var.get("categorias", {})
        if len(categorias) > 12:
            valores = f"{len(categorias)} códigos (ver YAML)"
        elif categorias:
            valores = _listar(categorias)
        elif var.get("faixa"):
            valores = "{} a {}".format(*var["faixa"])
        else:
            valores = ""
        tipo = var["tipo"]
        if "casas_decimais" in var:
            tipo += f", {var['casas_decimais']} casas"
        celulas = [
            f"`{nome}`", f"`{var['codigo']}`", var.get("quesito", ""), var["posicao"],
            var["largura"], tipo, var["rotulo"], valores,
            _listar(var.get("ausentes", {})), var["linha_dicionario"], var["linha_input"],
        ]
        linhas.append("| " + " | ".join(str(c).replace("|", "/") for c in celulas) + " |")
    return "\n".join(linhas)


def _listar(codigos):
    return "; ".join(f"{codigo or 'branco'} = {texto}" for codigo, texto in codigos.items())


# Execução


def ler_documentos(ano, brutos):
    """Devolve (dicionário, input SAS, largura do registro) de um ano."""
    arquivos = ano["arquivos"]
    dicionario = ler_dicionario(brutos / arquivos["dicionario"], arquivos["aba"])
    return dicionario, *ler_input_sas(brutos / arquivos["input_sas"])


def abrir_microdados(ano, brutos):
    # newline="\n": nenhum outro caractere pode quebrar um registro.
    return open(brutos / ano["arquivos"]["microdados"], encoding=CODIFICACAO, newline="\n")


def main(argumentos=None):
    argumentos = sys.argv[1:] if argumentos is None else argumentos
    caminhos = carregar_config()["caminhos"]
    conteudo = carregar_variaveis(caminhos["variaveis"])
    if argumentos == ["--tabela"]:
        for numero, ano in conteudo["anos"].items():
            print(f"### {numero}\n\n{gerar_tabela(ano)}\n")
        return 0

    erros_regras = conferir_regras(conteudo)
    print(f"[{'DIVERGE' if erros_regras else 'confere'}] regras analíticas e variáveis exigidas")
    if erros_regras:
        # Sem as variáveis e regras certas, o resto da conferência não faz sentido.
        for erro in erros_regras:
            print(f"    {erro}")
        return 1

    total = 0
    for numero, ano in conteudo["anos"].items():
        dicionario, input_sas, largura = ler_documentos(ano, caminhos["brutos"])
        with abrir_microdados(ano, caminhos["brutos"]) as linhas:
            erros_dado, resumo = conferir_microdados(
                linhas, numero, ano, conteudo["derivadas"]
            )
        etapas = {
            f"{len(ano['variaveis'])} variáveis do YAML contra dicionário e input SAS":
                comparar_documentos(ano, dicionario, input_sas, largura),
            f"dicionário contra input SAS, {len(input_sas)} variáveis":
                comparar_layouts(dicionario, input_sas, largura),
            "YAML contra microdados": erros_dado,
        }
        print(f"PNS {numero}")
        for etapa, erros in etapas.items():
            print(f"  [{'DIVERGE' if erros else 'confere'}] {etapa}")
            for erro in erros:
                print(f"      {erro}")
            total += len(erros)
        for item, valor in resumo.items():
            print(f"    {item}: {valor}")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
