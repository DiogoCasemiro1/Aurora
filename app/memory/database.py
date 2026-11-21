"""Conexão com o banco SQLite e gerenciamento de sessões."""

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.core import config
from app.memory.models import Base

_engine: Engine | None = None
_session_factory: sessionmaker[Session] | None = None


def init_db(db_path: Path | None = None) -> None:
    """Cria o banco (se não existir) e prepara as sessões."""
    global _engine, _session_factory
    caminho = db_path or config.DB_PATH
    caminho.parent.mkdir(parents=True, exist_ok=True)
    _engine = create_engine(f"sqlite:///{caminho}")

    @event.listens_for(_engine, "connect")
    def _ativar_chaves_estrangeiras(conexao, _registro):
        cursor = conexao.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(_engine)
    _session_factory = sessionmaker(_engine, expire_on_commit=False)


@contextmanager
def get_session() -> Iterator[Session]:
    """Entrega uma sessão; faz commit se tudo deu certo e rollback se der erro."""
    if _session_factory is None:
        raise RuntimeError("Chame init_db() antes de usar o banco.")
    with _session_factory() as sessao:
        try:
            yield sessao
            sessao.commit()
        except Exception:
            sessao.rollback()
            raise