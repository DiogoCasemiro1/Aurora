"""Núcleo do AURORA: coordena o banco de dados e a IA."""

import logging

from app.ai.base import MensagemChat, ProvedorIA
from app.memory import conversations
from app.memory.models import Mensagem

logger = logging.getLogger(__name__)

PROMPT_SISTEMA = (
    "Você é a Aurora, uma assistente pessoal inteligente. "
    "Responda sempre em português do Brasil, de forma clara e objetiva. "
    "Se não souber algo, diga que não sabe em vez de inventar."
)


class Assistente:
    def __init__(self, provedor: ProvedorIA, limite_historico: int = 20) -> None:
        self.provedor = provedor
        self.limite_historico = limite_historico
        self.conversa_id: int | None = None

    def iniciar(self) -> None:
        """Retoma a conversa mais recente ou, se não houver nenhuma, cria uma."""
        existentes = conversations.listar_conversas()
        if existentes:
            self.conversa_id = existentes[0].id
        else:
            self.nova_conversa()

    def nova_conversa(self) -> None:
        self.conversa_id = conversations.criar_conversa().id

    def historico(self) -> list[Mensagem]:
        return conversations.listar_mensagens(self._conversa_atual())

    def enviar(self, texto: str) -> str:
        """Envia uma mensagem do usuário e devolve a resposta da Aurora."""
        texto = texto.strip()
        if not texto:
            raise ValueError("A mensagem não pode estar vazia.")

        conversa_id = self._conversa_atual()
        anteriores = conversations.listar_mensagens(conversa_id)[-self.limite_historico :]

        contexto = [MensagemChat("sistema", PROMPT_SISTEMA)]
        contexto += [MensagemChat(m.papel, m.texto) for m in anteriores]
        contexto.append(MensagemChat("usuario", texto))

        resposta = self.provedor.responder(contexto)  # pode levantar ErroProvedorIA

        conversations.adicionar_mensagem(conversa_id, "usuario", texto)
        conversations.adicionar_mensagem(conversa_id, "assistente", resposta)
        return resposta

    def _conversa_atual(self) -> int:
        if self.conversa_id is None:
            raise RuntimeError("Chame iniciar() antes de usar o assistente.")
        return self.conversa_id