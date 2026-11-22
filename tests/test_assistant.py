from datetime import datetime, timedelta, timezone

import pytest

from app.ai.base import ErroProvedorIA, MensagemChat, ProvedorIA
from app.core.assistant import PROMPT_BASE, Assistente, montar_prompt_sistema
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
    assert ultimo[0].papel == "sistema"
    assert ultimo[0].texto.startswith(PROMPT_BASE)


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

def test_prompt_de_sistema_inclui_data_e_hora():
    agora = datetime(2026, 11, 21, 14, 1, tzinfo=timezone(timedelta(hours=-4)))

    prompt = montar_prompt_sistema(agora)

    assert "sábado" in prompt
    assert "21/11/2026" in prompt
    assert "14:01" in prompt

def test_primeira_mensagem_vira_titulo_da_conversa():
    assistente = Assistente(ProvedorFalso())
    assistente.iniciar()

    assistente.enviar("Quero estudar redes de computadores")

    titulos = [c.titulo for c in assistente.listar_conversas()]
    assert titulos == ["Quero estudar redes de computadores"]


def test_titulo_longo_e_abreviado():
    assistente = Assistente(ProvedorFalso())
    assistente.iniciar()

    assistente.enviar("a" * 100)

    titulo = assistente.listar_conversas()[0].titulo
    assert len(titulo) == 40
    assert titulo.endswith("...")


def test_selecionar_conversa_troca_o_historico():
    assistente = Assistente(ProvedorFalso())
    assistente.iniciar()
    assistente.enviar("na primeira")
    primeira = assistente.conversa_id

    assistente.nova_conversa()
    assert assistente.historico() == []

    assistente.selecionar_conversa(primeira)
    assert assistente.historico()[0].texto == "na primeira"