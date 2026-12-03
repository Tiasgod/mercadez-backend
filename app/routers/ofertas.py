from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.deps import get_db
from app.schemas.oferta import OfertaResponse
from app.services import oferta_service


router = APIRouter(
    prefix="/ofertas",
    tags=["Ofertas"],
)


@router.get(
    "",
    response_model=list[OfertaResponse],
)
def listar_ofertas(
    limite: int = Query(
        20,
        ge=1,
        le=100,
        description="Quantidade máxima de ofertas retornadas",
    ),
    loja_id: int | None = Query(None, ge=1),
    ordem: Literal["rotativas", "economia_percentual", "economia_reais", "menor", "maior"] = Query("rotativas"),
    db: Session = Depends(get_db),
):
    return oferta_service.listar_ofertas(
        db,
        limite, loja_id=loja_id, ordem=ordem,
    )
