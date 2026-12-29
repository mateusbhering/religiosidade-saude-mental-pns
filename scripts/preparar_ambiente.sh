#!/usr/bin/env bash
# Recria o ambiente Python do projeto do zero, sem instalar nada fora da pasta.
#
# Uso: bash scripts/preparar_ambiente.sh
#
# Requisitos na máquina: Java 17 ou 21, acesso à internet e um Python 3
# qualquer (só para baixar o uv; o projeto usa o Python de .python-version).

set -euo pipefail

VERSAO_UV="0.14.0"

cd "$(dirname "${BASH_SOURCE[0]}")/.."
RAIZ="$PWD"

# Tudo o que o pip e o uv gravam fica dentro do projeto.
export PIP_CACHE_DIR="$RAIZ/.cache/pip"
export PIP_DISABLE_PIP_VERSION_CHECK=1
export UV_CACHE_DIR="$RAIZ/.cache/uv"
export UV_PYTHON_INSTALL_DIR="$RAIZ/.python"
export UV_PYTHON_INSTALL_BIN=0            # não cria atalho em ~/.local/bin
export UV_PYTHON_PREFERENCE=only-managed  # ignora os Pythons da máquina
export UV_NO_CONFIG=1                     # ignora configurações pessoais do uv

echo "1/4 Conferindo o Java"
JAVA="${JAVA_HOME:+$JAVA_HOME/bin/}java"
if ! SAIDA_JAVA="$("$JAVA" -version 2>&1)"; then
  echo "ERRO: Java não encontrado. O Spark precisa do Java 17 ou 21." >&2
  exit 1
fi
if ! grep -Eq 'version "(17|21)[."]' <<<"$SAIDA_JAVA"; then
  echo "ERRO: o Spark precisa do Java 17 ou 21. Encontrado:" >&2
  echo "$SAIDA_JAVA" >&2
  exit 1
fi

echo "2/4 Instalando o uv $VERSAO_UV em .tools"
rm -rf .tools .venv
python3 -m venv .tools
.tools/bin/python -m pip install --quiet "uv==$VERSAO_UV"

echo "3/4 Criando .venv com o Python $(cat .python-version)"
.tools/bin/uv python install "$(cat .python-version)"
.tools/bin/uv venv --python "$(cat .python-version)" .venv

echo "4/4 Instalando os pacotes de requirements.txt"
.tools/bin/uv pip sync --python .venv/bin/python requirements.txt

echo
echo "Ambiente pronto. Para conferir: .venv/bin/python -m pytest"
echo "Na primeira execução o Spark baixa os JARs do Delta para .ivy2."
