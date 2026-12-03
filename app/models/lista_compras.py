from datetime import datetime, timezone
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class ListaCompras(Base):
    __tablename__ = 'listas_compras'
    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey('usuarios.id', ondelete='CASCADE'), index=True)
    nome: Mapped[str] = mapped_column(String(120))
    loja_referencia_id: Mapped[int | None] = mapped_column(ForeignKey('lojas_externas.id', ondelete='SET NULL'), nullable=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    itens: Mapped[list['ListaComprasItem']] = relationship(back_populates='lista', cascade='all, delete-orphan', order_by='ListaComprasItem.id')


class ListaComprasItem(Base):
    __tablename__ = 'listas_compras_itens'
    __table_args__ = (UniqueConstraint('lista_id', 'produto_id', name='uk_lista_compras_produto'),
                      CheckConstraint('quantidade >= 1 AND quantidade <= 999', name='ck_lista_compras_quantidade'))
    id: Mapped[int] = mapped_column(primary_key=True)
    lista_id: Mapped[int] = mapped_column(ForeignKey('listas_compras.id', ondelete='CASCADE'), index=True)
    produto_id: Mapped[int] = mapped_column(ForeignKey('produtos.id'))
    quantidade: Mapped[int] = mapped_column(Integer, default=1)
    lista: Mapped[ListaCompras] = relationship(back_populates='itens')
    produto: Mapped['Produto'] = relationship()
