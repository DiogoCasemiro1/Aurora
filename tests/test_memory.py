import pytest
from sqlalchemy.exc import IntegrityError

from app.memory import conversations, database


@pytest.fixture(autouse=True)
def banco_temporario(tmp_path):
    """Antes de cada teste, cria um banco novo numa pasta temporária."""
    database.init_db(tmp_path / "teste.db")


def test_criar_conversa_gera_id():
    conversa = conversations.criar_conversa("Minha conversa")
    assert conversa.id is not None
    assert conversa.titulo == "Minha conversa"


def test_mensagens_ficam_na_ordem_de_envio():
    conversa = conversations.criar_conversa()
    conversations.adicionar_mensagem(conversa.id, "usuario", "primeira")
    conversations.adicionar_mensagem(conversa.id, "assistente", "segunda")
    textos = [m.texto for m in conversations.listar_mensagens(conversa.id)]
    assert textos == ["primeira", "segunda"]


def test_conversas_mais_recentes_vem_primeiro():
    conversations.criar_conversa("A")
    conversations.criar_conversa("B")
    titulos = [c.titulo for c in conversations.listar_conversas()]
    assert titulos == ["B", "A"]


def test_mensagens_de_conversas_diferentes_nao_se_misturam():
    a = conversations.criar_conversa("A")
    b = conversations.criar_conversa("B")
    conversations.adicionar_mensagem(a.id, "usuario", "só da A")
    assert conversations.listar_mensagens(b.id) == []


def test_papel_invalido_levanta_erro():
    conversa = conversations.criar_conversa()
    with pytest.raises(ValueError):
        conversations.adicionar_mensagem(conversa.id, "robo", "oi")


def test_mensagem_em_conversa_inexistente_levanta_erro():
    with pytest.raises(IntegrityError):
        conversations.adicionar_mensagem(9999, "usuario", "oi")

def test_renomear_conversa():
    conversa = conversations.criar_conversa("antigo")
    conversations.renomear_conversa(conversa.id, "novo")
    assert conversations.listar_conversas()[0].titulo == "novo"


def test_renomear_conversa_inexistente_levanta_erro():
    with pytest.raises(ValueError):
        conversations.renomear_conversa(9999, "qualquer")