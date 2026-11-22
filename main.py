"""Ponto de entrada do AURORA (versão com interface gráfica)."""

import logging
import sys

from PySide6.QtWidgets import QApplication

from app.ai.ollama_provider import OllamaProvider
from app.core.assistant import Assistente
from app.core.logging_config import configurar_logs
from app.interface.styles import STYLESHEET
from app.interface.window import JanelaPrincipal
from app.memory import database

logger = logging.getLogger("aurora")


def main() -> None:
    configurar_logs()
    logger.info("AURORA iniciando")

    database.init_db()
    assistente = Assistente(OllamaProvider())
    assistente.iniciar()

    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    janela = JanelaPrincipal(assistente)
    janela.show()

    codigo = app.exec()
    logger.info("AURORA encerrado (código %s)", codigo)
    sys.exit(codigo)


if __name__ == "__main__":
    main()