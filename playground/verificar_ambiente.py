"""Ponto de entrada do AURORA.

Por enquanto, este arquivo apenas verifica se o ambiente está correto.
"""

import platform
import sys
from pathlib import Path


def em_ambiente_virtual() -> bool:
    """Retorna True se o Python atual está rodando dentro de uma venv."""
    return sys.prefix != sys.base_prefix


def main() -> None:
    print("=== AURORA: verificação do ambiente ===")
    print(f"Python: {platform.python_version()}")
    print(f"Executável: {sys.executable}")
    print(f"Ambiente virtual ativo: {'sim' if em_ambiente_virtual() else 'NÃO'}")
    print(f"Arquitetura: {platform.machine()}")
    print(f"Pasta do projeto: {Path(__file__).resolve().parent}")


if __name__ == "__main__":
    main()