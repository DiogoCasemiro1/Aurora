import logging
import sys

import pytest

from app.core import config, logging_config


@pytest.fixture
def raiz_limpa(monkeypatch, tmp_path):
    """Isola o teste: usa pasta temporária e desfaz as mudanças no logging global."""
    raiz = logging.getLogger()
    handlers_antes = list(raiz.handlers)
    nivel_antes = raiz.level
    excepthook_antes = sys.excepthook

    monkeypatch.setattr(config, "LOGS_DIR", tmp_path / "logs")
    monkeypatch.setattr(logging_config, "_configurado", False)

    yield tmp_path / "logs"

    for handler in list(raiz.handlers):
        if handler not in handlers_antes:
            raiz.removeHandler(handler)
            handler.close()
    raiz.setLevel(nivel_antes)
    sys.excepthook = excepthook_antes


def test_cria_o_arquivo_e_grava_mensagens(raiz_limpa):
    logging_config.configurar_logs()

    logging.getLogger("teste").info("mensagem de teste")

    conteudo = (raiz_limpa / "aurora.log").read_text(encoding="utf-8")
    assert "mensagem de teste" in conteudo
    assert "INFO" in conteudo


def test_chamar_duas_vezes_nao_duplica_handlers(raiz_limpa):
    logging_config.configurar_logs()
    quantidade = len(logging.getLogger().handlers)

    logging_config.configurar_logs()

    assert len(logging.getLogger().handlers) == quantidade