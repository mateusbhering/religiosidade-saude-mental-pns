"""Testes do dashboard Streamlit com AppTest (headless, sem navegador, sem Spark)."""

import ast

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from src import dashboard_dados
from src.config import RAIZ, carregar_config
from src.tabelas import pasta_local

CONFIG = carregar_config()
APP_PATH = str(RAIZ / "app.py")


def _exigir_ouro():
    if not pasta_local(CONFIG, "ouro", "analise_associacao").exists():
        pytest.skip("falta a camada ouro.analise_*: rode python -m src.pipeline")


def test_formatar_contagem_sigilo_trata_ausente():
    assert dashboard_dados.formatar_contagem_sigilo(np.nan) == "< 10 (omitido)"
    assert dashboard_dados.formatar_contagem_sigilo(None) == "< 10 (omitido)"
    assert dashboard_dados.formatar_contagem_sigilo(88530) == "88.530"


def test_dashboard_nao_acessa_base_analitica(monkeypatch):
    _exigir_ouro()
    chamadas = []
    from src import graficos

    original = graficos.ler_sem_spark

    def espiar(config, camada, tabela, colunas=None):
        chamadas.append((camada, tabela))
        return original(config, camada, tabela, colunas=colunas)

    monkeypatch.setattr(graficos, "ler_sem_spark", espiar)
    dashboard_dados.carregar_tabelas_dashboard(CONFIG)

    assert chamadas
    assert all(camada == "ouro" for camada, _ in chamadas)
    assert "base_analitica" not in {t for _, t in chamadas}


def test_app_inicia_sem_erro_e_exibe_avisos_metodologicos():
    _exigir_ouro()
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()

    assert not at.exception
    infos = " ".join(m.value for m in at.info)
    assert "associação" in infos.lower()
    assert "não informa a religião" in infos.lower()
    assert "2013 e 2019" in infos
    assert len(at.dataframe) >= 2


def test_app_filtro_grupo_especifico_exibe_kpis_com_ic_e_n_arredondado():
    _exigir_ouro()
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()

    at.sidebar.selectbox(key="filtro_variavel").select("faixa_etaria").run()
    at.sidebar.selectbox(key="filtro_grupo").select("60 anos ou mais").run()

    assert not at.exception
    metricas = [m.value for m in at.metric]
    assert len(metricas) == 4
    assert any("0,72 (0,63 a 0,83)" in m for m in metricas)
    assert any("0,78 (0,64 a 0,95)" in m for m in metricas)


def test_app_sinaliza_estimativas_imprecisas_e_sem_ic():
    _exigir_ouro()
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()

    at.sidebar.radio(key="filtro_ano").set_value("2013").run()
    at.sidebar.selectbox(key="filtro_variavel").select("cor_raca").run()
    at.sidebar.selectbox(key="filtro_grupo").select("Indígena").run()
    at.sidebar.selectbox(key="filtro_agrupamento").select("seis_categorias").run()

    assert not at.exception
    erros = " ".join(m.value for m in at.error).lower()
    avisos = " ".join(m.value for m in at.warning).lower()
    assert "sem intervalo de confiança" in erros
    assert "imprecisas" in avisos


def test_app_trata_variavel_suprimida_por_sigilo_sem_quebrar():
    _exigir_ouro()
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()

    at.sidebar.radio(key="filtro_ano").set_value("2013").run()
    at.sidebar.selectbox(key="filtro_variavel").select("faixa_etaria").run()
    at.sidebar.selectbox(key="filtro_amostra").select("so_proprio").run()

    assert not at.exception
    avisos = " ".join(m.value for m in at.warning).lower()
    assert "suprimidas pela regra de sigilo" in avisos


def test_app_trata_combinacoes_fora_do_plano_e_desfecho_phq9():
    _exigir_ouro()
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()

    # Ajuste fino não repete prevalência/medidas brutas
    at.sidebar.selectbox(key="filtro_amostra").select("ajuste_fino").run()
    assert not at.exception
    assert "ajuste fino" in " ".join(m.value for m in at.info).lower()

    # Sensibilidade com agrupamento diferente de principal
    at.sidebar.selectbox(key="filtro_agrupamento").select("alternativo").run()
    assert not at.exception
    assert "agrupamento principal" in " ".join(m.value for m in at.info).lower()

    # Volta para principal e muda desfecho para PHQ-9 contínuo
    at.sidebar.selectbox(key="filtro_amostra").select("principal").run()
    at.sidebar.selectbox(key="filtro_desfecho").select("phq9").run()
    assert not at.exception
    assert len(at.dataframe) >= 2

    # Seis respostas + região: associação fora do plano, prevalência disponível
    at.sidebar.selectbox(key="filtro_variavel").select("regiao").run()
    at.sidebar.selectbox(key="filtro_agrupamento").select("seis_categorias").run()
    assert not at.exception
    assert "apenas para total e idade" in " ".join(m.value for m in at.info).lower()


def test_app_trata_cor_raca_suprimida_em_so_proprio_2019():
    _exigir_ouro()
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()

    at.sidebar.radio(key="filtro_ano").set_value("2019").run()
    at.sidebar.selectbox(key="filtro_variavel").select("cor_raca").run()
    at.sidebar.selectbox(key="filtro_amostra").select("so_proprio").run()

    assert not at.exception
    avisos = " ".join(m.value for m in at.warning).lower()
    assert "suprimidas pela regra de sigilo" in avisos


def test_dashboard_e_graficos_nao_importam_spark_nem_usam_base_analitica():
    for arquivo in (RAIZ / "app.py", RAIZ / "src" / "dashboard_dados.py", RAIZ / "src" / "graficos.py"):
        arvore = ast.parse(arquivo.read_text(encoding="utf-8"))
        # Remove docstring do módulo antes de inspecionar constantes de código
        if (
            arvore.body
            and isinstance(arvore.body[0], ast.Expr)
            and isinstance(arvore.body[0].value, ast.Constant)
        ):
            arvore.body = arvore.body[1:]
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                for alias in no.names:
                    assert not alias.name.startswith("pyspark")
                    assert "sessao_spark" not in alias.name
            elif isinstance(no, ast.ImportFrom) and no.module:
                assert not no.module.startswith("pyspark")
                assert "sessao_spark" not in no.module
            elif isinstance(no, ast.Constant) and isinstance(no.value, str):
                assert no.value != "base_analitica", arquivo.name
                assert no.value not in ("bronze", "prata"), arquivo.name


# Funções da camada de dados ---------------------------------------------------------------


@pytest.fixture(scope="module")
def dados():
    _exigir_ouro()
    return dashboard_dados.carregar_tabelas_dashboard(CONFIG)


def test_alerta_de_precisao_segue_o_desfecho():
    """Regressão: a média do PHQ-9 recebia o aviso da prevalência."""
    prev = pd.DataFrame({
        "ano": [2019, 2019], "grupo": ["A", "B"], "participacao": ["frequente"] * 2,
        "motivo_sem_ic": [None, None],
        "precisao": ["imprecisa", "boa"], "phq9_precisao": ["boa", "cautela"]})
    vazia = pd.DataFrame()
    assert dashboard_dados.alertas_precisao(prev, vazia, "sintomas") == {
        "sem_ic": [], "imprecisa": ["2019 — A"], "cautela": []}
    assert dashboard_dados.alertas_precisao(prev, vazia, "phq9") == {
        "sem_ic": [], "imprecisa": [], "cautela": ["2019 — B"]}


def test_app_usa_a_precisao_do_phq9(dados):
    prev = dados["analise_prevalencia"]
    prev = prev[(prev["amostra"] == "principal") & (prev["agrupamento"] == "principal")
                & (prev["variavel"] == "cor_raca")]
    so_da_prevalencia = prev[(prev["precisao"] == "imprecisa")
                             & ~prev["phq9_precisao"].isin(["imprecisa"])]
    assert len(so_da_prevalencia)  # senão, o teste não testa nada

    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    at.sidebar.selectbox(key="filtro_variavel").select("cor_raca").run()
    assert "< 30 casos" in " ".join(m.value for m in at.warning)
    at.sidebar.selectbox(key="filtro_desfecho").select("phq9").run()
    assert not at.exception
    assert "< 30 casos" not in " ".join(m.value for m in at.warning)


def test_eixo_da_rp_nao_corta_nenhum_intervalo(dados, monkeypatch):
    """Regressão: com limites fixos, três intervalos saíam do gráfico."""
    desenhados = []
    monkeypatch.setattr(dashboard_dados, "_desenhar_ponto_ic",
                        lambda ax, x, inf, sup, *a, **k: desenhados.append((ax, inf, sup)))
    assoc = dados["analise_associacao"]
    assoc = assoc[assoc["medida"] != "diferenca_pp"]
    recortes = assoc[["amostra", "agrupamento", "variavel", "desfecho"]].drop_duplicates()
    extremos = []
    for recorte in recortes.itertuples(index=False):
        desenhados.clear()
        df = dashboard_dados.filtrar_associacao(dados, [2013, 2019], *recorte)
        fig = dashboard_dados.grafico_interativo_associacao(
            df, [2013, 2019], recorte.desfecho, recorte.variavel)
        assert desenhados, recorte
        for ax, inf, sup in desenhados:
            if pd.notna(inf) and pd.notna(sup):
                assert ax.get_xlim()[0] <= inf and sup <= ax.get_xlim()[1], recorte
                if recorte.desfecho == "sintomas":
                    extremos.append((inf, sup))
        plt.close(fig)
    assert min(inf for inf, _ in extremos) < 0.15 and max(sup for _, sup in extremos) > 4.5


def test_limites_da_rp_tem_marcas_dentro_do_eixo():
    minimo, maximo, marcas = dashboard_dados.limites_rp(
        pd.DataFrame({"ic_inf": [0.13, 0.9], "ic_sup": [1.1, 4.55]}))
    assert minimo < 0.13 and maximo > 4.55
    assert 1.0 in marcas and len(marcas) >= 5


def test_amostra_sem_testes_nao_mostra_os_da_principal(dados):
    """Regressão: com o ajuste fino, a aba mostrava os testes do resultado principal."""
    testes = dashboard_dados.filtrar_testes(dados, [2013, 2019], "ajuste_fino", "sintomas")
    assert testes.empty
    assert "Não há testes" in dashboard_dados.aviso_testes(dados["analise_testes"], "ajuste_fino")
    proprio = dashboard_dados.filtrar_testes(dados, [2019], "so_proprio", "sintomas")
    assert set(proprio["amostra"]) == {"so_proprio"} and set(proprio["ano"]) == {2019}
    assert dashboard_dados.aviso_testes(dados["analise_testes"], "principal") is None

    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()

    def tabelas_de_testes():
        return [t.value for t in at.dataframe if "Escala" in t.value]

    assert len(tabelas_de_testes()) == 1
    at.sidebar.selectbox(key="filtro_amostra").select("ajuste_fino").run()
    assert not at.exception
    assert tabelas_de_testes() == []
    assert "não há testes conjuntos" in " ".join(m.value for m in at.info).lower()


def test_texto_das_comparacoes_vem_da_familia_exibida(dados):
    principal = dashboard_dados.filtrar_comparacoes(dados, "principal", "sintomas")
    texto = dashboard_dados.texto_comparacoes(principal)
    for testes, esperados in {(int(t), e) for t, e in zip(
            principal["testes"], principal["esperados_ao_acaso"])}:
        assert f"em {testes} testes" in texto
        assert f"cerca de {dashboard_dados.numero(esperados, 1)}" in texto
    assert "em 54 testes" in texto and "cerca de 2,7" in texto
    assert "em 40 testes" in texto and "cerca de 2,0" in texto


def test_p_pequeno_nao_vira_igual_e_menor():
    """Regressão: aparecia "p = < 0,001"."""
    linha = {"n_modelo": 22720, "p_valor": 0.000002, "q_valor": 0.000129}
    assert dashboard_dados.ajuda_rp_ajustada(linha).endswith("p < 0,001 | q < 0,001")
    linha |= {"p_valor": 0.0116, "q_valor": np.nan}
    assert dashboard_dados.ajuda_rp_ajustada(linha).endswith("p = 0,012")


def test_app_diz_onde_cada_filtro_vale_e_que_o_corte_foi_inferido():
    _exigir_ouro()
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    textos = " ".join(c.value for c in at.caption)
    assert "Onde cada filtro vale" in textos
    assert "Os filtros da barra lateral não mudam esta aba" in textos
    assert "inferido pelo projeto" in textos and "= <" not in textos
    assert "24 são iguais" in textos and "em 5 o IC" in textos
    literatura = next(t.value for t in at.dataframe if "Estudo" in t.value)
    assert "n do grupo (antes do ajuste)" in literatura and "n projeto" not in literatura
