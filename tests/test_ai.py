import httpx
import pytest

from app.ai.base import ErroProvedorIA, MensagemChat
from app.ai.ollama_provider import OllamaProvider


def test_converte_papeis_e_devolve_texto(monkeypatch):
    capturado = {}

    def post_falso(url, json, timeout):
        capturado["json"] = json
        return httpx.Response(
            200,
            json={"message": {"content": "  Olá!  "}},
            request=httpx.Request("POST", url),
        )

    monkeypatch.setattr(httpx, "post", post_falso)

    resposta = OllamaProvider().responder([MensagemChat("usuario", "oi")])

    assert resposta == "Olá!"
    assert capturado["json"]["messages"] == [{"role": "user", "content": "oi"}]
    assert capturado["json"]["think"] is False


def test_servidor_desligado_vira_erro_amigavel(monkeypatch):
    def post_falso(url, json, timeout):
        raise httpx.ConnectError("recusado")

    monkeypatch.setattr(httpx, "post", post_falso)

    with pytest.raises(ErroProvedorIA, match="ollama serve"):
        OllamaProvider().responder([MensagemChat("usuario", "oi")])


def test_papel_invalido_levanta_erro():
    with pytest.raises(ValueError):
        OllamaProvider().responder([MensagemChat("robo", "oi")])