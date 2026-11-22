"""Janela principal do AURORA."""

import html

from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.core.assistant import Assistente
from app.interface.sidebar import Sidebar
from app.interface.styles import COR_AURORA, COR_ERRO, COR_USUARIO
from app.interface.workers import RespostaThread


class JanelaPrincipal(QMainWindow):
    def __init__(self, assistente: Assistente) -> None:
        super().__init__()
        self.assistente = assistente
        self.thread_resposta: RespostaThread | None = None
        self._aguardando = False
        self._texto_pendente = ""

        self.setWindowTitle("AURORA")
        self.resize(1000, 680)

        self.sidebar = Sidebar()

        self.area_chat = QTextEdit()
        self.area_chat.setReadOnly(True)

        self.rotulo_status = QLabel("")
        self.rotulo_status.setObjectName("status")

        self.campo = QLineEdit()
        self.campo.setPlaceholderText("Escreva uma mensagem para a Aurora...")
        self.botao_enviar = QPushButton("Enviar")
        self.botao_enviar.setObjectName("enviar")

        linha_envio = QHBoxLayout()
        linha_envio.addWidget(self.campo)
        linha_envio.addWidget(self.botao_enviar)

        painel_chat = QVBoxLayout()
        painel_chat.setContentsMargins(16, 16, 16, 16)
        painel_chat.addWidget(self.area_chat)
        painel_chat.addWidget(self.rotulo_status)
        painel_chat.addLayout(linha_envio)

        central = QWidget()
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self.sidebar)
        layout.addLayout(painel_chat, 1)
        self.setCentralWidget(central)

        self.botao_enviar.clicked.connect(self.enviar)
        self.campo.returnPressed.connect(self.enviar)
        self.sidebar.nova_conversa_solicitada.connect(self.nova_conversa)
        self.sidebar.conversa_selecionada.connect(self.trocar_conversa)

        self._atualizar_sidebar()
        self._carregar_conversa()
        self.campo.setFocus()

    # ----- ações do usuário -----

    def enviar(self) -> None:
        texto = self.campo.text().strip()
        if not texto or self._aguardando:
            return

        self._texto_pendente = texto
        self._mostrar_mensagem("usuario", texto)
        self.campo.clear()
        self._definir_ocupado(True)

        self.thread_resposta = RespostaThread(self.assistente, texto)
        self.thread_resposta.resposta_pronta.connect(self._ao_receber_resposta)
        self.thread_resposta.erro.connect(self._ao_ocorrer_erro)
        self.thread_resposta.start()

    def nova_conversa(self) -> None:
        if self._aguardando:
            return
        if self.assistente.historico():  # evita empilhar conversas vazias
            self.assistente.nova_conversa()
            self._atualizar_sidebar()
            self._carregar_conversa()
        self.campo.setFocus()

    def trocar_conversa(self, conversa_id: int) -> None:
        if self._aguardando or conversa_id == self.assistente.conversa_id:
            return
        self.assistente.selecionar_conversa(conversa_id)
        self._carregar_conversa()
        self.campo.setFocus()

    # ----- respostas da thread de trabalho -----

    def _ao_receber_resposta(self, resposta: str) -> None:
        self._mostrar_mensagem("assistente", resposta)
        self._definir_ocupado(False)
        self._atualizar_sidebar()

    def _ao_ocorrer_erro(self, mensagem: str) -> None:
        self._mostrar_aviso(mensagem)
        self.campo.setText(self._texto_pendente)  # devolve o texto para tentar de novo
        self._definir_ocupado(False)

    # ----- apoio à tela -----

    def _definir_ocupado(self, ocupado: bool) -> None:
        self._aguardando = ocupado
        self.campo.setEnabled(not ocupado)
        self.botao_enviar.setEnabled(not ocupado)
        self.sidebar.setEnabled(not ocupado)
        self.rotulo_status.setText("Aurora está pensando..." if ocupado else "")
        if not ocupado:
            self.campo.setFocus()

    def _atualizar_sidebar(self) -> None:
        self.sidebar.carregar(self.assistente.listar_conversas(), self.assistente.conversa_id)

    def _carregar_conversa(self) -> None:
        self.area_chat.clear()
        for mensagem in self.assistente.historico():
            self._mostrar_mensagem(mensagem.papel, mensagem.texto)

    def _mostrar_mensagem(self, papel: str, texto: str) -> None:
        quem, cor = ("Você", COR_USUARIO) if papel == "usuario" else ("Aurora", COR_AURORA)
        corpo = html.escape(texto).replace("\n", "<br>")
        self.area_chat.append(f'<p><b style="color:{cor}">{quem}</b><br>{corpo}</p>')
        self._rolar_para_o_fim()

    def _mostrar_aviso(self, texto: str) -> None:
        self.area_chat.append(f'<p style="color:{COR_ERRO}"><i>{html.escape(texto)}</i></p>')
        self._rolar_para_o_fim()

    def _rolar_para_o_fim(self) -> None:
        barra = self.area_chat.verticalScrollBar()
        barra.setValue(barra.maximum())

    def closeEvent(self, event: QCloseEvent) -> None:
        if self._aguardando:
            self.rotulo_status.setText("Aguarde a resposta da Aurora antes de fechar.")
            event.ignore()
            return
        if self.thread_resposta is not None:
            self.thread_resposta.wait()
        event.accept()