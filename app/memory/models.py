"""Modelos (tabelas) do banco de dados do AURORA."""

from datetime import datetime, timezone

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def agora_utc() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    """Classe-mãe de todas as tabelas."""


class Conversa(Base):
    __tablename__ = "conversas"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(200), default="Nova conversa")
    criada_em: Mapped[datetime] = mapped_column(default=agora_utc)
    mensagens: Mapped[list["Mensagem"]] = relationship(
        back_populates="conversa",
        cascade="all, delete-orphan",
        order_by="Mensagem.id",
    )


class Mensagem(Base):
    __tablename__ = "mensagens"

    id: Mapped[int] = mapped_column(primary_key=True)
    conversa_id: Mapped[int] = mapped_column(ForeignKey("conversas.id"))
    papel: Mapped[str] = mapped_column(String(20))
    texto: Mapped[str] = mapped_column(Text)
    criada_em: Mapped[datetime] = mapped_column(default=agora_utc)
    conversa: Mapped["Conversa"] = relationship(back_populates="mensagens")