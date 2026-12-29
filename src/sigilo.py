"""Precaução de sigilo: o que sai das tabelas publicadas antes de gravar.

Os microdados do IBGE são públicos e sem nomes: quem quiser chegar a uma entrevista pode
ler o arquivo original. Esta regra é uma precaução parcial, para que as tabelas do projeto
não sejam o atalho mais fácil. Não é uma garantia de sigilo.

O que ela faz:

1. Nas tabelas da análise, toda parte publicada tem pelo menos MINIMO pessoas, e a
   diferença entre duas partes publicadas, uma dentro da outra, também (ou é zero). Se uma
   categoria não cumpre, a variável inteira sai daquela repetição: com o total e as
   outras, daria para recuperá-la.
2. A repetição sem a entrevista de maior peso difere da principal em uma pessoa por ano. Só
   sai a síntese (analise_sensibilidade), que junta os dois anos e vários grupos.
3. Contagens saem arredondadas à dezena, a população a 10 mil e as estimativas com as
   casas em que são lidas. Isso dificulta contas como o total menos a soma das categorias
   de cor ou raça, que daria as poucas pessoas sem a informação. `contagem_publicavel` faz
   o mesmo em contagens.csv e investigacao_idosos.csv.

O que ela não cobre: contas com três ou mais números. As margens do arredondamento,
combinadas entre si ou com os n exatos dos artigos, ainda podem limitar um grupo a menos
de 10 pessoas. Há um caso conhecido em docs/analise.md, na seção Sigilo.
"""

import numpy as np
import pandas as pd

from src.tabelas import ErroPipeline

MINIMO = 10
DEZENA = 10
POPULACAO = 10_000
TOTAL, TODOS = "total", "Todos"

SO_SINTESE = "sem_maior_peso"
# Quem está em cada repetição publicada. As outras duas mudam só a conta, não as pessoas.
AMOSTRAS = {
    "principal": None, "ajuste_fino": None, "sem_pos_estratificacao": None,
    "so_proprio": ("quem_respondeu", "proprio"),
}

_CELULA = ["ano", "agrupamento", "participacao", "variavel", "grupo"]
_VARIAVEL = ["ano", "amostra", "agrupamento", "variavel"]
_CONTAGENS = {
    "analise_prevalencia": ["n", "casos"],
    "analise_associacao": ["n", "n_modelo", "n_categoria", "n_referencia", "casos_categoria",
                           "casos_referencia"],
}
_CASAS = {
    "analise_prevalencia": {
        "participacao_pct": 1, "participacao_ic_inf": 1, "participacao_ic_sup": 1,
        "prevalencia_pct": 1, "erro_padrao_pp": 2, "ic_inf": 1, "ic_sup": 1, "cv": 2,
        "phq9_media": 2, "phq9_erro_padrao": 3, "phq9_ic_inf": 2, "phq9_ic_sup": 2},
    "analise_associacao": {"estimativa": 2, "erro_padrao": 3, "ic_inf": 2, "ic_sup": 2},
    "analise_literatura": {
        nome: 2 for nome in (
            "projeto", "projeto_ic_inf", "projeto_ic_sup", "projeto_ic_simetrico_inf",
            "projeto_ic_simetrico_sup")},
    "analise_sensibilidade": {"maior_mudanca": 2},
}
# Medidas em % ou pontos percentuais: uma casa.
_PERCENTUAIS = ("prevalencia_pct", "diferenca_pp")
# Três algarismos: bastam para ler e para comparar com 0,05.
_SIGNIFICATIVOS = {
    "analise_associacao": ["p_valor", "q_valor"],
    "analise_testes": ["f", "p_valor", "q_valor"],
}


def publicar(tabelas, base, plano):
    """As tabelas exatas viram as publicáveis. Para se algum par de partes não cumprir a regra."""
    publicas = {
        nome: _arredondar(nome, tabela) for nome, tabela in _suprimir(tabelas).items()}
    problemas = conferir(publicas, base, plano)
    if problemas:
        raise ErroPipeline("sigilo: " + "; ".join(problemas[:5]))
    return publicas


# Supressão ------------------------------------------------------------------------


def _suprimir(tabelas):
    tabelas = {
        nome: tabela[tabela["amostra"] != SO_SINTESE]
        if "amostra" in tabela and nome != "analise_sensibilidade" else tabela
        for nome, tabela in tabelas.items()}
    revelam = _variaveis_que_revelam(tabelas["analise_prevalencia"])
    for nome in ("analise_prevalencia", "analise_associacao"):
        tabela = tabelas[nome]
        fica = ~pd.MultiIndex.from_frame(tabela[_VARIAVEL]).isin(revelam)
        tabelas[nome] = tabela[fica].reset_index(drop=True)
    tabelas["analise_literatura"] = _sem_filtro_que_revela(tabelas["analise_literatura"])
    return {nome: tabela.reset_index(drop=True) for nome, tabela in tabelas.items()}


def _sem_filtro_que_revela(literatura):
    """Os dois filtros de quem respondeu diferem em poucas pessoas? Fica só o de todos.

    As linhas com todos têm os mesmos grupos da tabela de prevalência. Se o filtro do
    artigo é o outro, o estudo fica sem comparação naquele ano.
    """
    do_artigo = literatura["filtro_do_artigo"].astype(bool)
    chave = ["estudo", "ano"]
    pares = literatura[~do_artigo].merge(
        literatura[do_artigo], on=[*chave, "medida", "sexo", "participacao"])
    diferenca = (pares["n_projeto_x"] - pares["n_projeto_y"]).abs()
    revelam = pares.loc[(diferenca > 0) & (diferenca < MINIMO), chave]
    ruim = pd.MultiIndex.from_frame(literatura[chave]).isin(
        set(revelam.itertuples(index=False, name=None)))
    return literatura[~ruim | (do_artigo & (literatura["quem_respondeu"] == "todos"))]


def _variaveis_que_revelam(prevalencia):
    """{(ano, amostra, agrupamento, variável)} com parte ou diferença pequena demais."""
    todas = prevalencia[prevalencia["amostra"] == "principal"].set_index(_CELULA)
    revelam = set()
    for amostra, tabela in prevalencia.groupby("amostra"):
        tabela = tabela.set_index(_CELULA)
        ruim = _pequena(tabela["n"], tabela["casos"])
        if amostra != "principal":
            # Uma parte que ficou vazia não tem linha igual: conta como zero.
            pares = todas.loc[todas.index.get_level_values("agrupamento").isin(
                tabela.index.get_level_values("agrupamento"))]
            menor = tabela[["n", "casos"]].reindex(pares.index, fill_value=0)
            diferenca = pares[["n", "casos"]] - menor
            ruim = pd.concat([ruim, _pequena(diferenca["n"], diferenca["casos"])])
        revelam |= {
            (ano, amostra, agrupamento, variavel)
            for ano, agrupamento, _, variavel, _ in ruim[ruim].index}
    return revelam


def _pequena(n, casos):
    """Poucas pessoas, ou um grupo em que todas têm sintomas. Zero não revela ninguém."""
    return (n > 0) & ((n < MINIMO) | (casos == n))


# Arredondamento -------------------------------------------------------------------


def contagem_publicavel(valor):
    """À dezena; de 1 a 9, None: arredondar para zero diria que não há ninguém."""
    return None if 0 < valor < MINIMO else DEZENA * round(int(valor) / DEZENA)


def _arredondar(nome, tabela):
    tabela = tabela.copy()
    for coluna in _CONTAGENS.get(nome, ()):
        valores = tabela[coluna].astype(float)
        redondo = (valores / DEZENA).round() * DEZENA
        # De 1 a 9 fica vazio: arredondar para zero diria que não há ninguém.
        tabela[coluna] = redondo.where((valores == 0) | (valores >= DEZENA))
    if "populacao" in tabela:
        tabela["populacao"] = (tabela["populacao"] / POPULACAO).round() * POPULACAO
    percentual = tabela["medida"].isin(_PERCENTUAIS) if "medida" in tabela else None
    for coluna, casas in _CASAS.get(nome, {}).items():
        exata = tabela[coluna].astype(float)
        tabela[coluna] = exata.round(casas) + 0.0  # sem "-0"
        if percentual is not None and coluna != "erro_padrao":
            tabela[coluna] = tabela[coluna].where(~percentual, exata.round(1) + 0.0)
    for coluna in _SIGNIFICATIVOS.get(nome, ()):
        tabela[coluna] = tabela[coluna].map(lambda v: float(f"{v:.3g}"))
    return tabela


# Conferência ------------------------------------------------------------------------


def conferir(publicas, base, plano):
    """Refaz, a partir das pessoas, cada parte publicada e procura as que não cumprem a regra.

    Compara todos os pares de partes do mesmo ano, das tabelas da análise, e não só os que a
    supressão conhece. Não procura combinações de três ou mais partes. Devolve a lista de
    problemas, vazia se nenhum par falhar.
    """
    problemas = _conferir_arredondamento(publicas)
    for nome, tabela in publicas.items():
        if "amostra" in tabela and nome != "analise_sensibilidade":
            problemas += [f"{nome}: amostra {amostra} não pode ser publicada"
                          for amostra in set(tabela["amostra"]) - set(AMOSTRAS)]
    partes = {parte for parte in _partes(publicas, plano) if parte[1] in AMOSTRAS}
    for ano, dados in base[base["na_analise"]].groupby("ano"):
        problemas += _conferir_ano(
            ano, dados, sorted((p for p in partes if p[0] == ano), key=str), plano)
    return problemas


def _partes(publicas, plano):
    """(ano, amostra, agrupamento, participação, filtros) de cada número publicado."""
    for linha in publicas["analise_prevalencia"].itertuples():
        yield (linha.ano, linha.amostra, linha.agrupamento, linha.participacao,
               ((linha.variavel, linha.grupo),))
    for linha in publicas["analise_associacao"].itertuples():
        for participacao in (TOTAL, linha.categoria, linha.referencia):
            yield (linha.ano, linha.amostra, linha.agrupamento, participacao,
                   ((linha.variavel, linha.grupo),))
    for linha in publicas["analise_literatura"].itertuples():
        regra = plano["literatura"][linha.estudo]
        filtros = tuple(regra["filtro"].items())
        if linha.sexo != TODOS:
            filtros += (("sexo", linha.sexo),)
        participacoes = [linha.participacao]
        if "/" in linha.participacao:
            participacoes = ["frequente", "infrequente"]
        for participacao in participacoes:
            yield (linha.ano, "so_proprio" if linha.quem_respondeu == "proprio" else "principal",
                   regra["exposicao"], participacao, filtros)


def _conferir_ano(ano, dados, partes, plano):
    if not partes:
        return []
    dentro = np.ones((len(dados), len(partes)), dtype=np.float32)
    iguais = {}

    def igual(coluna, valor):
        if (coluna, valor) not in iguais:
            iguais[coluna, valor] = (dados[coluna] == valor).to_numpy()
        return iguais[coluna, valor]

    for i, (_, amostra, agrupamento, participacao, filtros) in enumerate(partes):
        condicoes = [f for f in filtros if f[0] != TOTAL]
        if participacao != TOTAL:
            condicoes.append((plano["exposicoes"][agrupamento]["coluna"], participacao))
        if AMOSTRAS[amostra]:
            condicoes.append(AMOSTRAS[amostra])
        for condicao in condicoes:
            dentro[:, i] *= igual(*condicao)
    casos = dados["sintomas_depressivos"].to_numpy(dtype=np.float32)
    # Quantas pessoas (e quantos casos) cada par de partes tem em comum.
    comuns = dentro.T @ dentro
    casos_comuns = dentro.T @ (casos[:, None] * dentro)
    n, c = np.diag(comuns), np.diag(casos_comuns)

    problemas = [f"{ano}: parte com poucas pessoas: {partes[i][1:]}"
                 for i in np.flatnonzero(_pequena(n, c))]
    contida = comuns == n[:, None]  # a parte da linha está toda na da coluna
    diferenca, dos_casos = n[None, :] - n[:, None], c[None, :] - c[:, None]
    for menor, maior in np.argwhere(contida & (n[:, None] > 0) & _pequena(diferenca, dos_casos)):
        problemas.append(
            f"{ano}: poucas pessoas separam {partes[menor][1:]} de {partes[maior][1:]}")
    return problemas


def _conferir_arredondamento(publicas):
    problemas = []
    for nome, colunas in _CONTAGENS.items():
        for coluna in colunas:
            if (publicas[nome][coluna].dropna() % DEZENA != 0).any():
                problemas.append(f"{nome}.{coluna}: contagem sem arredondar")
    if (publicas["analise_prevalencia"]["populacao"] % POPULACAO != 0).any():
        problemas.append("analise_prevalencia.populacao: sem arredondar")
    for nome, casas in _CASAS.items():
        for coluna, quantas in casas.items():
            valores = publicas[nome][coluna].dropna().astype(float)
            if not np.allclose(valores, valores.round(quantas), rtol=0, atol=1e-9):
                problemas.append(f"{nome}.{coluna}: mais de {quantas} casas")
    return problemas
