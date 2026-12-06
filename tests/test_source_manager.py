from datetime import datetime, timezone

import pytest

from app.knowledge import source_manager
from app.knowledge.article_reader import ArtigoExtraido

pytestmark = pytest.mark.usefixtures("banco_temporario")


def _artigo() -> ArtigoExtraido:
    return ArtigoExtraido(
        url="https://exemplo.com/a",
        url_solicitada="https://exemplo.com/a",
        dominio="exemplo.com",
        titulo="Título A",
        autor=None,
        data_publicacao=None,
        texto="Texto da página.",
        hash_texto="abc",
        acessado_em=datetime.now(timezone.utc),
    )


def test_registrar_artigo_salva_a_fonte():
    fonte, situacao = source_manager.registrar_artigo(_artigo())

    assert situacao == "nova"
    assert fonte.url == "https://exemplo.com/a"


def test_ler_e_registrar_usa_o_leitor(monkeypatch):
    monkeypatch.setattr(source_manager, "ler_artigo", lambda url: _artigo())

    fonte, _ = source_manager.ler_e_registrar("https://exemplo.com/a")

    assert fonte.titulo == "Título A"