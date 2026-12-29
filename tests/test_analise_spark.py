"""Grava a análise de dados inventados no Delta, em uma sessão Spark temporária."""

import copy

import pandas as pd
import pytest

from src import analise, ouro
from src.tabelas import gravar, ler_sem_spark
from tests.base_inventada import CONTEUDO, montar_base


@pytest.fixture(scope="module")
def config(config_temporaria, tmp_path_factory):
    config = copy.deepcopy(config_temporaria)
    config["esquemas"]["ouro"] = "teste_analise"
    config["caminhos"]["resultados"] = tmp_path_factory.mktemp("resultados")
    return config


def test_ouro_csv_e_resumo(spark, config):
    base = montar_base()
    gravar(spark, spark.createDataFrame(
        base.astype(object).where(base.notna(), None).values.tolist(), list(base.columns)),
        config, "ouro", ouro.BASE)
    gravar(spark, ouro.montar_categorias(spark, CONTEUDO), config, "ouro", ouro.CATEGORIAS)

    tabelas = analise.executar(spark, config)
    # Nada do que é gravado traz a repetição que difere em uma pessoa.
    assert "sem_maior_peso" not in set(tabelas["analise_associacao"]["amostra"])
    pasta = config["caminhos"]["resultados"]
    antes = {arquivo.name: arquivo.read_bytes() for arquivo in pasta.iterdir()}

    assert set(antes) == {"resumo.md", *(f"{nome}.csv" for nome in analise.ESQUEMAS)}
    for nome, tabela in tabelas.items():
        gravada = ler_sem_spark(config, "ouro", nome)
        assert list(gravada.columns) == analise.colunas(nome)
        assert len(gravada) == len(tabela)
        # Sem valor é nulo nos dois lugares, e não o texto "nan".
        assert gravada.isna().sum().to_dict() == tabela.isna().sum().to_dict()
        csv = pd.read_csv(pasta / f"{nome}.csv")
        numericas = list(tabela.select_dtypes("number"))
        pd.testing.assert_frame_equal(
            csv[numericas].astype(float), tabela[numericas].astype(float).reset_index(drop=True),
            rtol=1e-5)

    analise.executar(spark, config)
    assert {arquivo.name: arquivo.read_bytes() for arquivo in pasta.iterdir()} == antes
