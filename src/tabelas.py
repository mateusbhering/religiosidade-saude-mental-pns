"""Nome, gravação e leitura das tabelas Delta de cada camada."""


class ErroPipeline(Exception):
    """Os dados não têm o conteúdo esperado. A mensagem explica o motivo."""


def nome_tabela(config, camada, tabela):
    return f"{config['esquemas'][camada]}.{tabela}"


def gravar(spark, dados, config, camada, tabela):
    """Substitui a tabela inteira. Repetir a gravação dá o mesmo conteúdo."""
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {config['esquemas'][camada]}")
    (
        dados.write.format("delta")
        .mode("overwrite")
        .option("overwriteSchema", "true")
        .option("compression", "zstd")
        .saveAsTable(nome_tabela(config, camada, tabela))
    )


def ler(spark, config, camada, tabela):
    return spark.table(nome_tabela(config, camada, tabela))


def pasta_local(config, camada, tabela):
    """Pasta em que o Spark local grava a tabela."""
    return config["caminhos"]["warehouse"] / f"{config['esquemas'][camada]}.db" / tabela


def ler_sem_spark(config, camada, tabela, colunas=None):
    """Lê uma tabela local e devolve um DataFrame do pandas.

    Vai direto aos arquivos Delta: não precisa de Java nem do metastore, que só
    aceita um processo por vez. É o caminho do dashboard. Uma leitura feita durante
    o pipeline enxerga a última versão completa de cada tabela. A ordem das linhas não
    é garantida: ordene se ela importar.
    """
    from deltalake import DeltaTable

    pasta = pasta_local(config, camada, tabela)
    if not (pasta / "_delta_log").is_dir():
        raise FileNotFoundError(
            f"A tabela {nome_tabela(config, camada, tabela)} não existe. "
            "Rode python -m src.pipeline."
        )
    return DeltaTable(pasta).to_pandas(columns=colunas, engine="datafusion")
