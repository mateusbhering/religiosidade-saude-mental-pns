"""Testes do dashboard Streamlit com AppTest (headless, sem navegador, sem Spark)."""

import ast

import numpy as np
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

