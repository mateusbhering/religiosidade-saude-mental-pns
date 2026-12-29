"""Registros inventados, no formato do microdado, para os testes."""

from src.conferir_variaveis import REGRAS


def montar_registro(ano, /, **valores):
    linha = [" "] * ano["arquivos"]["largura_registro"]
    for nome, valor in valores.items():
        var = ano["variaveis"][nome]
        inicio = var["posicao"] - 1
        linha[inicio : inicio + var["largura"]] = valor.rjust(var["largura"])
    return "".join(linha) + "\r\n"


DA_ENTREVISTA = {
    "entrevista_individual": "1", "freq_religiao": "2",
    **{nome: "1" for nome in REGRAS["phq9"]["itens"]},
    "peso_sem_calibracao": "100.00000000", "peso": "150.00000000",
    "projecao": "150.00000000", "pos_estrato": "11112",
}
DO_MORADOR = {
    "tipo_entrevista": "01", "selecionado": "1", "morador": "01",
    "condicao_domicilio": "01", "sexo": "1", "idade": "040", "cor_raca": "4",
    "escolaridade": "5", "componentes_domicilio": "02",
}
REGISTRO_2013 = DO_MORADOR | DA_ENTREVISTA | dict(
    uf="11", estrato="1110011", upa="1100001", domicilio="0101", ano="2013",
    deficiencia_intelectual="2",
    renda_domiciliar="00001000", renda_per_capita="00000500",
)
REGISTRO_2019 = DO_MORADOR | DA_ENTREVISTA | dict(
    uf="11", estrato="1110011", upa="110000016", domicilio="0101", ano="2019",
    apto_responder="1", faixa_renda="3",
    renda_domiciliar="00001000", renda_per_capita="00000500",
)
