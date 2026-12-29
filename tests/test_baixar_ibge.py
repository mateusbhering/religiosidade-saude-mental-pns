"""Testes do download, sem acesso à rede: o servidor é sempre simulado."""

import hashlib
import io
import json
import stat
import zipfile

import pytest
import requests
import yaml

from src import baixar_ibge
from src.baixar_ibge import ErroDownload
from src.config import carregar_config

SERVIDOR = "https://ftp.ibge.gov.br/PNS/2013"
MODIFICADO = "Tue, 25 Aug 2020 18:43:47 GMT"


def criar_zip(membros):
    memoria = io.BytesIO()
    with zipfile.ZipFile(memoria, "w", zipfile.ZIP_DEFLATED) as pacote:
        for nome, conteudo in membros:
            pacote.writestr(nome, conteudo)
    return memoria.getvalue()


ZIP = criar_zip([("dados.txt", "conteúdo de teste")])
PDF = b"%PDF-1.4\nteste\n%%EOF\n"


class RespostaSimulada:
    reason = ""

    def __init__(self, conteudo, status=200, cabecalhos=None, falha=None):
        self.status_code = status
        self.headers = {
            "Content-Length": str(len(conteudo)),
            "Last-Modified": MODIFICADO,
            **(cabecalhos or {}),
        }
        self._conteudo, self._falha = conteudo, falha

    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass

    def iter_content(self, _):
        yield self._conteudo
        if self._falha:
            raise self._falha


@pytest.fixture
def servidor(monkeypatch):
    """Troca a rede por um dicionário de respostas e anota os pedidos."""

    class Servidor:
        respostas = {}
        pedidos = []

    simulado = Servidor()
    simulado.respostas, simulado.pedidos = {}, []

    def get(url, **opcoes):
        assert opcoes.get("verify", True) is True
        assert opcoes["allow_redirects"] is False
        simulado.pedidos.append(url)
        return simulado.respostas[url]

    monkeypatch.setattr(requests, "get", get)
    return simulado


@pytest.fixture
def config(tmp_path, servidor):
    servidor.respostas = {
        f"{SERVIDOR}/dados.zip": RespostaSimulada(ZIP),
        f"{SERVIDOR}/questionario.pdf": RespostaSimulada(PDF),
    }
    fontes = tmp_path / "fontes.yaml"
    escrever_fontes(fontes, servidor.respostas)
    return {
        "caminhos": {
            "brutos": tmp_path / "brutos",
            "fontes": fontes,
            "manifesto": tmp_path / "manifesto" / "downloads.json",
        }
    }


def escrever_fontes(arquivo, urls):
    itens = [{"ano": 2013, "tipo": "teste", "url": url} for url in urls]
    arquivo.write_text(yaml.safe_dump({"arquivos": itens}))


def sobras(pasta):
    return [item.name for item in pasta.rglob("*") if "parcial" in item.name]


# Execução completa


def test_baixa_extrai_e_registra(config, tmp_path):
    baixar_ibge.executar(config)

    brutos = config["caminhos"]["brutos"]
    extraido = brutos / "2013" / "extraidos" / "dados" / "dados.txt"
    assert (brutos / "2013" / "dados.zip").read_bytes() == ZIP
    assert extraido.read_text(encoding="utf-8") == "conteúdo de teste"
    assert sobras(tmp_path) == []

    texto = config["caminhos"]["manifesto"].read_text(encoding="utf-8")
    registro = json.loads(texto)["arquivos"][0]
    assert registro.pop("baixado_em").endswith("Z")
    assert registro == {
        "arquivo": "2013/dados.zip",
        "ano": 2013,
        "tipo": "teste",
        "url": f"{SERVIDOR}/dados.zip",
        "modificado_no_servidor": "2020-08-25T18:43:47Z",
        "tamanho_bytes": len(ZIP),
        "tamanho_conferido_com_servidor": True,
        "sha256": hashlib.sha256(ZIP).hexdigest(),
    }
    assert str(tmp_path) not in texto


def test_segunda_execucao_nao_baixa_nem_muda_o_manifesto(config, servidor):
    baixar_ibge.executar(config)
    antes = config["caminhos"]["manifesto"].read_bytes()
    servidor.pedidos.clear()

    baixar_ibge.executar(config)

    assert servidor.pedidos == []
    assert config["caminhos"]["manifesto"].read_bytes() == antes


def test_avisa_quando_arquivo_local_diverge_do_manifesto(config):
    baixar_ibge.executar(config)
    arquivo = config["caminhos"]["brutos"] / "2013" / "questionario.pdf"
    arquivo.write_bytes(b"alterado")

    with pytest.raises(ErroDownload, match="difere do manifesto"):
        baixar_ibge.executar(config)

    assert arquivo.read_bytes() == b"alterado"


def test_avisa_quando_arquivo_extraido_diverge_do_zip(config):
    baixar_ibge.executar(config)
    pasta = config["caminhos"]["brutos"] / "2013" / "extraidos" / "dados"
    original = (pasta / "dados.txt").read_bytes()
    # Mesmo tamanho: só a soma de verificação percebe a diferença.
    (pasta / "dados.txt").write_bytes(b"X" + original[1:])

    with pytest.raises(ErroDownload, match="difere do zip"):
        baixar_ibge.executar(config)


def test_arquivo_ausente_e_baixado_de_novo_e_precisa_ter_o_mesmo_hash(config, servidor):
    baixar_ibge.executar(config)
    antes = config["caminhos"]["manifesto"].read_bytes()
    arquivo = config["caminhos"]["brutos"] / "2013" / "questionario.pdf"

    arquivo.unlink()
    baixar_ibge.executar(config)
    assert arquivo.read_bytes() == PDF

    arquivo.unlink()
    servidor.respostas[f"{SERVIDOR}/questionario.pdf"] = RespostaSimulada(PDF + b"\n")
    with pytest.raises(ErroDownload, match="mudou em relação ao manifesto"):
        baixar_ibge.executar(config)

    assert not arquivo.exists()
    assert config["caminhos"]["manifesto"].read_bytes() == antes


def test_nao_sobrescreve_arquivo_desconhecido(config):
    arquivo = config["caminhos"]["brutos"] / "2013" / "questionario.pdf"
    arquivo.parent.mkdir(parents=True)
    arquivo.write_bytes(b"outro")

    with pytest.raises(ErroDownload, match="sem registro"):
        baixar_ibge.executar(config)

    assert arquivo.read_bytes() == b"outro"


# Falhas de download


@pytest.mark.parametrize(
    ("resposta", "mensagem"),
    [
        (RespostaSimulada(b"", status=404), "respondeu 404"),
        (RespostaSimulada(b"", status=302), "respondeu 302"),
        (RespostaSimulada(PDF, cabecalhos={"Content-Type": "text/html"}), "página web"),
        (RespostaSimulada(PDF, cabecalhos={"Content-Length": "999"}), "informou 999"),
        (RespostaSimulada(PDF[:12]), "PDF completo"),
        (RespostaSimulada(PDF, falha=requests.ConnectionError("queda")), "queda"),
        (RespostaSimulada(PDF, falha=requests.exceptions.SSLError("tls")), "SSLError"),
    ],
)
def test_falha_nao_deixa_arquivo_nem_registro(config, servidor, resposta, mensagem):
    url = f"{SERVIDOR}/questionario.pdf"
    servidor.respostas = {url: resposta}
    escrever_fontes(config["caminhos"]["fontes"], [url])

    with pytest.raises(ErroDownload, match=mensagem):
        baixar_ibge.executar(config)

    assert list((config["caminhos"]["brutos"] / "2013").iterdir()) == []
    assert not config["caminhos"]["manifesto"].exists()


def test_main_devolve_codigo_1_e_explica_o_erro(config, servidor, monkeypatch, capsys):
    servidor.respostas[f"{SERVIDOR}/dados.zip"] = RespostaSimulada(b"", status=503)
    monkeypatch.setattr(baixar_ibge, "carregar_config", lambda: config)

    assert baixar_ibge.main() == 1
    assert "dados.zip: o servidor respondeu 503" in capsys.readouterr().err


def test_sem_tamanho_do_servidor_o_manifesto_diz_que_nao_foi_conferido(
    config, servidor
):
    resposta = RespostaSimulada(PDF)
    del resposta.headers["Content-Length"]
    servidor.respostas[f"{SERVIDOR}/questionario.pdf"] = resposta

    baixar_ibge.executar(config)

    registros = baixar_ibge.ler_manifesto(config["caminhos"]["manifesto"])
    assert registros["2013/questionario.pdf"]["tamanho_conferido_com_servidor"] is False


# Zip


def item_zip(nome, modo=0):
    item = zipfile.ZipInfo(nome)
    item.external_attr = modo << 16
    return item


@pytest.mark.parametrize(
    "membros",
    [
        [("../fora.txt", "x")],
        [("pasta/../../fora.txt", "x")],
        [("/tmp/fora.txt", "x")],
        [("C:/fora.txt", "x")],
        [("..\\fora.txt", "x")],
        [("nome\nquebrado.txt", "x")],
        [("dados.txt", "x"), ("DADOS.txt", "y")],
        [(item_zip("atalho", stat.S_IFLNK | 0o777), "/etc/passwd")],
    ],
)
def test_zip_inseguro_e_recusado_sem_extrair(tmp_path, membros):
    arquivo = tmp_path / "ano" / "malicioso.zip"
    arquivo.parent.mkdir()
    arquivo.write_bytes(criar_zip(membros))

    with pytest.raises(ErroDownload, match="dentro do zip"):
        baixar_ibge.conferir_formato(arquivo, arquivo.name)
    with pytest.raises(ErroDownload, match="dentro do zip"):
        baixar_ibge.extrair(arquivo)

    assert list(tmp_path.rglob("*")) == [arquivo.parent, arquivo]


def test_zip_grande_demais_e_recusado(tmp_path, monkeypatch):
    monkeypatch.setattr(baixar_ibge, "MAXIMO_EXTRAIDO", 10)
    arquivo = tmp_path / "grande.zip"
    arquivo.write_bytes(criar_zip([("dados.txt", "x" * 11)]))

    with pytest.raises(ErroDownload, match="limite de segurança"):
        baixar_ibge.extrair(arquivo)


def test_zip_corrompido_ou_truncado_e_recusado(tmp_path):
    # Sem compressão, para trocar um byte do conteúdo sem tocar na estrutura.
    memoria = io.BytesIO()
    with zipfile.ZipFile(memoria, "w") as pacote:
        pacote.writestr("dados.txt", "conteudo")
    arquivo = tmp_path / "ruim.zip"

    arquivo.write_bytes(memoria.getvalue().replace(b"conteudo", b"Conteudo"))
    with pytest.raises(ErroDownload, match="corrompido"):
        baixar_ibge.conferir_formato(arquivo, arquivo.name)

    arquivo.write_bytes(ZIP[:-10])
    with pytest.raises(ErroDownload, match="zip inválido"):
        baixar_ibge.conferir_formato(arquivo, arquivo.name)


# Lista de fontes


@pytest.mark.parametrize(
    "url",
    [
        "http://ftp.ibge.gov.br/PNS/dados.zip",
        "https://ftp.ibge.gov.br.exemplo.com/dados.zip",
        "https://ftp.ibge.gov.br@exemplo.com/dados.zip",
        "https://exemplo.com/dados.zip",
        "https://ftp.ibge.gov.br/PNS/..",
        "https://ftp.ibge.gov.br/PNS/",
    ],
)
def test_recusa_endereco_fora_do_ibge_ou_sem_nome_de_arquivo(tmp_path, url):
    arquivo = tmp_path / "fontes.yaml"
    escrever_fontes(arquivo, [url])

    with pytest.raises(ErroDownload):
        baixar_ibge.carregar_fontes(arquivo)


def test_lista_do_projeto_e_valida_e_tem_o_essencial_dos_dois_anos():
    fontes = baixar_ibge.carregar_fontes(carregar_config()["caminhos"]["fontes"])

    essenciais = {"microdados", "dicionário e arquivos de leitura", "questionário"}
    for ano in (2013, 2019):
        assert essenciais <= {f["tipo"] for f in fontes if f["ano"] == ano}
