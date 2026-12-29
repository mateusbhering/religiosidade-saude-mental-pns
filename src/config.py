"""Leitura da configuração do projeto (config/config.yaml)."""

import os
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
CONFIG_PADRAO = RAIZ / "config" / "config.yaml"


def carregar_config(arquivo=None):
    """Lê a configuração e devolve um dicionário.

    O arquivo é, nesta ordem: o argumento, a variável de ambiente PNS_CONFIG
    ou config/config.yaml. Os itens de `caminhos` viram objetos Path absolutos.
    """
    arquivo = RAIZ / (arquivo or os.environ.get("PNS_CONFIG") or CONFIG_PADRAO)
    config = yaml.safe_load(arquivo.read_text(encoding="utf-8"))
    # RAIZ / caminho mantém o caminho como está quando ele já é absoluto.
    config["caminhos"] = {
        nome: RAIZ / caminho for nome, caminho in config["caminhos"].items()
    }
    return config
