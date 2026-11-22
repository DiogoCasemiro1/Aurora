"""Núcleo do AURORA: coordena o banco de dados e a IA."""

import logging
from datetime import datetime

from app.ai.base import MensagemChat, ProvedorIA
from app.memory import conversations
from app.memory.models import Conversa, Mensagem

logger = logging.getLogger(__name__)

PROMPT_BASE = (
    "Você é a Aurora, uma assistente pessoal inteligente. "
    "Responda sempre em português do Brasil, de forma clara e objetiva. "
    "Se não souber algo, diga que não sabe em vez de inventar."
)

DIAS_SEMANA = [
    "segunda-feira", "terça-feira", "quarta-feira", "quinta-feira",
    "sexta-feira", "sábado", "domingo",
]

TAMANHO_MAXIMO_TITULO = 40


def montar_prompt_sistema(agora: datetime) -> str:
    """Junta as instruções fixas com a data e a hora atuais do usuário."""
    dia = DIAS_SEMANA[agora.weekday()]
    return (
        f"{PROMPT_BASE} "
        f"Data e hora atuais do usuário: {dia}, {agora:%d/%m/%Y}, {agora:%H:%M} (UTC{agora:%z})."
    )


def _gerar_titulo(texto: str) -> str:
    """Resume a primeira mensagem em uma linha curta para servir de título."""
    uma_linha = " ".join(texto.split())
    if len(uma_linha) <= TAMANHO_MAXIMO_TITULO:
        return uma_linha
    return uma_linha[: TAMANHO_MAXIMO_TITULO - 3] + "..."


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

    def selecionar_conversa(self, conversa_id: int) -> None:
        self.conversa_id = conversa_id

    def listar_conversas(self) -> list[Conversa]:
        return conversations.listar_conversas()

    def historico(self) -> list[Mensagem]:
        return conversations.listar_mensagens(self._conversa_atual())

    def enviar(self, texto: str) -> str:
        """Envia uma mensagem do usuário e devolve a resposta da Aurora."""
        texto = texto.strip()
        if not texto:
            raise ValueError("A mensagem não pode estar vazia.")

        conversa_id = self._conversa_atual()
        anteriores = conversations.listar_mensagens(conversa_id)[-self.limite_historico :]

        contexto = [MensagemChat("sistema", montar_prompt_sistema(datetime.now().astimezone()))]
        contexto += [MensagemChat(m.papel, m.texto) for m in anteriores]
        contexto.append(MensagemChat("usuario", texto))

        resposta = self.provedor.responder(contexto)  # pode levantar ErroProvedorIA

        conversations.adicionar_mensagem(conversa_id, "usuario", texto)
        conversations.adicionar_mensagem(conversa_id, "assistente", resposta)
        if not anteriores:  # primeira mensagem da conversa: vira o título
            conversations.renomear_conversa(conversa_id, _gerar_titulo(texto))
        return resposta

    def _conversa_atual(self) -> int:
        if self.conversa_id is None:
            raise RuntimeError("Chame iniciar() antes de usar o assistente.")
        return self.conversa_id