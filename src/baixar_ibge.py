"""Download dos arquivos oficiais da PNS no site do IBGE.

Uso: python -m src.baixar_ibge

Pode ser executado de novo sem baixar tudo outra vez: o que já está no
manifesto só tem o hash conferido. No primeiro erro o programa para, explica o
motivo e termina com código 1. Nenhum arquivo é trocado por outra fonte.
"""

import hashlib
import json
import re
import shutil
import stat
import sys
import tempfile
import zipfile
import zlib
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit

import requests
import yaml

from src.config import carregar_config

SERVIDORES_OFICIAIS = {"ftp.ibge.gov.br", "www.ibge.gov.br", "biblioteca.ibge.gov.br"}
ESPERA_SEGUNDOS = (30, 120)  # conexão, intervalo sem receber dados
BLOCO = 1024 * 1024
# Limite de segurança contra zip malicioso; o maior da PNS tem 455 MB extraídos.
MAXIMO_EXTRAIDO = 2 * 1024**3


class ErroDownload(Exception):
    """Falha que interrompe o download. A mensagem explica o motivo."""


# Fontes e manifesto


def carregar_fontes(arquivo):
    """Lê a lista de arquivos e recusa endereços fora dos sites do IBGE."""
    fontes = yaml.safe_load(Path(arquivo).read_text(encoding="utf-8"))["arquivos"]
    destinos = set()
    for fonte in fontes:
        partes = urlsplit(fonte["url"])
        if partes.scheme != "https" or partes.netloc not in SERVIDORES_OFICIAIS:
            raise ErroDownload(f"Endereço fora dos sites do IBGE: {fonte['url']}")
        nome = partes.path.rsplit("/", 1)[-1]
        if not re.fullmatch(r"\w[\w.-]*", nome, re.ASCII):
            raise ErroDownload(f"Nome de arquivo inválido em {fonte['url']}")
        # Relativo à pasta de brutos: é o que vai para o manifesto.
        fonte["arquivo"] = f"{int(fonte['ano'])}/{nome}"
        if fonte["arquivo"] in destinos:
            raise ErroDownload(f"Arquivo repetido na lista: {fonte['arquivo']}")
        destinos.add(fonte["arquivo"])
    return fontes


def ler_manifesto(arquivo):
    """Devolve os registros do manifesto, indexados pelo caminho do arquivo."""
    if not arquivo.exists():
        return {}
    registros = json.loads(arquivo.read_text(encoding="utf-8"))["arquivos"]
    return {registro["arquivo"]: registro for registro in registros}


def gravar_manifesto(arquivo, registros):
    """Grava o manifesto em ordem fixa, para o diff do Git ficar legível."""
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    conteudo = {"arquivos": [registros[chave] for chave in sorted(registros)]}
    temporario = arquivo.with_name(arquivo.name + ".parcial")
    temporario.write_text(
        json.dumps(conteudo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    temporario.replace(arquivo)


# Conferências


def calcular_sha256(arquivo):
    with open(arquivo, "rb") as conteudo:
        return hashlib.file_digest(conteudo, "sha256").hexdigest()


def conferir_formato(arquivo, nome):
    """Confere se o conteúdo corresponde à extensão e não está truncado."""
    extensao = Path(nome).suffix.lower()
    if extensao == ".zip":
        try:
            with zipfile.ZipFile(arquivo) as pacote:
                validar_membros(pacote)
                corrompido = pacote.testzip()
        except (zipfile.BadZipFile, zlib.error, EOFError) as erro:
            raise ErroDownload(f"{nome}: zip inválido ({erro})") from erro
        if corrompido:
            raise ErroDownload(f"{nome}: conteúdo corrompido em {corrompido!r}")
    elif extensao == ".pdf":
        dados = arquivo.read_bytes()
        if not dados.startswith(b"%PDF-") or b"%%EOF" not in dados[-1024:]:
            raise ErroDownload(f"{nome}: não é um PDF completo")
    elif arquivo.stat().st_size == 0:
        raise ErroDownload(f"{nome}: arquivo vazio")


def validar_membros(pacote):
    """Recusa o zip se algum item puder ser gravado fora da pasta de extração."""
    vistos = set()
    for item in pacote.infolist():
        # orig_filename: o zipfile corta o nome no primeiro byte nulo.
        nome = item.orig_filename
        partes = nome.removesuffix("/").split("/")
        if (
            any(parte in ("", ".", "..") for parte in partes)
            or any(c in '\\:' or not c.isprintable() for c in nome)
        ):
            raise ErroDownload(f"Nome inseguro dentro do zip: {nome!r}")
        tipo = stat.S_IFMT(item.external_attr >> 16)
        if tipo not in (0, stat.S_IFREG, stat.S_IFDIR):
            raise ErroDownload(f"Atalho ou item especial dentro do zip: {nome!r}")
        if item.flag_bits & 0x1:
            raise ErroDownload(f"Item com senha dentro do zip: {nome!r}")
        # O disco do macOS não diferencia maiúsculas de minúsculas.
        chave = "/".join(partes).casefold()
        if chave in vistos:
            raise ErroDownload(f"Nome repetido dentro do zip: {nome!r}")
        vistos.add(chave)
    if sum(item.file_size for item in pacote.infolist()) > MAXIMO_EXTRAIDO:
        raise ErroDownload("O conteúdo do zip passa do limite de segurança")


# Extração


def extrair(arquivo_zip):
    """Extrai em <pasta do ano>/extraidos/<nome do zip>/ e devolve a pasta.

    Se a pasta já existe, só confere o conteúdo. A extração acontece em uma
    pasta temporária, renomeada no fim: nunca sobra uma extração pela metade.
    """
    pasta = arquivo_zip.parent / "extraidos" / arquivo_zip.stem
    with zipfile.ZipFile(arquivo_zip) as pacote:
        validar_membros(pacote)
        if pasta.exists():
            _conferir_extraidos(pacote, pasta)
            return pasta
        pasta.parent.mkdir(parents=True, exist_ok=True)
        temporaria = Path(tempfile.mkdtemp(prefix=".parcial-", dir=pasta.parent))
        try:
            pacote.extractall(temporaria)
            temporaria.rename(pasta)
        finally:
            shutil.rmtree(temporaria, ignore_errors=True)
    return pasta


def _conferir_extraidos(pacote, pasta):
    for item in pacote.infolist():
        if item.is_dir():
            continue
        extraido = pasta / item.filename
        if (
            not extraido.is_file()
            or extraido.stat().st_size != item.file_size
            or _calcular_crc(extraido) != item.CRC
        ):
            raise ErroDownload(
                f"O arquivo extraído {item.filename} falta ou difere do zip. "
                f"Apague a pasta extraidos/{pasta.name} e execute de novo."
            )


def _calcular_crc(arquivo):
    crc = 0
    with open(arquivo, "rb") as conteudo:
        while bloco := conteudo.read(BLOCO):
            crc = zlib.crc32(bloco, crc)
    return crc


# Download


def baixar(fonte, brutos, registro_anterior=None):
    """Baixa um arquivo, confere e só então o coloca no destino.

    Devolve o registro para o manifesto. Se já havia registro, o hash precisa
    ser o mesmo; assim, outra máquina obtém exatamente os mesmos arquivos.
    """
    url, nome = fonte["url"], fonte["arquivo"]
    destino = brutos / nome
    destino.parent.mkdir(parents=True, exist_ok=True)
    parcial = destino.with_name(destino.name + ".parcial")
    try:
        cabecalhos = _transferir(url, parcial)
        tamanho = parcial.stat().st_size
        informado = cabecalhos.get("Content-Length")
        if informado is not None and int(informado) != tamanho:
            raise ErroDownload(
                f"{nome}: o servidor informou {informado} bytes e chegaram {tamanho}"
            )
        conferir_formato(parcial, nome)
        sha256 = calcular_sha256(parcial)
        if registro_anterior and registro_anterior["sha256"] != sha256:
            raise ErroDownload(
                f"{nome}: o arquivo do servidor mudou em relação ao manifesto.\n"
                f"  esperado: {registro_anterior['sha256']}\n"
                f"  recebido: {sha256}\n"
                "Veja o histórico de atualizações do IBGE. Para aceitar a versão "
                "nova, apague o registro dela no manifesto e execute de novo."
            )
        if destino.exists() and calcular_sha256(destino) != sha256:
            raise ErroDownload(
                f"{nome}: já existe um arquivo diferente, sem registro no "
                "manifesto. Mova ou apague esse arquivo e execute de novo."
            )
        parcial.replace(destino)
    finally:
        parcial.unlink(missing_ok=True)

    if registro_anterior:
        return registro_anterior
    return {
        "arquivo": nome,
        "ano": fonte["ano"],
        "tipo": fonte["tipo"],
        "url": url,
        "baixado_em": _formatar_data(datetime.now(timezone.utc)),
        "modificado_no_servidor": _ler_data(cabecalhos.get("Last-Modified")),
        "tamanho_bytes": tamanho,
        # Falso quando o servidor não informa o tamanho.
        "tamanho_conferido_com_servidor": informado is not None,
        "sha256": sha256,
    }


def _transferir(url, parcial):
    """Grava a resposta em `parcial` e devolve os cabeçalhos."""
    try:
        with requests.get(
            url,
            stream=True,
            timeout=ESPERA_SEGUNDOS,
            # Um redirecionamento poderia levar para fora dos sites do IBGE.
            allow_redirects=False,
            # Sem compressão, o tamanho informado é o do próprio arquivo.
            headers={"Accept-Encoding": "identity"},
        ) as resposta:
            if resposta.status_code != 200:
                raise ErroDownload(
                    f"{url}: o servidor respondeu {resposta.status_code} "
                    f"{resposta.reason or ''}".rstrip()
                )
            if "text/html" in resposta.headers.get("Content-Type", ""):
                raise ErroDownload(f"{url}: veio uma página web, não o arquivo")
            with open(parcial, "wb") as saida:
                for bloco in resposta.iter_content(BLOCO):
                    saida.write(bloco)
            return resposta.headers
    except requests.RequestException as erro:
        raise ErroDownload(f"{url}: {type(erro).__name__}: {erro}") from erro


def _ler_data(cabecalho):
    return _formatar_data(parsedate_to_datetime(cabecalho)) if cabecalho else None


def _formatar_data(data):
    return data.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# Execução


def executar(config):
    """Baixa ou confere todos os arquivos da lista e extrai os zips."""
    caminhos = config["caminhos"]
    brutos, manifesto = caminhos["brutos"], caminhos["manifesto"]
    fontes = carregar_fontes(caminhos["fontes"])
    registros = ler_manifesto(manifesto)

    for fonte in fontes:
        nome = fonte["arquivo"]
        destino = brutos / nome
        registro = registros.get(nome)
        if registro and registro["url"] != fonte["url"]:
            raise ErroDownload(f"{nome}: o endereço difere do que está no manifesto")

        if registro and destino.exists():
            encontrado = calcular_sha256(destino)
            if encontrado != registro["sha256"]:
                raise ErroDownload(
                    f"{nome}: o arquivo local difere do manifesto.\n"
                    f"  esperado:   {registro['sha256']}\n"
                    f"  encontrado: {encontrado}\n"
                    "Apague o arquivo e execute de novo para baixar outra vez."
                )
            print(f"[íntegro]  {nome}")
        else:
            registros[nome] = baixar(fonte, brutos, registro)
            gravar_manifesto(manifesto, registros)
            print(f"[baixado]  {nome} ({registros[nome]['tamanho_bytes']} bytes)")

        if destino.suffix == ".zip":
            pasta = extrair(destino)
            print(f"[extraído] {pasta.relative_to(brutos)}")


def main():
    try:
        executar(carregar_config())
    except ErroDownload as erro:
        print(f"ERRO: {erro}", file=sys.stderr)
        return 1
    print("Todos os arquivos estão íntegros.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
