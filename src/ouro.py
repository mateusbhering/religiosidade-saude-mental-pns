"""Camada ouro: tabelas prontas para a análise e para o dashboard."""

from functools import reduce
from operator import add

from pyspark.sql import functions as F

from src.colunas import traduzir

BASE = "base_analitica"
CATEGORIAS = "categorias"
CONTAGENS = "contagens"

COLUNAS_DA_PRATA = (
    "id_pessoa", "ano",
    # Desenho amostral
    "estrato", "upa", "peso", "peso_sem_calibracao", "pos_estrato", "projecao",
    # Pessoa
    "idade", "sexo", "cor_raca", "escolaridade", "renda_per_capita", "uf",
    # Entrevista
    "quem_respondeu", "freq_religiao", "phq9_total", "sintomas_depressivos",
)


def montar_base(prata, conteudo):
    """Uma linha por entrevista, com as variáveis de análise.

    Inclui quem está fora da análise (na_analise = falso): para o erro-padrão de um
    subgrupo, o cálculo precisa de todos os estratos e UPAs da amostra.
    """
    regras = conteudo["derivadas"]
    categorias = _categorias_do_ibge(conteudo)

    def agrupar(nome, grupos):
        """Leva o texto de cada resposta ao grupo que contém o código dela."""
        mapa = {
            categorias[nome][codigo]: grupo
            for grupo, codigos in grupos.items()
            for codigo in codigos
        }
        return traduzir(F.col(nome), mapa, nome)

    return prata.select(
        *COLUNAS_DA_PRATA,
        (F.col("idade") >= regras["idade_minima"]).alias("na_analise"),
        _faixa_etaria(regras["faixas_etarias"]).alias("faixa_etaria"),
        agrupar("escolaridade", regras["escolaridade_grupo"]).alias("escolaridade_grupo"),
        _faixa_renda(regras, categorias["faixa_renda"]).alias("faixa_renda"),
        agrupar("uf", regras["regiao"]).alias("regiao"),
        *(
            agrupar("freq_religiao", grupos).alias(f"participacao_{nome}")
            for nome, grupos in regras["participacao_religiosa"].items()
        ),
    )


def _categorias_do_ibge(conteudo):
    """Categorias de 2019, com os textos padronizados. Os códigos valem nos dois anos."""
    variaveis = conteudo["anos"][2019]["variaveis"]
    return {
        nome: conteudo["rotulos"].get(nome, var["categorias"])
        for nome, var in variaveis.items()
        if "categorias" in var
    }


def _faixa_etaria(faixas):
    idade = F.col("idade")
    resultado = F
    for nome, (minima, maxima) in faixas.items():
        resultado = resultado.when(idade.between(minima, maxima), nome)
    return resultado.otherwise(
        F.raise_error(F.concat(F.lit("idade fora das faixas: "), idade)).cast("string")
    )


def _faixa_renda(regras, rotulos):
    """Faixa em salários mínimos, pela mesma conta nos dois anos.

    Multiplica o limite em vez de dividir a renda, para não arredondar nada.
    """
    salario = traduzir(F.col("ano"), regras["salario_minimo"], "ano")
    renda, componentes = F.col("renda_domiciliar"), F.col("componentes_domicilio")
    passou = (
        (renda > F.lit(float(limite)) * salario * componentes).cast("int")
        for limite in regras["faixas_salario_minimo"]
    )
    # Fica nula para quem não entra na renda do domicílio (pensionista, por exemplo).
    codigo = (F.lit(1) + reduce(add, passou)).cast("string")
    return traduzir(codigo, rotulos, "faixa_renda")


def listar_categorias(conteudo):
    """Linhas (variavel, ordem, valor, rotulo): a ordem certa e o texto de cada valor."""
    regras, rotulos = conteudo["derivadas"], conteudo["rotulos"]
    do_ibge = _categorias_do_ibge(conteudo)
    valores = {
        nome: list(do_ibge[nome].values())
        for nome in ("sexo", "cor_raca", "escolaridade", "faixa_renda", "uf", "freq_religiao")
    }
    valores["faixa_etaria"] = list(regras["faixas_etarias"])
    valores["escolaridade_grupo"] = list(regras["escolaridade_grupo"])
    valores["regiao"] = list(regras["regiao"])
    for nome, grupos in regras["participacao_religiosa"].items():
        valores[f"participacao_{nome}"] = list(grupos)
    valores["quem_respondeu"] = list(rotulos["quem_respondeu"])
    return [
        (nome, ordem, valor, rotulos.get(nome, {}).get(valor, valor))
        for nome, lista in valores.items()
        for ordem, valor in enumerate(lista, start=1)
    ]


def montar_categorias(spark, conteudo):
    return spark.createDataFrame(
        listar_categorias(conteudo), "variavel string, ordem int, valor string, rotulo string"
    )
