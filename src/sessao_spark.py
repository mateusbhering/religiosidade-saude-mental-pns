"""Criação da SparkSession com Delta Lake."""

import os
import sys

from pyspark.sql import SparkSession

from src.config import carregar_config


def obter_spark(config=None):
    """Devolve a SparkSession do projeto.

    No Databricks, reaproveita a sessão existente, que já tem Delta. Fora dele,
    cria uma sessão local que grava tudo nos caminhos da configuração.
    """
    if "DATABRICKS_RUNTIME_VERSION" in os.environ:
        return SparkSession.builder.getOrCreate()
    return _criar_sessao_local(config or carregar_config())


def _criar_sessao_local(config):
    # O delta-spark só é necessário na execução local.
    from delta import configure_spark_with_delta_pip

    caminhos = config["caminhos"]
    local = config["spark_local"]
    temporarios = caminhos["temporarios"]
    temporarios.mkdir(parents=True, exist_ok=True)
    # O Derby cria a pasta do metastore, mas não a pasta que a contém.
    caminhos["metastore"].parent.mkdir(parents=True, exist_ok=True)

    # Sem isto, os processos Python do Spark usariam o python3 da máquina.
    os.environ["PYSPARK_PYTHON"] = sys.executable

    opcoes_java = (
        f'"-Djava.io.tmpdir={temporarios}" "-Dderby.system.home={temporarios}"'
    )
    builder = (
        SparkSession.builder.appName("religiosidade-saude-mental-pns")
        .master(local["master"])
        .config("spark.driver.memory", local["memoria"])
        .config("spark.sql.shuffle.partitions", local["particoes_shuffle"])
        # Só esta máquina acessa a sessão.
        .config("spark.driver.host", "localhost")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.ui.enabled", "false")
        # Delta Lake
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config(
            "spark.sql.catalog.spark_catalog",
            "org.apache.spark.sql.delta.catalog.DeltaCatalog",
        )
        # Tudo dentro da pasta do projeto
        .config("spark.jars.ivy", str(caminhos["ivy"]))
        .config("spark.local.dir", str(temporarios))
        .config("spark.driver.extraJavaOptions", opcoes_java)
        .config("spark.sql.warehouse.dir", str(caminhos["warehouse"]))
        .config(
            "spark.hadoop.javax.jdo.option.ConnectionURL",
            f"jdbc:derby:;databaseName={caminhos['metastore']};create=true",
        )
        .config("spark.hadoop.hive.exec.scratchdir", str(temporarios / "hive"))
        # Metastore persistente: as tabelas continuam registradas entre execuções.
        .enableHiveSupport()
    )
    spark = configure_spark_with_delta_pip(builder).getOrCreate()
    # O Hive imprime avisos longos e inofensivos a cada tabela Delta. Os erros do
    # Spark continuam aparecendo e interrompem o programa.
    spark.sparkContext.setLogLevel("ERROR")
    return spark
