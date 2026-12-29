"""Camada prata: uma linha por entrevista individual, com tipos e nomes legíveis.

Ficam as variáveis originais, já limpas, e duas construídas a partir das respostas:
o PHQ-9 e quem respondeu. Os agrupamentos para análise são da camada ouro.
"""

from functools import reduce
from operator import add, and_, or_

from pyspark.sql import functions as F

from src.colunas import recortar, traduzir
from src.tabelas import ErroPipeline

TABELA = "entrevistas"

# Depois do filtro têm sempre o mesmo valor.
SEM_USO = {"ano", "tipo_entrevista", "selecionado", "entrevista_individual"}


def montar(bronze, conteudo):
    partes = [_montar_ano(bronze, conteudo, numero) for numero in conteudo["anos"]]
    # Algumas perguntas só existem em um dos anos: ficam nulas no outro.
    return reduce(lambda a, b: a.unionByName(b, allowMissingColumns=True), partes)


def conferir(entrevistas):
    """Para o pipeline se houver chave repetida ou falta de peso ou de desenho."""
    pesos = ("peso", "peso_sem_calibracao", "projecao")
    resultado = entrevistas.agg(
        (F.count("*") - F.count_distinct("id_pessoa")).alias("chaves repetidas"),
        *(
            F.count_if(F.col(nome).isNull() | (F.col(nome) <= 0)).alias(f"{nome} ausente")
            for nome in pesos
        ),
        *(F.count_if(F.col(nome).isNull()).alias(f"{nome} ausente") for nome in ("estrato", "upa")),
    ).first().asDict()
    problemas = {nome: n for nome, n in resultado.items() if n}
    if problemas:
        raise ErroPipeline(f"prata: registros com problema: {problemas}")


def recortar_ano(bronze, conteudo, numero):
    """Todos os registros de um ano, com as variáveis do YAML ainda em texto."""
    marcas = conteudo["leitura"]["marcas_vazio"]
    variaveis = conteudo["anos"][numero]["variaveis"]
    return bronze.where(F.col("ano") == numero).select(
        *(recortar(var, marcas).alias(nome) for nome, var in variaveis.items())
    )


def _montar_ano(bronze, conteudo, numero):
    variaveis = conteudo["anos"][numero]["variaveis"]
    phq9 = conteudo["derivadas"]["phq9"]
    regras = conteudo["derivadas"]["quem_respondeu"][numero]

    entrevistas = recortar_ano(bronze, conteudo, numero).where(
        (F.col("selecionado") == "1") & (F.col("entrevista_individual") == "1")
    )
    limpas = entrevistas.select(
        # A UPA só identifica dentro do ano; por isso o ano entra na chave.
        F.concat_ws("-", F.lit(numero), "upa", "domicilio", "morador").alias("id_pessoa"),
        F.lit(numero).alias("ano"),
        *(
            _converter(nome, var, conteudo).alias(_nome_na_prata(nome))
            for nome, var in variaveis.items()
            if nome not in SEM_USO
        ),
        quem_respondeu(regras).alias("quem_respondeu"),
    )
    # A soma é nula se faltar algum item: nenhum total é calculado pela metade.
    return limpas.withColumn(
        "phq9_total", reduce(add, (F.col(item) for item in phq9["itens"]))
    ).withColumn("sintomas_depressivos", F.col("phq9_total") >= phq9["corte"])


def _nome_na_prata(nome):
    # Só existe em 2019. A faixa comparável entre os anos é calculada na ouro.
    return "faixa_renda_ibge" if nome == "faixa_renda" else nome


def _converter(nome, var, conteudo):
    coluna = F.col(nome)
    ausentes = var.get("ausentes", {})
    phq9 = conteudo["derivadas"]["phq9"]
    if nome in phq9["itens"]:
        return traduzir(coluna, phq9["pontos"], nome, ausentes)
    if var["tipo"] == "categoria":
        rotulos = conteudo["rotulos"].get(nome, var["categorias"])
        return traduzir(coluna, rotulos, nome, ausentes)
    # No modo ANSI, padrão do Spark 4, um texto que não é número gera erro.
    return coluna.cast({"texto": "string", "inteiro": "int", "decimal": "double"}[var["tipo"]])


def quem_respondeu(regras):
    """Aplica as regras do YAML aos códigos originais, em que "" é o campo vazio."""

    def vale(condicoes):
        return reduce(and_, (
            F.coalesce(F.col(nome), F.lit("")).isin(aceitos)
            for nome, aceitos in condicoes.items()
        ))

    resultado = F
    for classe, alternativas in regras.items():
        resultado = resultado.when(reduce(or_, map(vale, alternativas)), classe)
    return resultado.otherwise("indeterminado")
