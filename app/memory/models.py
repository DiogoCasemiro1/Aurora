"""Modelos (tabelas) do banco de dados do AURORA."""

from datetime import datetime, timezone
from enum import StrEnum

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

class OrigemConhecimento(StrEnum):
    """De onde veio a informação."""

    FONTE = "extraido_da_fonte"
    IA = "interpretacao_ia"


class Verificacao(StrEnum):
    """Em que estado de confirmação a informação está."""

    A_VERIFICAR = "a_verificar"
    VERIFICADO = "verificado"
    CONTESTADO = "contestado"


class Topico(Base):
    __tablename__ = "topicos"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(200), unique=True)
    criado_em: Mapped[datetime] = mapped_column(default=agora_utc)


class Fonte(Base):
    __tablename__ = "fontes"

    id: Mapped[int] = mapped_column(primary_key=True)
    url: Mapped[str] = mapped_column(String(2000), unique=True)
    dominio: Mapped[str] = mapped_column(String(255))
    titulo: Mapped[str | None] = mapped_column(String(500))
    autor: Mapped[str | None] = mapped_column(String(300))
    data_publicacao: Mapped[str | None] = mapped_column(String(50))  # detectada automaticamente
    texto: Mapped[str] = mapped_column(Text)
    hash_texto: Mapped[str] = mapped_column(String(64))
    acessado_em: Mapped[datetime] = mapped_column(default=agora_utc)


class ItemConhecimento(Base):
    __tablename__ = "itens_conhecimento"

    id: Mapped[int] = mapped_column(primary_key=True)
    topico_id: Mapped[int] = mapped_column(ForeignKey("topicos.id"))
    fonte_id: Mapped[int | None] = mapped_column(ForeignKey("fontes.id"))
    origem: Mapped[str] = mapped_column(String(30))
    verificacao: Mapped[str] = mapped_column(String(20), default=Verificacao.A_VERIFICAR.value)
    conteudo: Mapped[str] = mapped_column(Text)
    evidencia: Mapped[str | None] = mapped_column(Text)
    criado_em: Mapped[datetime] = mapped_column(default=agora_utc)