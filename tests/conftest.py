import pytest

from app.memory import database


@pytest.fixture
def banco_temporario(tmp_path):
    """Cria um banco SQLite novo, numa pasta temporária, para o teste."""
    database.init_db(tmp_path / "teste.db")