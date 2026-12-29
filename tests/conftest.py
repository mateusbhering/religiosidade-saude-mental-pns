"""Recursos compartilhados pelos testes."""

import os

import pytest
from pyspark.sql import SparkSession

from src.config import carregar_config
from src.sessao_spark import obter_spark
from tests.registros import REGISTRO_2013, REGISTRO_2019


@pytest.fixture
def registro_2013():
    return dict(REGISTRO_2013)


@pytest.fixture
def registro_2019():
    return dict(REGISTRO_2019)


@pytest.fixture(scope="session")
def config_temporaria(tmp_path_factory):
    """Configuração com tudo o que é gravado em pasta temporária.

    Os testes não tocam nas tabelas do projeto e podem rodar junto com o pipeline.
    """
    pasta = tmp_path_factory.mktemp("pasta com espaço")
    config = carregar_config()
    for nome in ("brutos", "warehouse", "metastore", "manifesto", "contagens", "resultados", "temporarios"):
        config["caminhos"][nome] = pasta / nome
    # Esquemas próprios: mesmo por engano, um teste não escreve nas tabelas do projeto.
    config["esquemas"] = {camada: f"teste_{camada}" for camada in config["esquemas"]}
    # Tabelas de poucas linhas: dividir o trabalho só deixaria os testes lentos.
    config["spark_local"] |= {"master": "local[2]", "particoes_shuffle": 1}
    return config


@pytest.fixture(scope="session")
def spark(config_temporaria):
    # Uma sessão só: o Spark não troca de metastore no mesmo processo.
    # Os testes gravam tabelas e encerram a sessão: só podem usar uma criada por eles.
    if "DATABRICKS_RUNTIME_VERSION" in os.environ:
        pytest.skip("os testes com Spark rodam só localmente")
    if SparkSession.getActiveSession() is not None:
        pytest.fail("já existe uma sessão Spark: rode os testes em um processo novo")
    sessao = obter_spark(config_temporaria)
    yield sessao
    sessao.stop()
