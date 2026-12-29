"""Expressões do Spark usadas em mais de uma camada."""

from pyspark.sql import functions as F


def recortar(var, marcas_vazio):
    """Recorta uma variável do registro bruto, como texto; nulo se não há informação."""
    texto = F.trim(F.substring("registro", var["posicao"], var["largura"]))
    return F.when(~texto.isin(marcas_vazio), texto)


def traduzir(coluna, mapa, nome, ausentes=()):
    """Troca cada valor pelo do mapa. Nulos e ausentes viram nulo.

    Um valor fora do mapa interrompe a execução: sumir em silêncio seria pior.
    """
    # recortar() já transformou o campo vazio em nulo; aqui sobram os códigos.
    codigos_ausentes = [codigo for codigo in ausentes if codigo != ""]
    sem_valor = coluna.isNull()
    if codigos_ausentes:
        sem_valor = sem_valor | coluna.isin(codigos_ausentes)
    resultado = F.when(sem_valor, None)
    for origem, destino in mapa.items():
        resultado = resultado.when(coluna == origem, destino)
    tipo = "string" if isinstance(next(iter(mapa.values())), str) else "int"
    erro = F.raise_error(F.concat(F.lit(f"{nome}: valor não previsto: "), coluna))
    return resultado.otherwise(erro.cast(tipo))
