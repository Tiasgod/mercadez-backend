from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, StringConstraints
from typing import Annotated, Literal
from app.schemas.localizacao import LojaResponse

NomeLista = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]

class CriarLista(BaseModel):
    nome: NomeLista
    lojaReferenciaId: int | None = Field(None, ge=1)


class AdicionarItem(BaseModel):
    produtoId: int = Field(ge=1)
    quantidade: int = Field(1, ge=1, le=999)


class QuantidadeItem(BaseModel):
    quantidade: int = Field(ge=1, le=999)


class ItemLista(BaseModel):
    id: int
    produtoId: int
    nome: str
    quantidade: int
    lojaId: int | None = None
    preco: Decimal
    subtotal: Decimal
    imagemUrl: str | None = None
    ativo: bool


class ListaResponse(BaseModel):
    id: int
    nome: str
    lojaReferenciaId: int | None
    criadoEm: datetime
    itens: list[ItemLista]
    totalReferencia: Decimal


class ItemComparado(BaseModel):
    itemId: int
    nome: str
    quantidade: int
    status: Literal['encontrado', 'nao_encontrado', 'ambiguo']
    produtoId: int | None = None
    preco: Decimal | None = None
    subtotal: Decimal | None = None


class ComparacaoLoja(BaseModel):
    loja: LojaResponse
    completa: bool
    itensEncontrados: int
    itensTotal: int
    total: Decimal | None = None
    totalParcial: Decimal
    itens: list[ItemComparado]


class ComparacaoLista(BaseModel):
    listaId: int
    nome: str
    criterio: str = 'nome completo normalizado; SKU/EAN não disponível no catálogo de produção'
    melhorLojaId: int | None = None
    economia: Decimal | None = None
    mercados: list[ComparacaoLoja]
