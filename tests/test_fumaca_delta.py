"""Teste de fumaça: o Spark local grava e lê uma tabela Delta."""

import sys

from pyspark.sql import functions as F


def test_grava_e_le_tabela_delta(spark):
    linhas = [(1, "São Paulo"), (2, "Ceará"), (3, None)]
    dados = spark.createDataFrame(linhas, "id int, uf string")

    dados.write.format("delta").saveAsTable("fumaca")

    lidas = spark.table("fumaca").orderBy("id").collect()
    assert [tuple(linha) for linha in lidas] == linhas
    detalhe = spark.sql("DESCRIBE DETAIL fumaca").first()
    assert detalhe["format"] == "delta"

    # Só o Delta permite alterar linhas; o Parquet puro recusaria o UPDATE.
    spark.sql("UPDATE fumaca SET uf = 'Acre' WHERE id = 3")
    assert spark.table("fumaca").where("uf = 'Acre'").count() == 1
    assert spark.sql("DESCRIBE HISTORY fumaca").count() == 2


def test_funcao_python_roda_no_mesmo_interpretador(spark):
    @F.udf("string")
    def versao_python(_):
        return sys.version

    assert spark.range(1).select(versao_python("id")).first()[0] == sys.version
