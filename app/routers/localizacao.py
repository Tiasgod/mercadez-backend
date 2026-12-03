from fastapi import APIRouter, Depends, Response, HTTPException
from sqlalchemy.orm import Session
from app.deps import get_db, get_usuario_id_atual
from app.models.usuario import Usuario
from app.schemas.localizacao import LocalizacaoRequest, LocalizacaoResponse

router = APIRouter(prefix='/usuarios/me/localizacao', tags=['Localização privada'])


def _usuario(db, usuario_id):
    usuario = db.get(Usuario, usuario_id)
    if usuario is None:
        raise HTTPException(404, 'Usuário não encontrado.')
    return usuario


def _resposta(u):
    return LocalizacaoResponse(habilitada=u.residencia_latitude is not None and u.residencia_longitude is not None,
        latitude=u.residencia_latitude, longitude=u.residencia_longitude, endereco=u.residencia_endereco)


@router.get('', response_model=LocalizacaoResponse)
def consultar(response: Response, db: Session = Depends(get_db), usuario_id: int = Depends(get_usuario_id_atual)):
    response.headers['Cache-Control'] = 'no-store'
    return _resposta(_usuario(db, usuario_id))


@router.put('', response_model=LocalizacaoResponse)
def salvar(req: LocalizacaoRequest, response: Response, db: Session = Depends(get_db), usuario_id: int = Depends(get_usuario_id_atual)):
    response.headers['Cache-Control'] = 'no-store'
    u = _usuario(db, usuario_id)
    u.residencia_latitude, u.residencia_longitude = req.latitude, req.longitude
    u.residencia_endereco = req.endereco.strip() or None if req.endereco else None
    db.commit()
    return _resposta(u)


@router.delete('', status_code=204)
def excluir(db: Session = Depends(get_db), usuario_id: int = Depends(get_usuario_id_atual)):
    u = _usuario(db, usuario_id)
    u.residencia_latitude = u.residencia_longitude = u.residencia_endereco = None
    db.commit()
    return Response(status_code=204, headers={'Cache-Control': 'no-store'})
