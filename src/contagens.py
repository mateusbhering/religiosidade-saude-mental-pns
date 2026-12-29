"""Contagens por camada e ano, sem peso, salvo a população representada.

Não cruza religião com sintomas depressivos. As contagens que, comparadas com as outras
tabelas, dariam as poucas pessoas sem cor ou raça saem à dezena (ver `publicar`).
"""

import csv

from pyspark.sql import functions as F

from src import bronze, ouro, prata
from src.sigilo import MINIMO, contagem_publicavel
from src.tabelas import ErroPipeline, ler

COLUNAS = ("camada", "ano", "medida", "valor")
NA_ANALISE = "na análise: "


def contar(spark, config, conteudo):
    """Lê as tabelas gravadas e devolve linhas (camada, ano, medida, valor), já publicáveis."""
    registros = ler(spark, config, "bronze", bronze.TABELA)
    entrevistas = ler(spark, config, "prata", prata.TABELA)
    base = ler(spark, config, "ouro", ouro.BASE)

    linhas = []
    for numero in conteudo["anos"]:
        do_ano = F.col("ano") == numero
        por_camada = {
            "bronze": _contar_bronze(prata.recortar_ano(registros, conteudo, numero)),
            "prata": _contar_prata(entrevistas.where(do_ano), conteudo),
            "ouro": _contar_ouro(base.where(do_ano), conteudo),
        }
        _conciliar(numero, por_camada)
        linhas += [
            (camada, numero, medida, valor)
            for camada, medidas in por_camada.items()
            for medida, valor in medidas.items()
        ]
    return publicar(linhas, conteudo)


def publicar(linhas, conteudo):
    """Na análise: faixas etárias e ausências à dezena, e nenhuma parte de 1 a 9 pessoas.

    A faixa etária exata menos o `n_modelo` da análise seriam as poucas pessoas da faixa
    sem cor ou raça ou sem renda.
    """
    faixas = tuple(conteudo["derivadas"]["faixas_etarias"])

    def valor_publicavel(medida, valor):
        if not medida.startswith(NA_ANALISE):
            return valor
        nome = medida.removeprefix(NA_ANALISE)
        if nome in faixas or nome.startswith("sem "):
            return contagem_publicavel(valor)
        poucas = nome.startswith("quem respondeu") and 0 < valor < MINIMO
        return None if poucas else valor

    return [(camada, ano, medida, valor_publicavel(medida, valor))
            for camada, ano, medida, valor in linhas]


def _agregar(dados, medidas):
    """Calcula {nome da medida: expressão} de uma vez só."""
    nomes = list(medidas)
    valores = dados.agg(*medidas.values()).first()
    return {nome: int(valor or 0) for nome, valor in zip(nomes, valores)}


def _contar_bronze(registros):
    selecionado = F.col("selecionado") == "1"
    return _agregar(registros, {
        "registros": F.count("*"),
        # Todo domicílio com entrevista tem uma pessoa responsável, e só uma.
        "domicílios com entrevista": F.count_if(F.col("condicao_domicilio") == "01"),
        "moradores selecionados": F.count_if(selecionado),
        "entrevistas individuais": F.count_if(
            selecionado & (F.col("entrevista_individual") == "1")),
    })


def _contar_prata(entrevistas, conteudo):
    minima = conteudo["derivadas"]["idade_minima"]
    return _agregar(entrevistas, {
        "entrevistas individuais": F.count("*"),
        f"menos de {minima} anos": F.count_if(F.col("idade") < minima),
        f"{minima} anos ou mais": F.count_if(F.col("idade") >= minima),
    })


def _contar_ouro(base, conteudo):
    amostra = _agregar(base, {
        "entrevistas individuais": F.count("*"),
        "estratos": F.count_distinct("estrato"),
        "UPAs": F.count_distinct("upa"),
    })
    analise = {
        "pessoas": F.count("*"),
        "população representada (soma dos pesos)": F.round(F.sum("peso")),
        "estratos": F.count_distinct("estrato"),
        "UPAs": F.count_distinct("upa"),
    }
    faixas = conteudo["derivadas"]["faixas_etarias"]
    for faixa, (minima, _) in faixas.items():
        if minima >= conteudo["derivadas"]["idade_minima"]:
            analise[faixa] = F.count_if(F.col("faixa_etaria") == faixa)
    for valor, rotulo in conteudo["rotulos"]["quem_respondeu"].items():
        analise[f"quem respondeu: {rotulo.lower()}"] = F.count_if(
            F.col("quem_respondeu") == valor)
    analise |= {
        "sem cor ou raça informada": F.count_if(F.col("cor_raca").isNull()),
        "sem faixa de renda (não se aplica)": F.count_if(F.col("faixa_renda").isNull()),
        "sem PHQ-9": F.count_if(F.col("phq9_total").isNull()),
    }
    na_analise = _agregar(base.where("na_analise"), analise)
    return amostra | {f"{NA_ANALISE}{nome}": valor for nome, valor in na_analise.items()}


def _conciliar(numero, por_camada):
    entrevistas = {c: medidas["entrevistas individuais"] for c, medidas in por_camada.items()}
    if len(set(entrevistas.values())) != 1:
        raise ErroPipeline(f"{numero}: entrevistas diferentes entre as camadas: {entrevistas}")


def montar(spark, linhas):
    return spark.createDataFrame(linhas, "camada string, ano int, medida string, valor long")


def gravar_csv(linhas, arquivo):
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    with open(arquivo, "w", encoding="utf-8", newline="") as saida:
        escritor = csv.writer(saida, lineterminator="\n")
        escritor.writerow(COLUNAS)
        escritor.writerows(linhas)
