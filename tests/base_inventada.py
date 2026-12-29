"""Uma ouro.base_analitica inventada, para testar a análise sem os dados do IBGE."""

import numpy as np
import pandas as pd

from src import ouro
from src.config import RAIZ
from src.conferir_variaveis import carregar_variaveis

CONTEUDO = carregar_variaveis(RAIZ / "config" / "variaveis.yaml")
CATEGORIAS = {}
for _nome, _, _valor, _ in ouro.listar_categorias(CONTEUDO):
    CATEGORIAS.setdefault(_nome, []).append(_valor)


def montar_ano(ano, semente, estratos=12, por_upa=30):
    """Entre os idosos, quem frequenta tem menos sintomas; entre os jovens, mais."""
    acaso = np.random.default_rng(semente)
    estrato = np.repeat(np.arange(estratos), 5 * por_upa)
    upa = np.repeat(np.arange(estratos * 5), por_upa)
    n = len(upa)

    def sortear(nome, sem=()):
        return acaso.choice([c for c in CATEGORIAS[nome] if c not in sem], n).astype(object)

    idade = acaso.integers(15 if ano == 2019 else 18, 90, n)
    limites = CONTEUDO["derivadas"]["faixas_etarias"]
    faixa = np.array([
        next(nome for nome, (a, b) in limites.items() if a <= i <= b) for i in idade], object)
    freq = sortear("freq_religiao")
    respostas = CATEGORIAS["freq_religiao"]
    grupos = {
        nome: {respostas[int(codigo) - 1]: grupo for grupo, codigos in regra.items()
               for codigo in codigos}
        for nome, regra in CONTEUDO["derivadas"]["participacao_religiosa"].items()
    }
    vai = np.isin(freq, respostas[:2])
    risco = 0.25 + np.where(idade >= 60, -0.15, np.where(idade < 40, 0.15, 0)) * vai
    casos = acaso.random(n) < risco
    phq9 = np.where(casos, acaso.integers(10, 28, n), acaso.integers(0, 10, n))

    escolaridade = sortear("escolaridade")
    niveis = CATEGORIAS["escolaridade"]
    grupo_de = {niveis[int(codigo) - 1]: grupo for grupo, codigos in
                CONTEUDO["derivadas"]["escolaridade_grupo"].items() for codigo in codigos}
    base = pd.DataFrame({
        "id_pessoa": [f"{ano}-{i:05d}" for i in range(n)], "ano": ano,
        "estrato": estrato.astype(str), "upa": upa.astype(str),
        "peso_sem_calibracao": acaso.gamma(2, 100, n) + 20,
        "pos_estrato": np.where(idade < 40, "a", "b"),
        "idade": idade, "faixa_etaria": faixa, "na_analise": idade >= 18,
        "sexo": sortear("sexo"), "cor_raca": sortear("cor_raca"),
        "escolaridade": escolaridade, "faixa_renda": sortear("faixa_renda"),
        "escolaridade_grupo": [grupo_de[e] for e in escolaridade],
        "regiao": sortear("regiao"), "freq_religiao": freq,
        **{f"participacao_{nome}": [mapa[f] for f in freq] for nome, mapa in grupos.items()},
        "phq9_total": phq9, "sintomas_depressivos": phq9 >= 10,
        "quem_respondeu": acaso.choice(CATEGORIAS["quem_respondeu"], n, p=[0.9, 0.08, 0.02]),
    })
    base.loc[:2, "cor_raca"] = None
    base.loc[3:5, "faixa_renda"] = None
    base["projecao"] = base["pos_estrato"].map({"a": 400_000.0, "b": 600_000.0})
    somas = base.groupby("pos_estrato")["peso_sem_calibracao"].transform("sum")
    base["peso"] = base["peso_sem_calibracao"] * base["projecao"] / somas
    return base


def montar_base():
    return pd.concat([montar_ano(2013, 1), montar_ano(2019, 2)], ignore_index=True)
