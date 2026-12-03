from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.deps import get_db, get_admin_id_atual, get_usuario_id_atual
from app.models.loja_externa import LojaExterna
from app.models.usuario import Usuario
from app.schemas.localizacao import LojaResponse, AtualizarLocalizacaoLoja
from app.services.localizacao_service import link_maps, distancia_km

router = APIRouter(prefix='/lojas', tags=['Lojas'])


def resposta(loja, usuario=None):
    return LojaResponse(id=loja.id, nome=loja.nome_publico, codigo_externo=loja.codigo_externo,
        endereco=loja.endereco, cidade=loja.cidade, bairro=loja.bairro,
        latitude=loja.latitude, longitude=loja.longitude, urlMaps=link_maps(loja),
        distanciaKm=distancia_km(usuario.residencia_latitude, usuario.residencia_longitude,
                                 loja.latitude, loja.longitude) if usuario else None)


def ativas(db):
    return db.scalars(select(LojaExterna).where(LojaExterna.ativo.is_(True)).order_by(LojaExterna.nome_exibicao, LojaExterna.nome)).all()


def encontrar(db, loja_id):
    loja = db.get(LojaExterna, loja_id)
    if not loja or not loja.ativo:
        raise HTTPException(404, 'Loja não encontrada.')
    return loja


@router.get('', response_model=list[LojaResponse])
def listar(db: Session = Depends(get_db)):
    return [resposta(l) for l in ativas(db)]


@router.get('/distancias', response_model=list[LojaResponse])
def distancias(response: Response, db: Session = Depends(get_db), usuario_id: int = Depends(get_usuario_id_atual)):
    response.headers['Cache-Control'] = 'no-store'
    usuario = db.get(Usuario, usuario_id)
    return sorted([resposta(l, usuario) for l in ativas(db)], key=lambda l: (l.distanciaKm is None, l.distanciaKm or 0, l.nome))


@router.get('/{loja_id}', response_model=LojaResponse)
def detalhe(loja_id: int, db: Session = Depends(get_db)):
    return resposta(encontrar(db, loja_id))


@router.put('/{loja_id}/localizacao', response_model=LojaResponse)
def atualizar(loja_id: int, req: AtualizarLocalizacaoLoja, db: Session = Depends(get_db), admin: int = Depends(get_admin_id_atual)):
    loja = encontrar(db, loja_id)
    loja.latitude, loja.longitude = req.latitude, req.longitude
    loja.url_maps = None
    if req.endereco is not None:
        loja.endereco = req.endereco.strip() or None
    db.commit()
    return resposta(loja)
