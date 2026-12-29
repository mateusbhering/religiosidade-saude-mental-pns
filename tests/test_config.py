"""Testes da leitura da configuração."""

from pathlib import Path

from src.config import RAIZ, carregar_config


def test_caminhos_padrao_ficam_dentro_do_projeto(monkeypatch):
    monkeypatch.delenv("PNS_CONFIG", raising=False)

    caminhos = carregar_config()["caminhos"]

    assert all(caminho.is_relative_to(RAIZ) for caminho in caminhos.values())


def test_pns_config_troca_o_arquivo_e_preserva_caminho_absoluto(monkeypatch, tmp_path):
    arquivo = tmp_path / "outro.yaml"
    arquivo.write_text("caminhos:\n  brutos: /Volumes/catalogo/esquema/brutos\n")
    monkeypatch.setenv("PNS_CONFIG", str(arquivo))

    caminhos = carregar_config()["caminhos"]

    assert caminhos == {"brutos": Path("/Volumes/catalogo/esquema/brutos")}
