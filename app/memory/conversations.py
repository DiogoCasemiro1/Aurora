"""Operações sobre conversas e mensagens."""

from sqlalchemy import select

from app.memory.database import get_session
from app.memory.models import Conversa, Mensagem

PAPEIS_VALIDOS = {"usuario", "assistente", "sistema"}


def criar_conversa(titulo: str = "Nova conversa") -> Conversa:
    with get_session() as sessao:
        conversa = Conversa(titulo=titulo)
        sessao.add(conversa)
        sessao.flush()  # força o INSERT agora, para o id ser gerado
        return conversa


def adicionar_mensagem(conversa_id: int, papel: str, texto: str) -> Mensagem:
    if papel not in PAPEIS_VALIDOS:
        raise ValueError(f"Papel inválido: {papel!r}. Use um de {sorted(PAPEIS_VALIDOS)}.")
    with get_session() as sessao:
        mensagem = Mensagem(conversa_id=conversa_id, papel=papel, texto=texto)
        sessao.add(mensagem)
        sessao.flush()
        return mensagem


def listar_conversas() -> list[Conversa]:
    with get_session() as sessao:
        return list(sessao.scalars(select(Conversa).order_by(Conversa.id.desc())))


def listar_mensagens(conversa_id: int) -> list[Mensagem]:
    with get_session() as sessao:
        consulta = select(Mensagem).where(Mensagem.conversa_id == conversa_id).order_by(Mensagem.id)
        return list(sessao.scalars(consulta))

def renomear_conversa(conversa_id: int, titulo: str) -> None:
    with get_session() as sessao:
        conversa = sessao.get(Conversa, conversa_id)
        if conversa is None:
            raise ValueError(f"A conversa {conversa_id} não existe.")
        conversa.titulo = titulo