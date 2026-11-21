"""Provedor de IA que usa o Ollama, rodando localmente."""

import logging

import httpx

from app.ai.base import ErroProvedorIA, MensagemChat, ProvedorIA
from app.core import config

logger = logging.getLogger(__name__)

_PAPEIS_OLLAMA = {"usuario": "user", "assistente": "assistant", "sistema": "system"}


def _converter(mensagem: MensagemChat) -> dict[str, str]:
    if mensagem.papel not in _PAPEIS_OLLAMA:
        raise ValueError(f"Papel inválido: {mensagem.papel!r}")
    return {"role": _PAPEIS_OLLAMA[mensagem.papel], "content": mensagem.texto}


class OllamaProvider(ProvedorIA):
    nome = "ollama"

    def __init__(
        self,
        modelo: str = config.OLLAMA_MODEL,
        base_url: str = config.OLLAMA_URL,
        timeout: float = config.OLLAMA_TIMEOUT,
    ) -> None:
        self.modelo = modelo
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def responder(self, mensagens: list[MensagemChat]) -> str:
        payload = {
            "model": self.modelo,
            "messages": [_converter(m) for m in mensagens],
            "stream": False,
            "think": False,
            "options": {"num_ctx": config.OLLAMA_NUM_CTX},
        }
        try:
            resposta = httpx.post(f"{self.base_url}/api/chat", json=payload, timeout=self.timeout)
            resposta.raise_for_status()
        except httpx.ConnectError as erro:
            raise ErroProvedorIA(
                "Não consegui conectar ao Ollama. Ele está rodando? (use: ollama serve)"
            ) from erro
        except httpx.TimeoutException as erro:
            raise ErroProvedorIA("O Ollama demorou demais para responder.") from erro
        except httpx.HTTPStatusError as erro:
            codigo = erro.response.status_code
            raise ErroProvedorIA(f"O Ollama respondeu com erro {codigo}: {erro.response.text}") from erro

        try:
            dados = resposta.json()
            texto = dados["message"]["content"]
        except (KeyError, ValueError) as erro:
            raise ErroProvedorIA("Resposta inesperada do Ollama.") from erro

        logger.info("Resposta do modelo %s: %s tokens", self.modelo, dados.get("eval_count"))
        return texto.strip()