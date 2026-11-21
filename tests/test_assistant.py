import pytest

from app.ai.base import ErroProvedorIA, MensagemChat, ProvedorIA
from app.core.assistant import PROMPT_SISTEMA, Assistente
from app.memory import conversations, database


class ProvedorFalso(ProvedorIA):
    nome = "falso"

    def __init__(self, resposta: str = "ok") -> None:
        self.resposta = resposta
        self.recebido: list[list[MensagemChat]] = []

    def responder(self, mensagens: list[MensagemChat]) -> str:
        self.recebido.append(mensagens)
        return self.resposta


class ProvedorQuebrado(ProvedorIA):
    nome = "quebrado"

    def responder(self, mensagens: list[MensagemChat]) -> str:
        raise ErroProvedorIA("falhou")


@pytest.fixture(autouse=True)
def banco_temporario(tmp_path):
    database.init_db(tmp_path / "teste.db")


def test_enviar_salva_pergunta_e_resposta():
    assistente = Assistente(ProvedorFalso("Olá!"))
    assistente.iniciar()

    assert assistente.enviar("Oi") == "Olá!"

    salvas = [(m.papel, m.texto) for m in assistente.historico()]
    assert salvas == [("usuario", "Oi"), ("assistente", "Olá!")]


def test_historico_e_enviado_ao_modelo():
    provedor = ProvedorFalso()
    assistente = Assistente(provedor)
    assistente.iniciar()

    assistente.enviar("primeira")
    assistente.enviar("segunda")

    ultimo = provedor.recebido[-1]
    assert ultimo[0] == MensagemChat("sistema", PROMPT_SISTEMA)
    assert [m.texto for m in ultimo[1:]] == ["primeira", "ok", "segunda"]


def test_erro_do_provedor_nao_grava_nada():
    assistente = Assistente(ProvedorQuebrado())
    assistente.iniciar()

    with pytest.raises(ErroProvedorIA):
        assistente.enviar("Oi")

    assert assistente.historico() == []


def test_iniciar_retoma_a_conversa_mais_recente():
    conversations.criar_conversa("antiga")
    recente = conversations.criar_conversa("recente")

    assistente = Assistente(ProvedorFalso())
    assistente.iniciar()

    assert assistente.conversa_id == recente.id


def test_limite_de_historico():
    provedor = ProvedorFalso()
    assistente = Assistente(provedor, limite_historico=2)
    assistente.iniciar()

    for i in range(3):
        assistente.enviar(f"msg {i}")

    # sistema + 2 mensagens anteriores + a nova pergunta
    assert len(provedor.recebido[-1]) == 4