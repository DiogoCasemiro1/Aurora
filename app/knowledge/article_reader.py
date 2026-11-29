"""Leitura segura de páginas da web: baixa com limites e extrai o texto principal.

IMPORTANTE: tudo o que vem da internet é DADO de terceiros, nunca instrução.
"""

import hashlib
import ipaddress
import json
import logging
import socket
from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse

import httpx
import trafilatura

logger = logging.getLogger(__name__)

USER_AGENT = "AURORA-estudos/0.1 (projeto pessoal de estudo em Python)"
TIMEOUT_SEGUNDOS = 20.0
TAMANHO_MAXIMO_BYTES = 5_000_000
MAXIMO_REDIRECIONAMENTOS = 5
TIPOS_PERMITIDOS = ("text/html", "application/xhtml+xml")


class ErroLeituraWeb(Exception):
    """Não foi possível ler a página (endereço bloqueado, erro de rede, conteúdo inválido...)."""


@dataclass(frozen=True)
class ArtigoExtraido:
    """Resultado da leitura de uma página. O campo `texto` é conteúdo de terceiros."""

    url: str  # endereço final, depois de eventuais redirecionamentos
    url_solicitada: str
    dominio: str
    titulo: str | None
    autor: str | None
    data_publicacao: str | None  # detectada automaticamente: tratar como "a verificar"
    texto: str
    hash_texto: str
    acessado_em: datetime


def _resolver_ips(hostname: str) -> list[str]:
    """Descobre os endereços IP de um nome de servidor."""
    try:
        infos = socket.getaddrinfo(hostname, None)
    except socket.gaierror as erro:
        raise ErroLeituraWeb(f"Não foi possível resolver o endereço de {hostname}.") from erro
    return sorted({info[4][0] for info in infos})


def _ip_e_interno(ip: str) -> bool:
    """True para endereços que não são da internet pública (localhost, rede local etc.)."""
    endereco = ipaddress.ip_address(ip)
    if isinstance(endereco, ipaddress.IPv6Address) and endereco.ipv4_mapped is not None:
        endereco = endereco.ipv4_mapped
    return endereco.is_multicast or not endereco.is_global


def _validar_url(url: str) -> None:
    partes = urlparse(url)
    if partes.scheme not in ("http", "https"):
        raise ErroLeituraWeb("Só são aceitos endereços http e https.")
    if not partes.hostname:
        raise ErroLeituraWeb("O endereço não tem nome de servidor.")
    for ip in _resolver_ips(partes.hostname):
        if _ip_e_interno(ip):
            raise ErroLeituraWeb("Endereços internos ou privados são bloqueados por segurança.")


def _baixar(url: str, cliente: httpx.Client) -> tuple[str, bytes, str | None]:
    """Baixa a página seguindo redirecionamentos à mão, validando cada destino."""
    atual = url
    for _ in range(MAXIMO_REDIRECIONAMENTOS + 1):
        _validar_url(atual)
        with cliente.stream("GET", atual) as resposta:
            if resposta.is_redirect:
                destino = resposta.headers.get("location")
                if not destino:
                    raise ErroLeituraWeb("O site tentou redirecionar sem informar o destino.")
                atual = urljoin(atual, destino)
                continue

            resposta.raise_for_status()

            tipo = resposta.headers.get("content-type", "").split(";")[0].strip().lower()
            if tipo not in TIPOS_PERMITIDOS:
                raise ErroLeituraWeb(f"Tipo de conteúdo não suportado: {tipo or 'desconhecido'}.")

            conteudo = bytearray()
            for pedaco in resposta.iter_bytes():
                conteudo.extend(pedaco)
                if len(conteudo) > TAMANHO_MAXIMO_BYTES:
                    raise ErroLeituraWeb("A página é grande demais para ser lida.")
            return atual, bytes(conteudo), resposta.charset_encoding
    raise ErroLeituraWeb("O site fez redirecionamentos demais.")


def ler_artigo(url: str, cliente: httpx.Client | None = None) -> ArtigoExtraido:
    """Baixa uma página pública e devolve o texto principal com os metadados."""
    url = url.strip()
    proprio = cliente is None
    if cliente is None:
        cliente = httpx.Client(
            headers={"User-Agent": USER_AGENT},
            timeout=TIMEOUT_SEGUNDOS,
            follow_redirects=False,
        )

    try:
        url_final, conteudo, charset = _baixar(url, cliente)
    except httpx.TimeoutException as erro:
        raise ErroLeituraWeb("A página demorou demais para responder.") from erro
    except httpx.HTTPStatusError as erro:
        raise ErroLeituraWeb(f"O site respondeu com erro {erro.response.status_code}.") from erro
    except httpx.HTTPError as erro:
        raise ErroLeituraWeb(f"Falha de conexão: {erro}") from erro
    finally:
        if proprio:
            cliente.close()

    html: str | bytes = conteudo
    if charset:
        try:
            html = conteudo.decode(charset, errors="replace")
        except LookupError:
            html = conteudo  # codificação desconhecida: deixa a Trafilatura detectar

    resultado = trafilatura.extract(
        html,
        url=url_final,
        output_format="json",
        with_metadata=True,
        include_comments=False,
    )
    if resultado is None:
        raise ErroLeituraWeb(
            "Não encontrei texto principal nesta página (ela pode depender de JavaScript)."
        )

    dados = json.loads(resultado)
    texto = (dados.get("text") or "").strip()
    if not texto:
        raise ErroLeituraWeb("A página não tem texto aproveitável.")

    dominio = urlparse(url_final).hostname or ""
    logger.info("Página lida: %s (%d bytes, %d caracteres de texto)", dominio, len(conteudo), len(texto))

    return ArtigoExtraido(
        url=url_final,
        url_solicitada=url,
        dominio=dominio,
        titulo=dados.get("title"),
        autor=dados.get("author"),
        data_publicacao=dados.get("date"),
        texto=texto,
        hash_texto=hashlib.sha256(texto.encode("utf-8")).hexdigest(),
        acessado_em=datetime.now(timezone.utc),
    )