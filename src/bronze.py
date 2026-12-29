"""Camada bronze: os registros do IBGE como vieram, com ano e origem."""

from functools import reduce
from pathlib import PurePosixPath

from pyspark.sql import functions as F

from src.baixar_ibge import ler_manifesto
from src.tabelas import ErroPipeline

TABELA = "pns_registros"


def montar(spark, config, conteudo):
    """Uma linha por registro do arquivo, sem recortar nem converter nada."""
    manifesto = ler_manifesto(config["caminhos"]["manifesto"])
    partes = []
    for numero, ano in conteudo["anos"].items():
        arquivo = ano["arquivos"]["microdados"]
        origem = _origem(arquivo, manifesto)
        partes.append(
            # Os registros terminam em CRLF e só têm caracteres ASCII.
            spark.read.option("lineSep", "\r\n")
            .text(str(config["caminhos"]["brutos"] / arquivo))
            .select(
                F.lit(numero).alias("ano"),
                F.col("value").alias("registro"),
                F.lit(arquivo).alias("arquivo"),
                *(F.lit(origem[campo]).alias(campo) for campo in ("url", "baixado_em")),
                F.lit(origem["sha256"]).alias("sha256_zip"),
            )
        )
    return reduce(lambda a, b: a.unionByName(b), partes)


def _origem(arquivo, manifesto):
    """Acha no manifesto o zip de onde o arquivo saiu."""
    # 2013/extraidos/PNS_2013/PNS_2013.txt veio de 2013/PNS_2013.zip
    pasta_ano, _, nome_zip, *_ = PurePosixPath(arquivo).parts
    chave = f"{pasta_ano}/{nome_zip}.zip"
    if chave not in manifesto:
        raise ErroPipeline(f"{chave} não está no manifesto: rode python -m src.baixar_ibge")
    return manifesto[chave]


def conferir(dados, conteudo):
    """Para o pipeline se faltar registro ou se algum tiver outra largura."""
    larguras = {n: a["arquivos"]["largura_registro"] for n, a in conteudo["anos"].items()}
    encontrado = {
        (linha["ano"], linha["largura"]): linha["count"]
        for linha in dados.groupBy("ano", F.length("registro").alias("largura")).count().collect()
    }
    esperado = {
        (n, larguras[n]): a["arquivos"]["registros"] for n, a in conteudo["anos"].items()
    }
    if encontrado != esperado:
        raise ErroPipeline(
            "bronze: registros por (ano, largura) diferentes do previsto.\n"
            f"  esperado:   {esperado}\n  encontrado: {encontrado}"
        )
