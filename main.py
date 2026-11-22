"""Ponto de entrada do AURORA (versão com interface gráfica)."""

import sys

from PySide6.QtWidgets import QApplication

from app.ai.ollama_provider import OllamaProvider
from app.core.assistant import Assistente
from app.interface.styles import STYLESHEET
from app.interface.window import JanelaPrincipal
from app.memory import database


def main() -> None:
    database.init_db()
    assistente = Assistente(OllamaProvider())
    assistente.iniciar()

    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    janela = JanelaPrincipal(assistente)
    janela.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()