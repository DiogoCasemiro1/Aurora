from sqlalchemy import ForeignKey, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship


class Base(DeclarativeBase):
    """Classe-mãe de todas as tabelas."""


class Conversa(Base):
    __tablename__ = "conversas"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(100))
    mensagens: Mapped[list["Mensagem"]] = relationship(back_populates="conversa")


class Mensagem(Base):
    __tablename__ = "mensagens"

    id: Mapped[int] = mapped_column(primary_key=True)
    conversa_id: Mapped[int] = mapped_column(ForeignKey("conversas.id"))
    papel: Mapped[str] = mapped_column(String(20))
    texto: Mapped[str]
    conversa: Mapped["Conversa"] = relationship(back_populates="mensagens")


# Banco só na memória: some quando o programa termina.
engine = create_engine("sqlite:///:memory:", echo=True)
Base.metadata.create_all(engine)

with Session(engine) as sessao:
    conversa = Conversa(titulo="Primeira conversa")
    conversa.mensagens.append(Mensagem(papel="usuario", texto="Olá, Aurora!"))
    conversa.mensagens.append(Mensagem(papel="assistente", texto="Olá! Como posso ajudar?"))
    conversa.mensagens.append(Mensagem(papel="usuario", texto="Preciso de sua ajuda para estudar python!"))
    sessao.add(conversa)
    sessao.commit()

with Session(engine) as sessao:
    for m in sessao.scalars(select(Mensagem)):
        print(m.id, m.papel, m.texto)