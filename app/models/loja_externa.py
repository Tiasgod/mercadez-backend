"""
Modelo de loja externa.
"""
from sqlalchemy import Boolean, String, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class LojaExterna(Base):
    __tablename__ = "lojas_externas"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    nome: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
    )

    nome_exibicao: Mapped[str | None] = mapped_column(String(150), nullable=True)

    @property
    def nome_publico(self) -> str:
        return (self.nome_exibicao or "").strip() or self.nome

    codigo_externo: Mapped[str | None] = mapped_column(String(50), nullable=True)
    endereco: Mapped[str | None] = mapped_column(String(255), nullable=True)
    cidade: Mapped[str | None] = mapped_column(String(100), nullable=True)
    bairro: Mapped[str | None] = mapped_column(String(100), nullable=True)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    url_maps: Mapped[str | None] = mapped_column(String(2048), nullable=True)

    dominio: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    plataforma: Mapped[str] = mapped_column(
        String(30),
        default="VTEX",
    )

    ativo: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    produtos: Mapped[list["Produto"]] = relationship(
        back_populates="loja_externa",
    )