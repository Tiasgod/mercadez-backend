from decimal import Decimal
from pydantic import BaseModel, Field


class PrecoLojaResponse(BaseModel):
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


class ComparacaoResponse(BaseModel):
    produto: str
    precos: list[PrecoLojaResponse]
    menor_preco: Decimal
    maior_preco: Decimal
    melhores_lojas: list[str]
    economia: Decimal
    percentual_economia: Decimal
    imagemUrl: str | None = None
    imagensUrls: list[str] = Field(default_factory=list)
