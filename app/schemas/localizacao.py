from typing import Literal
from pydantic import BaseModel, Field, model_validator


class Coordenadas(BaseModel):
    latitude: float = Field(ge=-90, le=90, allow_inf_nan=False)
    longitude: float = Field(ge=-180, le=180, allow_inf_nan=False)


class LocalizacaoRequest(Coordenadas):
    consentimento: Literal[True]
    endereco: str | None = Field(None, max_length=255)


class LocalizacaoResponse(BaseModel):
    habilitada: bool
    latitude: float | None = None
    longitude: float | None = None
    endereco: str | None = None


class LojaResponse(BaseModel):
    id: int
    nome: str
    codigo_externo: str | None = None
    endereco: str | None = None
    cidade: str | None = None
    bairro: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    urlMaps: str | None = None
    distanciaKm: float | None = None


class AtualizarLocalizacaoLoja(Coordenadas):
    endereco: str | None = Field(None, max_length=255)
