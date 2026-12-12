"""Configurações centrais do AURORA (caminhos e parâmetros)."""

import os
from pathlib import Path

# config.py está em AURORA/app/core/, então a raiz do projeto é 2 níveis acima.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = DATA_DIR / "logs"
DB_PATH = Path(os.environ.get("AURORA_DB_PATH", DATA_DIR / "aurora.db")).expanduser().resolve()

# Ollama: valores padrão, que podem ser trocados por variáveis de ambiente.
OLLAMA_URL = os.environ.get("AURORA_OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("AURORA_OLLAMA_MODEL", "qwen3:8b")
OLLAMA_TIMEOUT = float(os.environ.get("AURORA_OLLAMA_TIMEOUT", "120"))
OLLAMA_NUM_CTX = int(os.environ.get("AURORA_OLLAMA_NUM_CTX", "4096"))