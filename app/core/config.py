"""Configurações centrais do AURORA (caminhos e pastas)."""

from pathlib import Path

# config.py está em AURORA/app/core/, então a raiz do projeto é 2 níveis acima.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = DATA_DIR / "logs"
DB_PATH = DATA_DIR / "aurora.db"