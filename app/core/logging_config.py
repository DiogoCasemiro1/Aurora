"""Configuração central dos logs do AURORA."""

import logging
import sys
from logging.handlers import RotatingFileHandler
from types import TracebackType

from app.core import config

FORMATO = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
_configurado = False


def _registrar_excecao_nao_tratada(
    tipo: type[BaseException], valor: BaseException, traceback: TracebackType | None
) -> None:
    """Grava no log qualquer erro que ninguém tratou, e depois segue o comportamento normal."""
    if not issubclass(tipo, KeyboardInterrupt):
        logging.getLogger("aurora").critical("Erro não tratado", exc_info=(tipo, valor, traceback))
    sys.__excepthook__(tipo, valor, traceback)


def configurar_logs(nivel: int = logging.INFO, com_console: bool = False) -> None:
    """Configura os logs. Pode ser chamada mais de uma vez sem duplicar nada."""
    global _configurado
    if _configurado:
        return

    config.LOGS_DIR.mkdir(parents=True, exist_ok=True)

    raiz = logging.getLogger()
    raiz.setLevel(nivel)
    formatador = logging.Formatter(FORMATO)

    arquivo = RotatingFileHandler(
        config.LOGS_DIR / "aurora.log",
        maxBytes=1_000_000,
        backupCount=3,
        encoding="utf-8",
    )
    arquivo.setFormatter(formatador)
    raiz.addHandler(arquivo)

    if com_console:
        console = logging.StreamHandler()
        console.setFormatter(formatador)
        raiz.addHandler(console)

    # Bibliotecas de rede são "tagarelas" no nível INFO; só nos interessam os avisos delas.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)

    sys.excepthook = _registrar_excecao_nao_tratada
    _configurado = True