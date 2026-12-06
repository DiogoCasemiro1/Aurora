from datetime import datetime, timezone

import pytest

from app.memory import knowledge_memory as km
from app.memory.models import OrigemConhecimento, Verificacao

pytestmark = pytest.mark.usefixtures("banco_temporario")

TEXTO = "Uma rede de computadores conecta dispositivos.\nO modelo OSI tem sete camadas."


def _salvar(texto: str = TEXTO, hash_texto: str = "h1"):
    return km.salvar_fonte(
        url="https://exemplo.com/redes",
        dominio="exemplo.com",
        titulo="Redes",
        autor=None,
        data_publicacao="2004-02-14",
        texto=texto,
        hash_texto=hash_texto,
        acessado_em=datetime.now(timezone.utc),
    )


def test_topico_e_reaproveitado_sem_diferenciar_maiusculas():
    a = km.criar_ou_obter_topico("Arquitetura de Redes")
    b = km.criar_ou_obter_topico("  arquitetura   de redes ")

    assert a.id == b.id
    assert len(km.listar_topicos()) == 1


def test_fonte_nova_e_depois_inalterada():
    fonte, situacao = _salvar()
    assert situacao == km.FONTE_NOVA

    outra, situacao = _salvar()

    assert situacao == km.FONTE_INALTERADA
    assert outra.id == fonte.id
    assert len(km.listar_fontes()) == 1


def test_fonte_com_texto_novo_e_atualizada():
    _salvar()

    fonte, situacao = _salvar(texto="Texto novo sobre redes.", hash_texto="h2")

    assert situacao == km.FONTE_ATUALIZADA
    assert km.obter_fonte(fonte.id).texto == "Texto novo sobre redes."


def test_item_extraido_valido_comeca_como_a_verificar():
    topico = km.criar_ou_obter_topico("Redes")
    fonte, _ = _salvar()

    item = km.adicionar_item(
        topico_id=topico.id,
        conteudo="O modelo OSI tem 7 camadas.",
        origem=OrigemConhecimento.FONTE,
        fonte_id=fonte.id,
        evidencia="O modelo OSI   tem sete camadas.",  # espaços diferentes: deve ser aceito
    )

    assert item.origem == "extraido_da_fonte"
    assert item.verificacao == "a_verificar"


def test_item_extraido_exige_fonte_e_evidencia():
    topico = km.criar_ou_obter_topico("Redes")
    fonte, _ = _salvar()

    with pytest.raises(ValueError, match="exigem"):
        km.adicionar_item(topico_id=topico.id, conteudo="x", origem="extraido_da_fonte")
    with pytest.raises(ValueError, match="exigem"):
        km.adicionar_item(
            topico_id=topico.id, conteudo="x", origem="extraido_da_fonte", fonte_id=fonte.id
        )


def test_evidencia_inventada_e_recusada():
    topico = km.criar_ou_obter_topico("Redes")
    fonte, _ = _salvar()

    with pytest.raises(ValueError, match="não aparece"):
        km.adicionar_item(
            topico_id=topico.id,
            conteudo="A Lua é feita de queijo.",
            origem=OrigemConhecimento.FONTE,
            fonte_id=fonte.id,
            evidencia="A Lua é feita de queijo.",
        )


def test_interpretacao_da_ia_nao_exige_evidencia():
    topico = km.criar_ou_obter_topico("Redes")

    item = km.adicionar_item(
        topico_id=topico.id, conteudo="Resumo feito pela IA.", origem=OrigemConhecimento.IA
    )

    assert item.origem == "interpretacao_ia"
    assert item.fonte_id is None
    assert item.verificacao == "a_verificar"


def test_origem_invalida_e_recusada():
    topico = km.criar_ou_obter_topico("Redes")

    with pytest.raises(ValueError, match="Origem inválida"):
        km.adicionar_item(topico_id=topico.id, conteudo="x", origem="inventada")


def test_marcar_verificacao():
    topico = km.criar_ou_obter_topico("Redes")
    item = km.adicionar_item(topico_id=topico.id, conteudo="x", origem=OrigemConhecimento.IA)

    km.marcar_verificacao(item.id, Verificacao.VERIFICADO)

    assert km.listar_itens(topico.id)[0].verificacao == "verificado"


def test_marcar_verificacao_invalida_ou_de_item_inexistente():
    topico = km.criar_ou_obter_topico("Redes")
    item = km.adicionar_item(topico_id=topico.id, conteudo="x", origem=OrigemConhecimento.IA)

    with pytest.raises(ValueError, match="inválida"):
        km.marcar_verificacao(item.id, "talvez")
    with pytest.raises(ValueError, match="não existe"):
        km.marcar_verificacao(9999, "verificado")


def test_listar_itens_filtra_por_origem_e_verificacao():
    topico = km.criar_ou_obter_topico("Redes")
    fonte, _ = _salvar()
    da_fonte = km.adicionar_item(
        topico_id=topico.id,
        conteudo="da fonte",
        origem=OrigemConhecimento.FONTE,
        fonte_id=fonte.id,
        evidencia="O modelo OSI tem sete camadas.",
    )
    km.adicionar_item(topico_id=topico.id, conteudo="da IA", origem=OrigemConhecimento.IA)
    km.marcar_verificacao(da_fonte.id, Verificacao.VERIFICADO)

    so_ia = km.listar_itens(topico.id, origem=OrigemConhecimento.IA)
    so_verificados = km.listar_itens(topico.id, verificacao=Verificacao.VERIFICADO)

    assert [i.conteudo for i in so_ia] == ["da IA"]
    assert [i.conteudo for i in so_verificados] == ["da fonte"]