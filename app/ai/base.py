"""Contrato comum para qualquer provedor de IA (local ou na nuvem)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class MensagemChat:
    """Uma mensagem trocada com o modelo. Papéis: usuario, assistente ou sistema."""

    papel: str
    texto: str


class ErroProvedorIA(Exception):
    """Falha ao obter uma resposta de um provedor de IA."""


class ProvedorIA(ABC):
    """Todo provedor de IA precisa ter um nome e saber responder a uma conversa."""

    nome: str

    @abstractmethod
    def responder(self, mensagens: list[MensagemChat]) -> str:
        """Recebe a conversa inteira e devolve o texto da resposta."""