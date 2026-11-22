"""Threads de trabalho: tiram tarefas demoradas da thread da janela."""

import logging

from PySide6.QtCore import QThread, Signal

from app.ai.base import ErroProvedorIA
from app.core.assistant import Assistente

logger = logging.getLogger(__name__)


class RespostaThread(QThread):
    """Pede a resposta da Aurora sem travar a janela."""

    resposta_pronta = Signal(str)
    erro = Signal(str)

    def __init__(self, assistente: Assistente, texto: str) -> None:
        super().__init__()
        self.assistente = assistente
        self.texto = texto

    def run(self) -> None:
        try:
            resposta = self.assistente.enviar(self.texto)
        except ErroProvedorIA as erro:
            self.erro.emit(str(erro))
        except Exception as erro:  # qualquer falha inesperada não pode derrubar a janela
            logger.exception("Erro inesperado ao obter a resposta")
            self.erro.emit(f"Erro inesperado: {erro}")
        else:
            self.resposta_pronta.emit(resposta)