"""Menu lateral: botão de nova conversa e lista de conversas."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.memory.models import Conversa


class Sidebar(QWidget):
    conversa_selecionada = Signal(int)
    nova_conversa_solicitada = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("sidebar")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setFixedWidth(260)

        logo = QLabel("AURORA")
        logo.setObjectName("logo")

        self.botao_nova = QPushButton("+ Nova conversa")
        self.lista = QListWidget()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.addWidget(logo)
        layout.addWidget(self.botao_nova)
        layout.addWidget(self.lista)

        self.botao_nova.clicked.connect(lambda: self.nova_conversa_solicitada.emit())
        self.lista.itemClicked.connect(self._ao_clicar_em_item)

    def carregar(self, conversas: list[Conversa], selecionada_id: int | None) -> None:
        """Redesenha a lista e destaca a conversa atual."""
        self.lista.clear()
        for conversa in conversas:
            item = QListWidgetItem(conversa.titulo)
            item.setData(Qt.ItemDataRole.UserRole, conversa.id)
            self.lista.addItem(item)
            if conversa.id == selecionada_id:
                self.lista.setCurrentItem(item)

    def _ao_clicar_em_item(self, item: QListWidgetItem) -> None:
        self.conversa_selecionada.emit(item.data(Qt.ItemDataRole.UserRole))