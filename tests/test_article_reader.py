import httpx
import pytest

from app.knowledge import article_reader
from app.knowledge.article_reader import ErroLeituraWeb, _ip_e_interno, ler_artigo

PARAGRAFOS = "".join(
    f"<p>Parágrafo {i}: uma rede de computadores conecta dispositivos para compartilhar dados entre si.</p>"
    for i in range(20)
)
HTML = (
    "<html><head><title>Redes de computadores</title></head><body>"
    f"<article><h1>Redes de computadores</h1>{PARAGRAFOS}</article>"
    "</body></html>"
)
CABECALHO_HTML = {"content-type": "text/html; charset=utf-8"}


@pytest.fixture
def dns_falso(monkeypatch):
    """Todo nome vira um IP público, exceto 127.0.0.1, que continua sendo interno."""

    def resolver(hostname: str) -> list[str]:
        return ["127.0.0.1"] if hostname == "127.0.0.1" else ["93.184.216.34"]

    monkeypatch.setattr(article_reader, "_resolver_ips", resolver)


def _cliente(handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler), follow_redirects=False)


@pytest.mark.parametrize(
    "ip",
    ["127.0.0.1", "10.0.0.5", "192.168.0.10", "172.16.5.4", "169.254.1.1",
     "::1", "fe80::1", "0.0.0.0", "::ffff:127.0.0.1"],
)
def test_ips_internos_sao_bloqueados(ip):
    assert _ip_e_interno(ip) is True


def test_ip_publico_e_permitido():
    assert _ip_e_interno("8.8.8.8") is False


def test_localhost_e_recusado_sem_acessar_a_rede():
    with pytest.raises(ErroLeituraWeb, match="internos"):
        ler_artigo("http://127.0.0.1:11434/api/tags")


@pytest.mark.parametrize("url", ["file:///etc/hosts", "ftp://exemplo.com/arquivo"])
def test_esquemas_invalidos_sao_recusados(url):
    with pytest.raises(ErroLeituraWeb, match="http"):
        ler_artigo(url)


def test_extrai_texto_e_metadados(dns_falso):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, headers=CABECALHO_HTML, content=HTML.encode("utf-8"))

    artigo = ler_artigo("https://exemplo.com/redes", cliente=_cliente(handler))

    assert artigo.dominio == "exemplo.com"
    assert "Parágrafo 3" in artigo.texto
    assert artigo.url == "https://exemplo.com/redes"
    assert len(artigo.hash_texto) == 64


def test_segue_redirecionamento_seguro(dns_falso):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/antigo":
            return httpx.Response(301, headers={"location": "/novo"})
        return httpx.Response(200, headers=CABECALHO_HTML, content=HTML.encode("utf-8"))

    artigo = ler_artigo("https://exemplo.com/antigo", cliente=_cliente(handler))

    assert artigo.url == "https://exemplo.com/novo"
    assert artigo.url_solicitada == "https://exemplo.com/antigo"


def test_redirecionamento_para_endereco_interno_e_bloqueado(dns_falso):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(302, headers={"location": "http://127.0.0.1:11434/api/tags"})

    with pytest.raises(ErroLeituraWeb, match="internos"):
        ler_artigo("https://exemplo.com/armadilha", cliente=_cliente(handler))


def test_tipo_de_conteudo_nao_suportado(dns_falso):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, headers={"content-type": "application/pdf"}, content=b"%PDF-1.7")

    with pytest.raises(ErroLeituraWeb, match="Tipo de conteúdo"):
        ler_artigo("https://exemplo.com/arquivo.pdf", cliente=_cliente(handler))


def test_pagina_grande_demais(dns_falso, monkeypatch):
    monkeypatch.setattr(article_reader, "TAMANHO_MAXIMO_BYTES", 100)

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, headers=CABECALHO_HTML, content=b"x" * 1000)

    with pytest.raises(ErroLeituraWeb, match="grande demais"):
        ler_artigo("https://exemplo.com/enorme", cliente=_cliente(handler))


def test_erro_http_vira_erro_amigavel(dns_falso):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404)

    with pytest.raises(ErroLeituraWeb, match="404"):
        ler_artigo("https://exemplo.com/nao-existe", cliente=_cliente(handler))