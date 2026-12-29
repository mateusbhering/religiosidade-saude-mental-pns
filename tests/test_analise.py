"""Testes da análise com dados inventados, sem Spark."""

import copy
import re

import numpy as np
import pandas as pd
import polars as pl
import pytest
import statsmodels.api as sm
import svy
from scipy import stats

from src import analise, resumo
from src.config import carregar_config
from src.desenho import benjamini_hochberg
from src.tabelas import ErroPipeline
from tests.base_inventada import CATEGORIAS, montar_ano, montar_base

PLANO = analise.carregar_plano(carregar_config())


@pytest.fixture(scope="module")
def base():
    return montar_base()


@pytest.fixture(scope="module")
def tabelas(base):
    return analise.calcular(base, CATEGORIAS, PLANO)


def escolher(tabela, **filtros):
    for coluna, valor in ({"amostra": "principal", "agrupamento": "principal"} | filtros).items():
        tabela = tabela[tabela[coluna] == valor]
    return tabela


def uma(tabela, **filtros):
    achadas = escolher(tabela, **filtros)
    assert len(achadas) == 1
    return achadas.iloc[0]


# O que foi decidido antes de ver os resultados -----------------------------------


def test_plano_decidido_antes_dos_resultados():
    assert PLANO["exposicoes"]["principal"] == {
        "coluna": "participacao_principal", "referencia": "infrequente"}
    assert PLANO["grupos"] == [
        "faixa_etaria", "sexo", "faixa_renda", "escolaridade_grupo", "cor_raca", "regiao"]
    assert PLANO["precisao"] == {"minimo_casos": 30, "cv_imprecisa": 0.30, "cv_cautela": 0.15}
    assert PLANO["nivel_confianca"] == 0.95
    # Os dois artigos são comparados com o corte que reproduz a distribuição deles.
    assert {regra["exposicao"] for regra in PLANO["literatura"].values()} == {"alternativo"}


# Prevalências ---------------------------------------------------------------------


def test_prevalencia_n_e_casos_por_grupo(base, tabelas):
    dados = base[(base["ano"] == 2019) & (base["idade"] >= 18)]
    dados = dados[(dados["sexo"] == "Mulher") & (dados["participacao_principal"] == "frequente")]
    linha = uma(tabelas["analise_prevalencia"], ano=2019, variavel="sexo", grupo="Mulher",
                participacao="frequente")

    assert linha["n"] == len(dados)
    assert linha["casos"] == dados["sintomas_depressivos"].sum()
    assert linha["prevalencia_pct"] == pytest.approx(
        100 * np.average(dados["sintomas_depressivos"], weights=dados["peso"]))
    assert linha["phq9_media"] == pytest.approx(
        np.average(dados["phq9_total"], weights=dados["peso"]))
    assert linha["ic_inf"] < linha["prevalencia_pct"] < linha["ic_sup"]


def test_menores_de_18_ficam_fora_das_estimativas_e_dentro_do_desenho(base, tabelas):
    total = uma(tabelas["analise_prevalencia"], ano=2019, variavel="total",
                agrupamento="nenhum")
    assert (base["idade"] < 18).any()
    assert total["n"] == ((base["ano"] == 2019) & (base["idade"] >= 18)).sum()
    assert "15 a 17 anos" not in set(tabelas["analise_prevalencia"]["grupo"])

    ano = analise.Ano(base[base["ano"] == 2019], PLANO, CATEGORIAS)
    assert len(ano.desenho.peso) == (base["ano"] == 2019).sum()


def test_cada_grupo_soma_o_total(tabelas):
    prevalencia = escolher(tabelas["analise_prevalencia"])
    for variavel in PLANO["grupos"]:
        if variavel in ("cor_raca", "faixa_renda"):
            continue  # têm pessoas sem informação
        for ano in (2013, 2019):
            grupos = escolher(prevalencia, ano=ano, variavel=variavel)
            total = escolher(prevalencia, ano=ano, variavel="total")
            assert grupos["n"].sum() == total["n"].sum()
            assert grupos["casos"].sum() == total["casos"].sum()


def test_precisao(base):
    ano = analise.Ano(base[base["ano"] == 2013], PLANO, CATEGORIAS)

    assert ano.precisao(0.10, 0.010, 30) == "boa"
    assert ano.precisao(0.10, 0.016, 30) == "cautela"
    assert ano.precisao(0.10, 0.031, 30) == "imprecisa"
    assert ano.precisao(0.10, 0.010, 29) == "imprecisa"
    assert ano.precisao(0.0, 0.0, 0) == "imprecisa"


# Associações --------------------------------------------------------------------------


def test_sentido_das_medidas(tabelas):
    """Nos dados inventados, frequentar vem com menos sintomas nos idosos e mais nos jovens."""
    for ano in (2013, 2019):
        for grupo, menos in (("60 anos ou mais", True), ("25 a 39 anos", False)):
            linhas = escolher(tabelas["analise_associacao"], ano=ano, grupo=grupo).set_index(
                "medida")["estimativa"]
            assert (linhas[["rp_bruta", "rp_ajustada"]] < 1).all() == menos
            assert (linhas[["diferenca_pp", "diferenca_media_bruta",
                            "diferenca_media_ajustada"]] < 0).all() == menos


def test_medidas_brutas_vem_das_prevalencias(tabelas):
    chave = {"ano": 2013, "variavel": "regiao", "grupo": "Sul"}
    p1, p0 = (uma(tabelas["analise_prevalencia"], **chave, participacao=p)["prevalencia_pct"]
              for p in ("frequente", "infrequente"))
    linhas = escolher(tabelas["analise_associacao"], **chave).set_index("medida")

    assert linhas.loc["rp_bruta", "estimativa"] == pytest.approx(p1 / p0)
    assert linhas.loc["diferenca_pp", "estimativa"] == pytest.approx(p1 - p0)


@pytest.mark.parametrize("variavel, grupo", [("total", "Todos"), ("sexo", "Mulher")])
def test_modelos_ajustados_iguais_aos_do_statsmodels(base, tabelas, variavel, grupo):
    dados = base[(base["ano"] == 2019) & (base["idade"] >= 18)]
    ajuste = [v for v in PLANO["grupos"] if v != variavel]
    if variavel != "total":
        dados = dados[dados[variavel] == grupo]
    dados = dados.dropna(subset=ajuste)
    x = pd.get_dummies(dados[ajuste], drop_first=True, dtype=float)
    x.insert(0, "participa", (dados["participacao_principal"] == "frequente").astype(float))
    x = sm.add_constant(x)
    y = dados["sintomas_depressivos"].astype(float)
    poisson = sm.GLM(y, x, family=sm.families.Poisson(), var_weights=dados["peso"]).fit(tol=1e-12)
    linear = sm.WLS(dados["phq9_total"].astype(float), x, weights=dados["peso"]).fit()

    linhas = escolher(tabelas["analise_associacao"], ano=2019, variavel=variavel,
                      grupo=grupo).set_index("medida")["estimativa"]
    assert linhas["rp_ajustada"] == pytest.approx(np.exp(poisson.params["participa"]))
    assert linhas["diferenca_media_ajustada"] == pytest.approx(linear.params["participa"])


def test_seis_categorias_contra_nenhuma_vez(tabelas):
    linhas = escolher(tabelas["analise_associacao"], agrupamento="seis_categorias", ano=2013)

    assert set(linhas["referencia"]) == {"Nenhuma vez"}
    assert set(linhas["categoria"]) == set(CATEGORIAS["freq_religiao"][:5])
    assert set(linhas["variavel"]) == {"total", "faixa_etaria"}


def test_grupo_sem_nenhum_caso_aparece_sem_estimativa(base):
    dados = base.copy()
    quais = (dados["regiao"] == "Sul") & (dados["participacao_principal"] == "frequente")
    dados.loc[quais, ["phq9_total", "sintomas_depressivos"]] = [0, False]
    tabelas = analise.calcular(dados[dados["ano"] == 2013], CATEGORIAS, PLANO)
    linhas = escolher(tabelas["analise_associacao"], grupo="Sul").set_index("medida")

    assert linhas.loc["rp_bruta":"rp_ajustada", "estimativa"].isna().all()
    assert linhas.loc["diferenca_pp", "estimativa"] < 0
    assert linhas.loc["rp_bruta", "precisao"] == "imprecisa"
    assert linhas.loc["rp_bruta":"rp_ajustada", ["n_modelo", "gl"]].isna().all(axis=None)
    contagem = uma(tabelas["analise_comparacoes"], medida="rp_ajustada", nivel="subgrupos")
    assert (contagem["testes"], contagem["nao_estimaveis"]) == (26, 1)
    interacao = escolher(tabelas["analise_testes"], variavel="regiao", desfecho="sintomas")
    assert set(interacao["grupos_fora"]) == {"Sul"}

    # O resumo não confunde "sem estimativa" com "intervalo inclui 1".
    texto = resumo.montar(tabelas, PLANO)
    for medida in ("bruta", "ajustada"):
        lista = re.search(rf"\*\*RP {medida}, 2013\*\*, 27.*?(?=\n\n\*\*|\n## )", texto, re.S)[0]
        razoes = escolher(tabelas["analise_associacao"], medida=f"rp_{medida}")
        razoes = razoes[razoes["variavel"] != "total"]
        assert f"(o intervalo inclui 1): {(razoes['p_valor'] >= 0.05).sum()} subgrupos" in lista
        assert re.search(r"Não estimável .*: 1 subgrupos", lista)


def test_modelo_ajustado_conta_so_quem_entrou_nele(base):
    """Quem não tem cor ou renda sai do modelo, do n_modelo e dos graus de liberdade."""
    dados = base[base["ano"] == 2019].copy()
    # Uma UPA inteira sem renda: o modelo perde uma UPA, e a medida bruta, não.
    dados.loc[dados["upa"] == dados["upa"].iloc[-1], "faixa_renda"] = None
    ano = analise.Ano(dados, PLANO, CATEGORIAS)
    linhas = {x["medida"]: x for x in ano.comparar(
        "participacao_principal", "infrequente", "sintomas", ano.analise)}
    completos = ano.analise & ano.base[PLANO["grupos"]].notna().all(axis=1).to_numpy()
    bruta, ajustada = linhas["rp_bruta"], linhas["rp_ajustada"]

    assert bruta["n"] == bruta["n_modelo"] == ajustada["n"] == ano.analise.sum()
    assert ajustada["n_modelo"] == completos.sum() < ajustada["n"]
    assert ajustada["gl"] == ano.desenho.graus_de_liberdade(completos) == bruta["gl"] - 1
    # O intervalo usa mesmo esses graus de liberdade.
    margem = np.log(ajustada["ic_sup"] / ajustada["estimativa"]) / ajustada["erro_padrao"]
    assert margem == pytest.approx(stats.t.ppf(0.975, ajustada["gl"]))


def test_prevalencia_sem_intervalo_informa_o_motivo(base):
    ano = analise.Ano(base[base["ano"] == 2013], PLANO, CATEGORIAS)
    uma_upa = ano.analise & (ano.base["upa"] == ano.base["upa"].iloc[0]).to_numpy()
    sintomas = ano.y["sintomas"] == 1

    linha = ano.descrever(uma_upa, uma_upa)
    assert np.isnan(linha["ic_inf"]) and "zero graus de liberdade" in linha["motivo_sem_ic"]
    sem_casos = ano.analise & ~sintomas
    assert ano.descrever(sem_casos, sem_casos)["motivo_sem_ic"] == "nenhum caso na amostra"
    assert ano.descrever(ano.analise, ano.analise)["motivo_sem_ic"] is None


def test_interacao_separada_compara_as_razoes_publicadas(base, tabelas):
    """Com dois grupos, o teste é o da diferença entre as duas RP ajustadas."""
    ano = analise.Ano(base[base["ano"] == 2013], PLANO, CATEGORIAS)
    teste = ano.testar_interacao(
        "principal", ano.analise, "sexo", "sintomas", "ajustado_separado", "razao")
    homem, mulher = (
        ano._ajustado("participacao_principal", "infrequente", ["frequente"], ano.y["sintomas"],
                      ano.analise & ano.igual("sexo", sexo), True, "sexo", False)[0]["frequente"]
        for sexo in ("Homem", "Mulher"))
    publicada = uma(tabelas["analise_associacao"], ano=2013, grupo="Mulher", medida="rp_ajustada")
    assert np.exp(mulher.valor[0]) == pytest.approx(publicada["estimativa"])
    diferenca = analise.Estimativa(mulher.valor - homem.valor,
                                   mulher.influencia - homem.influencia)
    t = diferenca.valor[0] / ano.desenho.erro_padrao(diferenca)[0]
    assert teste["f"] == pytest.approx(t**2)


def test_categoria_do_ajuste_sem_casos_nao_muda_a_razao(base):
    """Quem está em uma categoria sem casos sai do modelo: é o limite da conta completa."""
    dados = base[base["ano"] == 2013].copy()
    dados.loc[dados["cor_raca"] == "Amarela", ["phq9_total", "sintomas_depressivos"]] = [0, False]
    ano = analise.Ano(dados, PLANO, CATEGORIAS)
    nossa = next(x for x in ano.comparar("participacao_principal", "infrequente", "sintomas",
                                         ano.analise) if x["medida"] == "rp_ajustada")
    completos = ano.base.dropna(subset=PLANO["grupos"])
    x = pd.get_dummies(completos[PLANO["grupos"]], dtype=float)
    x = x.drop(columns=[c for v in PLANO["grupos"]
                        for c in [next(c for c in x if c.startswith(v) and "Amarela" not in c)]])
    x.insert(0, "participa", (completos["participacao_principal"] == "frequente").astype(float))
    modelo = sm.GLM(completos["sintomas_depressivos"].astype(float), sm.add_constant(x),
                    family=sm.families.Poisson(), var_weights=completos["peso"]).fit(maxiter=30)

    assert nossa["estimativa"] == pytest.approx(np.exp(modelo.params["participa"]), rel=1e-5)


# Testes conjuntos -----------------------------------------------------------------------


def test_interacao_com_a_idade_e_detectada_e_a_ausente_nao_e_inventada(tabelas):
    testes = escolher(tabelas["analise_testes"], tipo="interacao")

    assert (testes[testes["variavel"] == "faixa_etaria"]["p_valor"] < 0.01).all()
    # Nas outras cinco variáveis não há interação: uns 5% ficam abaixo de 0,05 por acaso.
    assert (testes[testes["variavel"] != "faixa_etaria"]["p_valor"] < 0.05).mean() < 0.25


def test_interacao_igual_a_do_svy(base):
    dados = base[base["ano"] == 2013]
    ano = analise.Ano(dados, PLANO, CATEGORIAS, pos_estratificar=False)
    nosso = ano.testar_interacao("principal", ano.analise, "sexo", "sintomas", "bruto", "razao")

    participa = (ano.base["participacao_principal"] == "frequente").astype(float)
    mulher = (ano.base["sexo"] == "Mulher").astype(float)
    amostra = svy.Sample(pl.DataFrame({
        "y": ano.y["sintomas"], "participa": participa.to_numpy(), "mulher": mulher.to_numpy(),
        "produto": (participa * mulher).to_numpy(), "peso": ano.desenho.peso,
        "estrato": ano.base["estrato"].to_list(), "upa": ano.base["upa"].to_list(),
    }), svy.Design(stratum="estrato", psu="upa", wgt="peso"))
    dele = amostra.glm.count("y", x=["participa", "mulher", "produto"]).to_polars().row(
        3, named=True)

    # Com um contraste só, F é o quadrado do t.
    assert nosso["f"] == pytest.approx((dele["est"] / dele["se"]) ** 2, rel=1e-5)
    assert nosso["gl_numerador"] == 1


# Comparações múltiplas ---------------------------------------------------------------------


def test_q_e_calculado_na_familia_dos_subgrupos_dos_dois_anos(tabelas):
    ajustadas = escolher(tabelas["analise_associacao"], medida="rp_ajustada")
    subgrupos = ajustadas[ajustadas["variavel"] != "total"]

    assert len(subgrupos) == 54
    assert subgrupos["q_valor"].to_numpy() == pytest.approx(
        benjamini_hochberg(subgrupos["p_valor"]))
    assert ajustadas[ajustadas["variavel"] == "total"]["q_valor"].isna().all()


def test_contagem_das_comparacoes(tabelas):
    contagem = uma(tabelas["analise_comparacoes"], medida="rp_ajustada", nivel="subgrupos")
    dados = escolher(tabelas["analise_associacao"], medida="rp_ajustada")
    dados = dados[dados["variavel"] != "total"]

    assert contagem["testes"] == 54
    assert contagem["esperados_ao_acaso"] == pytest.approx(2.7)
    assert contagem["p_menor_005_a_menos"] == (dados["ic_sup"] < 1).sum()
    assert contagem["p_menor_005_a_mais"] == (dados["ic_inf"] > 1).sum()


# Sensibilidade e literatura -------------------------------------------------------------------


def test_sensibilidades(base, tabelas):
    associacao = tabelas["analise_associacao"]
    assert set(associacao["amostra"]) == {"principal", *PLANO["sensibilidades"]}

    def total(amostra, medida="rp_bruta"):
        return uma(associacao, amostra=amostra, ano=2019, variavel="total", medida=medida)

    adultos = base[(base["ano"] == 2019) & (base["idade"] >= 18)]
    assert total("so_proprio")["n"] == (adultos["quem_respondeu"] == "proprio").sum()
    # Calculada aqui, mas nunca gravada: ver test_sigilo.py.
    assert total("sem_maior_peso")["n"] == len(adultos) - 1
    # Só o erro-padrão muda sem a pós-estratificação.
    principal, sem_pos = total("principal"), total("sem_pos_estratificacao")
    assert sem_pos["estimativa"] == pytest.approx(principal["estimativa"])
    assert sem_pos["erro_padrao"] != pytest.approx(principal["erro_padrao"], rel=1e-6)
    fino = escolher(associacao, amostra="ajuste_fino")
    assert set(fino["medida"]) == {"rp_ajustada", "diferenca_media_ajustada"}
    # As sensibilidades só repetem o agrupamento principal.
    outras = associacao[associacao["amostra"] != "principal"]
    assert set(outras["agrupamento"]) == {"principal"}


def test_literatura_usa_o_filtro_e_o_sentido_de_cada_artigo(base, tabelas):
    literatura = tabelas["analise_literatura"].set_index(
        ["estudo", "ano", "medida", "sexo", "participacao"])
    outro = literatura[~literatura["filtro_do_artigo"]]
    literatura = literatura[literatura["filtro_do_artigo"]]
    adultos = base[base["ano"] == 2019]
    jovens = adultos[adultos["faixa_etaria"] == "18 a 24 anos"]

    assert literatura.loc[("jovens", 2019, "prevalencia_pct", "Todos", "total"), "n_projeto"] == (
        jovens["quem_respondeu"] == "proprio").sum()
    # E o filtro contrário aparece ao lado, só para os jovens.
    total = ("prevalencia_pct", "Todos", "total")
    assert outro.loc[("jovens", 2019, *total), "n_projeto"] == len(jovens)
    assert outro.loc[("jovens", 2013, *total), "quem_respondeu"] == "proprio"
    assert len(outro) == 6
    idosos = {"ano": 2019, "agrupamento": "alternativo", "grupo": "60 anos ou mais"}
    nossa = uma(tabelas["analise_associacao"], **idosos, medida="rp_bruta")
    dele = literatura.loc[("idosos", 2019, "rp_bruta", "Todos", "infrequente / frequente")]
    assert dele["projeto"] == pytest.approx(1 / nossa["estimativa"])
    assert dele["projeto_ic_inf"] == pytest.approx(1 / nossa["ic_sup"])
    assert dele["publicado"] == 1.29


# Execução ---------------------------------------------------------------------------------------


def test_ordem_das_linhas_e_paralelismo_nao_mudam_nada(base, tabelas):
    outra = analise.calcular(
        base.sample(frac=1, random_state=3), CATEGORIAS, PLANO, processos=2)
    for nome, tabela in tabelas.items():
        pd.testing.assert_frame_equal(
            tabela.reset_index(drop=True), outra[nome].reset_index(drop=True))


def test_para_com_valor_sem_categoria_ou_ausente(base):
    dados = base.copy()
    dados.loc[0, "regiao"] = "Atlântida"
    with pytest.raises(ErroPipeline, match="regiao.*Atlântida"):
        analise.calcular(dados, CATEGORIAS, PLANO)
    dados = base.copy()
    dados["participacao_principal"] = dados["participacao_principal"].where(dados.index != 0)
    with pytest.raises(ErroPipeline, match="participacao_principal"):
        analise.calcular(dados, CATEGORIAS, PLANO)


def test_nenhuma_tabela_tem_dado_por_pessoa(tabelas):
    proibidas = {"id_pessoa", "upa", "estrato", "peso", "domicilio", "uf", "idade"}
    for nome, tabela in tabelas.items():
        assert not proibidas & set(tabela.columns), nome
        assert list(tabela.columns) == analise.colunas(nome)


# Resumo ------------------------------------------------------------------------------------------


@pytest.mark.parametrize("valor, casas, texto", [
    (1234.5, 1, "1.234,5"), (0.895, 2, "0,90"), (-0.04, 1, "0,0"), (-1.25, 2, "-1,25"),
    (60202, 0, "60.202"), (float("nan"), 2, "–"),
])
def test_numero_em_portugues(valor, casas, texto):
    assert resumo.numero(valor, casas) == texto


def test_resumo_mostra_todos_os_subgrupos_e_o_sentido_certo(tabelas):
    texto = resumo.montar(tabelas, PLANO)
    for ano in (2013, 2019):
        secao = re.search(rf"^### {ano}\n(.*?)(?=^##)", texto, re.S | re.M)[1]
        assert len(re.findall(r"^\| (?!Variável|---)", secao, re.M)) == 27
    # Nos dados inventados, os idosos entram na lista "menos" e os de 25 a 39, na "mais".
    ajustada = re.search(r"\*\*RP ajustada, 2013\*\*.*?(?=\n\n\*\*|\n## )", texto, re.S)[0]
    menos, mais = (
        " ".join(l for l in ajustada.splitlines() if l.startswith(f"- {sentido} sintomas"))
        for sentido in ("Menos", "Mais"))
    assert "60 anos ou mais" in menos and "60 anos ou mais" not in mais
    assert "25 a 39 anos" in mais and "25 a 39 anos" not in menos
    assert "nan" not in texto


def test_a_referencia_vem_do_plano():
    """Trocar a referência no plano inverte a razão."""
    plano = copy.deepcopy(PLANO)
    plano["exposicoes"]["principal"]["referencia"] = "frequente"
    dados = montar_ano(2013, 5)
    razoes = []
    for p in (PLANO, plano):
        ano = analise.Ano(dados, p, CATEGORIAS)
        regra = p["exposicoes"]["principal"]
        razoes.append(next(x["estimativa"] for x in ano.comparar(
            regra["coluna"], regra["referencia"], "sintomas", ano.analise)
            if x["medida"] == "rp_ajustada"))
    assert razoes[0] == pytest.approx(1 / razoes[1])
