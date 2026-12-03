from decimal import Decimal
from pydantic import BaseModel, Field


class PrecoOfertaResponse(BaseModel):
    produtoId: int | None = None
    lojaId: int | None = None
    endereco: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    urlMaps: str | None = None
    loja: str
    preco: Decimal
    imagemUrl: str | None = None
    imagensUrls: list[str] = Field(default_factory=list)


class OfertaResponse(BaseModel):
    produtoId: int | None = None
    lojaId: int | None = None
    produto: str
    melhor_loja: str
    preco: Decimal
    preco_mais_alto: Decimal
    economia: Decimal
    percentual_economia: Decimal
    precos: list[PrecoOfertaResponse]
    imagemUrl: str | None = None
    imagensUrls: list[str] = Field(default_factory=list)
