"""Memória de conhecimento: tópicos, fontes e itens de conhecimento com referências."""

import logging
from datetime import datetime

from sqlalchemy import select

from app.memory.database import get_session
from app.memory.models import Fonte, ItemConhecimento, OrigemConhecimento, Topico, Verificacao

logger = logging.getLogger(__name__)

FONTE_NOVA = "nova"
FONTE_ATUALIZADA = "atualizada"
FONTE_INALTERADA = "inalterada"


def _normalizar(texto: str) -> str:
    """Junta espaços e quebras de linha, para comparar trechos sem depender da formatação."""
    return " ".join(texto.split())


def criar_ou_obter_topico(nome: str) -> Topico:
    nome = _normalizar(nome)
    if not nome:
        raise ValueError("O nome do tópico não pode estar vazio.")
    with get_session() as sessao:
        for existente in sessao.scalars(select(Topico)):
            if existente.nome.casefold() == nome.casefold():
                return existente
        topico = Topico(nome=nome)
        sessao.add(topico)
        sessao.flush()
        return topico


def listar_topicos() -> list[Topico]:
    with get_session() as sessao:
        return list(sessao.scalars(select(Topico).order_by(Topico.nome)))


def salvar_fonte(
    *,
    url: str,
    dominio: str,
    titulo: str | None,
    autor: str | None,
    data_publicacao: str | None,
    texto: str,
    hash_texto: str,
    acessado_em: datetime,
) -> tuple[Fonte, str]:
    """Guarda uma fonte. Devolve a fonte e se ela era nova, atualizada ou inalterada."""
    with get_session() as sessao:
        fonte = sessao.scalars(select(Fonte).where(Fonte.url == url)).first()
        if fonte is None:
            fonte = Fonte(
                url=url, dominio=dominio, titulo=titulo, autor=autor,
                data_publicacao=data_publicacao, texto=texto,
                hash_texto=hash_texto, acessado_em=acessado_em,
            )
            sessao.add(fonte)
            situacao = FONTE_NOVA
        elif fonte.hash_texto != hash_texto:
            fonte.dominio = dominio
            fonte.titulo = titulo
            fonte.autor = autor
            fonte.data_publicacao = data_publicacao
            fonte.texto = texto
            fonte.hash_texto = hash_texto
            fonte.acessado_em = acessado_em
            situacao = FONTE_ATUALIZADA
        else:
            fonte.acessado_em = acessado_em
            situacao = FONTE_INALTERADA
        sessao.flush()
        return fonte, situacao


def obter_fonte(fonte_id: int) -> Fonte | None:
    with get_session() as sessao:
        return sessao.get(Fonte, fonte_id)


def listar_fontes() -> list[Fonte]:
    with get_session() as sessao:
        return list(sessao.scalars(select(Fonte).order_by(Fonte.id)))


def adicionar_item(
    *,
    topico_id: int,
    conteudo: str,
    origem: OrigemConhecimento | str,
    fonte_id: int | None = None,
    evidencia: str | None = None,
) -> ItemConhecimento:
    """Registra uma informação aprendida. Todo item nasce como 'a verificar'."""
    conteudo = conteudo.strip()
    if not conteudo:
        raise ValueError("O conteúdo não pode estar vazio.")
    try:
        origem = OrigemConhecimento(origem)
    except ValueError as erro:
        raise ValueError(f"Origem inválida: {origem!r}.") from erro

    with get_session() as sessao:
        fonte = None
        if fonte_id is not None:
            fonte = sessao.get(Fonte, fonte_id)
            if fonte is None:
                raise ValueError(f"A fonte {fonte_id} não existe.")

        if origem == OrigemConhecimento.FONTE:
            if fonte is None or not (evidencia and evidencia.strip()):
                raise ValueError(
                    "Informações extraídas da fonte exigem a fonte e um trecho de evidência."
                )
            if _normalizar(evidencia) not in _normalizar(fonte.texto):
                raise ValueError("O trecho de evidência não aparece no texto da fonte.")

        item = ItemConhecimento(
            topico_id=topico_id,
            fonte_id=fonte_id,
            origem=origem.value,
            verificacao=Verificacao.A_VERIFICAR.value,
            conteudo=conteudo,
            evidencia=evidencia.strip() if evidencia else None,
        )
        sessao.add(item)
        sessao.flush()
        return item


def marcar_verificacao(item_id: int, verificacao: Verificacao | str) -> None:
    try:
        verificacao = Verificacao(verificacao)
    except ValueError as erro:
        raise ValueError(f"Situação de verificação inválida: {verificacao!r}.") from erro
    with get_session() as sessao:
        item = sessao.get(ItemConhecimento, item_id)
        if item is None:
            raise ValueError(f"O item {item_id} não existe.")
        item.verificacao = verificacao.value


def listar_itens(
    topico_id: int,
    origem: OrigemConhecimento | str | None = None,
    verificacao: Verificacao | str | None = None,
) -> list[ItemConhecimento]:
    consulta = select(ItemConhecimento).where(ItemConhecimento.topico_id == topico_id)
    if origem is not None:
        consulta = consulta.where(ItemConhecimento.origem == OrigemConhecimento(origem).value)
    if verificacao is not None:
        consulta = consulta.where(ItemConhecimento.verificacao == Verificacao(verificacao).value)
    with get_session() as sessao:
        return list(sessao.scalars(consulta.order_by(ItemConhecimento.id)))