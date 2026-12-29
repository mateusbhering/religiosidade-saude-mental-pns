"""Testes da geração de gráficos da etapa 6 (somente camada ouro, sem Spark)."""

import os
from pathlib import Path

import matplotlib
import pytest

from src import graficos
from src.config import RAIZ, carregar_config
from src.tabelas import pasta_local

CONFIG = carregar_config()
ASSINATURA_PNG = b"\x89PNG\r\n\x1a\n"


def _tem_ouro_analise():
    return pasta_local(CONFIG, "ouro", "analise_associacao").exists()


def test_matplotlib_usa_agg_e_cache_no_projeto():
    assert matplotlib.get_backend().lower() == "agg"
    mpl_dir = Path(os.environ["MPLCONFIGDIR"]).resolve()
    assert mpl_dir.is_relative_to(RAIZ.resolve())


def test_graficos_leem_apenas_tabelas_publicadas_da_ouro(monkeypatch):
    chamadas = []
    if not _tem_ouro_analise():
        pytest.skip("falta a camada ouro.analise_*: rode python -m src.pipeline")

    original = graficos.ler_sem_spark

    def espiar(config, camada, tabela, colunas=None):
        chamadas.append((camada, tabela))
        return original(config, camada, tabela, colunas=colunas)

    monkeypatch.setattr(graficos, "ler_sem_spark", espiar)
    graficos.carregar_dados_ouro(CONFIG)

    assert chamadas
    assert all(camada == "ouro" for camada, _ in chamadas)
    tabelas = {tabela for _, tabela in chamadas}
    assert "base_analitica" not in tabelas
    assert "analise_prevalencia" in tabelas
    assert "analise_associacao" in tabelas
    assert "analise_literatura" in tabelas


def test_nenhum_intervalo_fica_cortado_nos_graficos(monkeypatch, tmp_path):
    if not _tem_ouro_analise():
        pytest.skip("falta a camada ouro.analise_*: rode python -m src.pipeline")
    desenhados = []
    original = graficos._desenhar_ponto_ic

    def espiar(ax, x, ic_inf, ic_sup, *resto, **opcoes):
        if x == x and ic_inf == ic_inf and ic_sup == ic_sup:  # sem os ausentes
            desenhados.append((ax, ic_inf, ic_sup))
        return original(ax, x, ic_inf, ic_sup, *resto, **opcoes)

    monkeypatch.setattr(graficos, "_desenhar_ponto_ic", espiar)
    cfg = carregar_config()
    cfg["caminhos"]["resultados"] = tmp_path
    graficos.executar(cfg)

    assert len(desenhados) > 100
    fora = [(ax.get_title(), inf, sup) for ax, inf, sup in desenhados
            if inf < ax.get_xlim()[0] or sup > ax.get_xlim()[1]]
    assert fora == []


def test_p_do_titulo_e_da_medida_que_o_grafico_mostra(monkeypatch, tmp_path):
    """O gráfico 01 mostra a RP ajustada; o 02, prevalências brutas."""
    if not _tem_ouro_analise():
        pytest.skip("falta a camada ouro.analise_*: rode python -m src.pipeline")
    dados = graficos.carregar_dados_ouro(CONFIG)
    titulos = []
    original = graficos.plt.close

    def guardar(fig=None):
        if hasattr(fig, "axes"):
            titulos.append(" | ".join(ax.get_title() for ax in fig.axes))
        original(fig)

    monkeypatch.setattr(graficos.plt, "close", guardar)
    graficos.grafico_01_panorama_principal(dados, tmp_path / "1.png")
    graficos.grafico_02_prevalencia_por_idade(dados, tmp_path / "2.png")
    um, dois = titulos
    assert "RP ajustada × idade: p = 0,008" in um and "RP ajustada × idade: p = 0,001" in um
    assert "diferença bruta × idade: p = 0,027" in dois
    assert "diferença bruta × idade: p = 0,005" in dois


def test_executar_gera_todos_os_pngs_validos(tmp_path):
    if not _tem_ouro_analise():
        pytest.skip("falta a camada ouro.analise_*: rode python -m src.pipeline")

    cfg = carregar_config()
    cfg["caminhos"]["resultados"] = tmp_path

    gerados = graficos.executar(cfg)

    assert len(gerados) == len(graficos.ARQUIVOS_GRAFICOS)
    assert [p.name for p in gerados] == list(graficos.ARQUIVOS_GRAFICOS)
    for caminho in gerados:
        conteudo = caminho.read_bytes()
        assert conteudo.startswith(ASSINATURA_PNG), caminho.name
        assert len(conteudo) > 20_000, f"{caminho.name} pequeno demais"


def test_graficos_versionados_existem_e_sao_pngs_validos():
    pasta = graficos.pasta_graficos(CONFIG)
    for nome in graficos.ARQUIVOS_GRAFICOS:
        caminho = pasta / nome
        assert caminho.is_file(), f"faltando {caminho}"
        conteudo = caminho.read_bytes()
        assert conteudo.startswith(ASSINATURA_PNG), nome
        assert len(conteudo) > 20_000, nome
