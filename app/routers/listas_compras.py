from typing import Annotated
from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session
from app.deps import get_db, get_usuario_id_atual
from app.schemas.lista_compras import CriarLista, AdicionarItem, QuantidadeItem, ListaResponse, ComparacaoLista
from app.services import lista_compras_service as s

def privado(response: Response):
    response.headers['Cache-Control'] = 'no-store'

router = APIRouter(prefix='/listas-compras', tags=['Listas de compras múltiplas'], dependencies=[Depends(privado)])
DB = Annotated[Session, Depends(get_db)]
User = Annotated[int, Depends(get_usuario_id_atual)]

@router.get('', response_model=list[ListaResponse])
def listar(db: DB, usuario_id: User):
    return s.listar(db, usuario_id)

@router.post('', response_model=ListaResponse, status_code=201)
def criar(req: CriarLista, db: DB, usuario_id: User):
    return s.criar(db, usuario_id, req)

@router.get('/{lista_id}', response_model=ListaResponse)
def detalhe(lista_id: int, db: DB, usuario_id: User):
    return s.resposta(s.obter(db, usuario_id, lista_id))

@router.put('/{lista_id}', response_model=ListaResponse)
def editar(lista_id: int, req: CriarLista, db: DB, usuario_id: User):
    return s.editar(db, usuario_id, lista_id, req)

@router.delete('/{lista_id}', status_code=204)
def apagar(lista_id: int, db: DB, usuario_id: User):
    s.apagar(db, usuario_id, lista_id)
    return Response(status_code=204)

@router.post('/{lista_id}/itens', response_model=ListaResponse)
def adicionar(lista_id: int, req: AdicionarItem, db: DB, usuario_id: User):
    return s.adicionar(db, usuario_id, lista_id, req)

@router.put('/{lista_id}/itens/{item_id}', response_model=ListaResponse)
def quantidade(lista_id: int, item_id: int, req: QuantidadeItem, db: DB, usuario_id: User):
    return s.modificar_item(db, usuario_id, lista_id, item_id, req.quantidade)

@router.delete('/{lista_id}/itens/{item_id}', response_model=ListaResponse)
def remover(lista_id: int, item_id: int, db: DB, usuario_id: User):
    return s.modificar_item(db, usuario_id, lista_id, item_id)

@router.get('/{lista_id}/comparacao', response_model=ComparacaoLista)
def comparar(lista_id: int, db: DB, usuario_id: User, response: Response, loja_id: list[int] | None = Query(None, max_length=100)):
    response.headers['Cache-Control'] = 'no-store'
    return s.comparar(db, usuario_id, lista_id, loja_id)
