import sys
import time

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


class TarefaLentaThread(QThread):
    """Executa a tarefa lenta fora da thread principal."""

    concluida = Signal(str)

    def run(self) -> None:
        time.sleep(3)  # este trecho roda na OUTRA thread
        self.concluida.emit("Tarefa lenta terminou.")


class JanelaExemplo(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Exemplo PySide6")
        self.resize(480, 360)

        self.area_texto = QTextEdit()
        self.area_texto.setReadOnly(True)

        self.campo = QLineEdit()
        self.campo.setPlaceholderText("Digite uma mensagem...")

        self.botao_enviar = QPushButton("Enviar")
        self.botao_lento = QPushButton("Tarefa lenta (3 s)")

        linha = QHBoxLayout()
        linha.addWidget(self.campo)
        linha.addWidget(self.botao_enviar)

        layout = QVBoxLayout(self)
        layout.addWidget(self.area_texto)
        layout.addLayout(linha)
        layout.addWidget(self.botao_lento)

        self.thread_lenta: TarefaLentaThread | None = None

        self.botao_enviar.clicked.connect(self.enviar)
        self.campo.returnPressed.connect(self.enviar)
        self.botao_lento.clicked.connect(self.tarefa_lenta)

    def enviar(self) -> None:
        texto = self.campo.text().strip()
        if not texto:
            return
        self.area_texto.append(f"Você: {texto}")
        self.campo.clear()

    def tarefa_lenta(self) -> None:
        self.botao_lento.setEnabled(False)
        self.area_texto.append("Começando tarefa lenta...")

        self.thread_lenta = TarefaLentaThread()
        self.thread_lenta.concluida.connect(self.ao_concluir_tarefa)
        self.thread_lenta.start()

    def ao_concluir_tarefa(self, mensagem: str) -> None:
        self.area_texto.append(mensagem)
        self.botao_lento.setEnabled(True)


def main() -> None:
    app = QApplication(sys.argv)
    janela = JanelaExemplo()
    janela.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()