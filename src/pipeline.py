"""Executa o projeto do zero: download, conferência, bronze, prata, ouro e análise.

Uso: python -m src.pipeline

Pode ser repetido: o download é aproveitado, se estiver íntegro, e cada tabela é
substituída por inteiro. No primeiro erro o programa para e termina com código 1.
"""

import sys
import time

from src import analise, baixar_ibge, bronze, conferir_variaveis, contagens, graficos, ouro, prata
from src.config import carregar_config
from src.desenho import ErroEstimacao
from src.sessao_spark import obter_spark
from src.tabelas import ErroPipeline, gravar, ler, nome_tabela


def executar(spark, config, conteudo):
    """Gera as três camadas e as contagens. No Databricks, é a função a chamar."""

    # Aqui, e não só em main(): no Databricks, executar() é a porta de entrada.
    erros = conferir_variaveis.conferir_regras(conteudo)
    if erros:
        raise ErroPipeline("regras analíticas diferentes do previsto: " + "; ".join(erros))

    def salvar(dados, camada, tabela):
        inicio = time.monotonic()
        gravar(spark, dados, config, camada, tabela)
        print(f"[gravada]  {nome_tabela(config, camada, tabela)} "
              f"({time.monotonic() - inicio:.1f} s)")

    registros = bronze.montar(spark, config, conteudo)
    bronze.conferir(registros, conteudo)
    # Nada é gravado antes de chaves, pesos e desenho passarem.
    prata.conferir(prata.montar(registros, conteudo))
    salvar(registros, "bronze", bronze.TABELA)

    salvar(prata.montar(ler(spark, config, "bronze", bronze.TABELA), conteudo),
           "prata", prata.TABELA)

    salvar(ouro.montar_base(ler(spark, config, "prata", prata.TABELA), conteudo),
           "ouro", ouro.BASE)
    salvar(ouro.montar_categorias(spark, conteudo), "ouro", ouro.CATEGORIAS)

    linhas = contagens.contar(spark, config, conteudo)
    salvar(contagens.montar(spark, linhas), "ouro", ouro.CONTAGENS)
    contagens.gravar_csv(linhas, config["caminhos"]["contagens"])
    return linhas


def main():
    inicio = time.monotonic()
    config = carregar_config()
    try:
        baixar_ibge.executar(config)
    except baixar_ibge.ErroDownload as erro:
        print(f"ERRO: {erro}", file=sys.stderr)
        return 1
    if conferir_variaveis.main([]):
        print("ERRO: config/variaveis.yaml não confere com os arquivos.", file=sys.stderr)
        return 1

    spark = obter_spark(config)
    try:
        conteudo = conferir_variaveis.carregar_variaveis(config["caminhos"]["variaveis"])
        for camada, ano, medida, valor in executar(spark, config, conteudo):
            print(f"{camada:<7} {ano}  {medida}: {'menos de 10' if valor is None else valor}")
        analise.executar(spark, config, processos=2)
    except (ErroPipeline, ErroEstimacao) as erro:
        print(f"ERRO: {erro}", file=sys.stderr)
        return 1
    finally:
        spark.stop()
    try:
        graficos.executar(config)
    except FileNotFoundError as erro:
        print(f"ERRO: {erro}", file=sys.stderr)
        return 1
    print(f"Pipeline concluído em {time.monotonic() - inicio:.0f} s.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
