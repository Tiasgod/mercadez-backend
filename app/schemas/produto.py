"""Schemas de cadastro e resposta de produtos."""

from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field
from app.services.localizacao_service import dados_loja_produto


class CadastroProdutoRequest(BaseModel):
    nomeProduto: str = Field(min_length=2, max_length=150)
    tags: Optional[str] = Field(default=None, max_length=500)
    preco: Decimal = Field(gt=0, description="Preco deve ser maior que zero")
    quantidade: int = Field(ge=0)
    imagemUrl: Optional[str] = Field(default=None, max_length=2048)
    imagensUrls: list[str] = Field(default_factory=list)


class ProdutoResponse(BaseModel):
    id: int
    nomeProduto: str
    tags: Optional[str] = None
    preco: Decimal
    quantidade: int
    mercado: str
    imagemUrl: Optional[str] = None
    imagensUrls: list[str] = Field(default_factory=list)
    afiliadoId: Optional[int] = None
    lojaId: int | None = None
    endereco: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    urlMaps: str | None = None
    criadoEm: datetime

    model_config = {"from_attributes": True}

    @classmethod
    def de(cls, produto) -> "ProdutoResponse":

        if produto.afiliado is not None:
            mercado = produto.afiliado.mercado

        elif produto.loja_externa is not None:
            mercado = produto.loja_externa.nome_publico

        else:
            mercado = "Mercado não informado"

        return cls(
            id=produto.id,
            nomeProduto=produto.nome_produto,
            tags=produto.tags,
            preco=produto.preco,
            quantidade=produto.quantidade,
            mercado=mercado,
            imagemUrl=produto.imagem_url,
            imagensUrls=produto.imagens_urls or [],
            afiliadoId=produto.afiliado_id,
            criadoEm=produto.criado_em,
            **dados_loja_produto(produto),
        )
