"""Ponte entre a leitura de páginas (knowledge) e o banco de dados (memory)."""

import logging

from app.knowledge.article_reader import ArtigoExtraido, ler_artigo
from app.memory import knowledge_memory
from app.memory.models import Fonte

logger = logging.getLogger(__name__)


def registrar_artigo(artigo: ArtigoExtraido) -> tuple[Fonte, str]:
    """Guarda um artigo já lido como fonte. Devolve a fonte e a situação dela."""
    fonte, situacao = knowledge_memory.salvar_fonte(
        url=artigo.url,
        dominio=artigo.dominio,
        titulo=artigo.titulo,
        autor=artigo.autor,
        data_publicacao=artigo.data_publicacao,
        texto=artigo.texto,
        hash_texto=artigo.hash_texto,
        acessado_em=artigo.acessado_em,
    )
    logger.info("Fonte %s: %s (id %s)", situacao, artigo.dominio, fonte.id)
    return fonte, situacao


def ler_e_registrar(url: str) -> tuple[Fonte, str]:
    """Lê uma página pública (com todas as proteções do leitor) e a guarda como fonte."""
    return registrar_artigo(ler_artigo(url))