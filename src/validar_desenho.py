"""Confere os erros-padrão do projeto, nos dados reais, por dois caminhos independentes.

Uso, depois do pipeline: python -m src.validar_desenho

1. svy: outra implementação de linearização de Taylor. Parte do peso sem calibração e
   refaz a pós-estratificação. Deve dar o mesmo número.
2. Bootstrap de Rao e Wu: sorteia UPAs de novo dentro de cada estrato, recalibra os
   pesos e refaz a conta toda. Não usa linearização. Deve dar um número próximo.

Grava resultados/validacao_desenho.csv. Roda só localmente, sem Spark.
"""

import sys
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context

import numpy as np
import pandas as pd

from src import ouro
from src.analise import Ano, carregar_plano
from src.config import carregar_config
from src.desenho import ajustar_poisson
from src.tabelas import ler_sem_spark

REPLICAS = 2000
SEMENTE = 20261229
# Grande, médio, pequeno e muito pequeno (este, marcado como impreciso na análise).
SUBGRUPOS = (
    (None, "Todos"), ("faixa_etaria", "60 anos ou mais"), ("faixa_etaria", "18 a 24 anos"),
    ("cor_raca", "Amarela"),
)
# Tão pequeno que, em parte dos sorteios, alguma categoria do ajuste fica sem ninguém.
SEM_AJUSTE_NO_BOOTSTRAP = {"Amarela"}


def do_projeto(ano, exposicao):
    """{(subgrupo, medida): (estimativa, erro-padrão)}; razões em logaritmo."""
    regra, saida = ano.plano["exposicoes"][exposicao], {}
    for variavel, grupo in SUBGRUPOS:
        dominio = _dominio(ano, variavel, grupo)
        for categoria in ("frequente", "infrequente"):
            media = ano.desenho.media(
                ano.y["sintomas"], dominio & ano.igual(regra["coluna"], categoria))
            saida[grupo, f"prevalencia {categoria}"] = (
                media.valor[0], ano.desenho.erro_padrao(media)[0])
        for linha in ano.comparar(regra["coluna"], regra["referencia"], "sintomas", dominio,
                                  fora_do_ajuste=variavel):
            if linha["medida"] != "diferenca_pp":
                saida[grupo, f"log {linha['medida']}"] = (
                    np.log(linha["estimativa"]), linha["erro_padrao"])
    return saida


def _dominio(ano, variavel, grupo):
    return ano.analise if variavel is None else ano.analise & ano.igual(variavel, grupo)


def _modelo(ano, exposicao, variavel, grupo):
    """Matriz e domínio do modelo ajustado, com a participação na segunda coluna."""
    coluna = ano.plano["exposicoes"][exposicao]["coluna"]
    colunas, dominio = ano.covariaveis(
        _dominio(ano, variavel, grupo), ano.y["sintomas"], True, (variavel,))
    participa = ano.igual(coluna, "frequente").astype(float)
    return np.column_stack([np.ones(len(participa)), participa, *colunas]), dominio


def pelo_svy(ano, exposicao):
    # Só esta validação usa o svy e o polars.
    import polars as pl
    import svy

    base = ano.base
    coluna = ano.plano["exposicoes"][exposicao]["coluna"]
    dados = {nome: base[nome].to_numpy() for nome in ("estrato", "upa", "pos_estrato")}
    dados |= {"base": base["peso_sem_calibracao"].to_numpy(), "y": ano.y["sintomas"],
              "participa": ano.igual(coluna, "frequente").astype(float)}
    totais = base.groupby("pos_estrato")["projecao"].first().to_dict()
    saida = {}
    for variavel, grupo in SUBGRUPOS:
        x, no_modelo = _modelo(ano, exposicao, variavel, grupo)
        nomes = [f"x{i}" for i in range(1, x.shape[1])]
        dominio = _dominio(ano, variavel, grupo)
        tabela = pl.DataFrame(dados | dict(zip(nomes, x.T[1:], strict=True)) | {
            "no_modelo": no_modelo, "no_grupo": dominio,
            "sim": dominio & (dados["participa"] == 1),
            "nao": dominio & (dados["participa"] == 0),
        })
        amostra = svy.Sample(tabela, svy.Design(
            stratum="estrato", psu="upa", wgt="base")).weighting.poststratify(
                totais, cells="pos_estrato")
        for categoria, quem in (("frequente", "sim"), ("infrequente", "nao")):
            linha = amostra.estimation.mean("y", where=svy.col(quem)).to_polars().row(
                0, named=True)
            saida[grupo, f"prevalencia {categoria}"] = (linha["est"], linha["se"])
        for medida, colunas, quem in (("bruta", ["x1"], "no_grupo"),
                                      ("ajustada", nomes, "no_modelo")):
            linha = amostra.glm.count("y", x=colunas, where=svy.col(quem)).to_polars().row(
                1, named=True)
            saida[grupo, f"log rp_{medida}"] = (linha["est"], linha["se"])
    return saida


def pelo_bootstrap(ano, exposicao, replicas=REPLICAS, semente=SEMENTE):
    """{(subgrupo, medida): (média das réplicas, desvio-padrão das réplicas)}."""
    desenho, y = ano.desenho, ano.y["sintomas"]
    coluna = ano.plano["exposicoes"][exposicao]["coluna"]
    sorteios = _sortear_upas(desenho, replicas, np.random.default_rng(semente))
    base = ano.base["peso_sem_calibracao"].to_numpy()
    _, pos = np.unique(ano.base["pos_estrato"].to_numpy(dtype=str), return_inverse=True)
    totais = np.bincount(pos, desenho.peso)

    contas = []
    for variavel, grupo in SUBGRUPOS:
        participa = ano.igual(coluna, "frequente")
        dominio = _dominio(ano, variavel, grupo)
        x, no_modelo = _modelo(ano, exposicao, variavel, grupo)
        # Quem tem as mesmas características pode ser somado: a regressão é a mesma.
        perfis, perfil = np.unique(x[no_modelo], axis=0, return_inverse=True)
        contas.append((grupo, dominio & participa, dominio & ~participa,
                       no_modelo, perfis, perfil.ravel()))

    valores = {}
    for sorteio in sorteios:
        peso = base * sorteio[desenho.upa_da_pessoa]
        soma = np.bincount(pos, peso)
        # Um pós-estrato pequeno pode não ser sorteado: a população dele some da réplica.
        peso = peso * np.divide(totais, soma, out=np.zeros(len(soma)), where=soma > 0)[pos]
        for grupo, sim, nao, no_modelo, perfis, perfil in contas:
            p1 = (peso[sim] @ y[sim]) / peso[sim].sum()
            p0 = (peso[nao] @ y[nao]) / peso[nao].sum()
            medidas = {"prevalencia frequente": p1, "prevalencia infrequente": p0,
                       "log rp_bruta": np.log(p1 / p0)}
            w = np.bincount(perfil, peso[no_modelo], minlength=len(perfis))
            casos = np.bincount(perfil, (peso * y)[no_modelo], minlength=len(perfis))
            tem = w > 0
            if grupo not in SEM_AJUSTE_NO_BOOTSTRAP:
                medidas["log rp_ajustada"] = _razao_ajustada(perfis[tem], w[tem], casos[tem])
            for medida, valor in medidas.items():
                valores.setdefault((grupo, medida), []).append(valor)
    return {chave: (np.mean(v), np.std(v, ddof=1)) for chave, v in valores.items()}


def _razao_ajustada(perfis, w, casos):
    """Como na análise: categoria do ajuste sem nenhum caso no sorteio sai do modelo."""
    vazias = 2 + np.flatnonzero(casos @ perfis[:, 2:] == 0)
    ficam = (perfis[:, vazias] == 0).all(axis=1)
    perfis = np.delete(perfis[ficam], vazias, axis=1)
    w, casos = w[ficam], casos[ficam]
    return ajustar_poisson(casos / w, perfis, w / w.mean(), 1e-6)[0][1]


def _sortear_upas(desenho, replicas, acaso):
    """Fator de cada UPA em cada réplica: sorteia n - 1 das n UPAs do estrato, com
    reposição, e multiplica por n / (n - 1)."""
    fatores = np.empty((replicas, desenho.n_upas))
    for estrato in range(desenho.n_estratos):
        upas = np.flatnonzero(desenho.estrato_da_upa == estrato)
        n = len(upas)
        fatores[:, upas] = acaso.multinomial(n - 1, np.full(n, 1 / n), replicas) * n / (n - 1)
    return fatores


def _comparar_ano(dados, categorias, plano, replicas):
    ano = Ano(dados, plano, categorias)
    nosso = do_projeto(ano, "principal")
    linhas = []
    for metodo, conta in (
        ("svy", pelo_svy(ano, "principal")),
        (f"bootstrap de {replicas} réplicas", pelo_bootstrap(ano, "principal", replicas)),
    ):
        for chave, (outro_valor, outro_ep) in conta.items():
            (grupo, medida), (valor, ep) = chave, nosso[chave]
            linhas.append({
                "ano": ano.numero, "metodo": metodo, "grupo": grupo, "medida": medida,
                "projeto": valor, "outro": outro_valor, "ep_projeto": ep,
                "ep_outro": outro_ep, "razao_ep": ep / outro_ep,
            })
    return linhas


def executar(config, replicas=REPLICAS):
    plano = carregar_plano(config)
    base = ler_sem_spark(config, "ouro", ouro.BASE)
    categorias = (ler_sem_spark(config, "ouro", ouro.CATEGORIAS).sort_values("ordem")
                  .groupby("variavel")["valor"].agg(list).to_dict())
    argumentos = [(dados, categorias, plano, replicas) for _, dados in base.groupby("ano")]
    with ProcessPoolExecutor(2, get_context("spawn")) as executor:
        partes = list(executor.map(_comparar_ano, *zip(*argumentos)))
    tabela = pd.DataFrame([linha for parte in partes for linha in parte])
    tabela.to_csv(config["caminhos"]["resultados"] / "validacao_desenho.csv", index=False,
                  float_format="%.6g", lineterminator="\n", encoding="utf-8")
    return tabela


def main():
    inicio = time.monotonic()
    warnings.simplefilter("error", RuntimeWarning)
    tabela = executar(carregar_config())
    print(tabela.round(5).to_string(index=False))
    print(f"Validação concluída em {time.monotonic() - inicio:.0f} s.")
    # O svy faz a mesma conta: qualquer diferença além do arredondamento é erro.
    svy = tabela[tabela["metodo"] == "svy"]
    igual = (np.allclose(svy["projeto"], svy["outro"], rtol=1e-5)
             and np.allclose(svy["razao_ep"], 1, atol=1e-5))
    if not igual:
        print("ERRO: os resultados não são iguais aos do svy.", file=sys.stderr)
    return 0 if igual else 1


if __name__ == "__main__":
    sys.exit(main())
