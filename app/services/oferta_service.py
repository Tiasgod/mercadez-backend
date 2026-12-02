"""Ofertas rotativas baseadas em diferencas reais entre estabelecimentos."""
import hashlib
import time
from threading import Lock
from weakref import WeakKeyDictionary

from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session

from app.models.afiliado import Afiliado
from app.models.loja_externa import LojaExterna
from app.models.produto import Produto
from app.schemas.oferta import OfertaResponse, PrecoOfertaResponse
from app.services.comparacao_service import comparar_produtos
from app.services.produto_service import ciclo_rotacao

_cache = WeakKeyDictionary()
_lock = Lock()


def _candidatos(db: Session):
    # Agrega no banco, sem materializar centenas de milhares de objetos ORM.
    nome = func.lower(func.trim(Produto.nome_produto))
    afiliado_ativo = Produto.afiliado.has(Afiliado.ativo.is_(True))
    externa_ativa = Produto.loja_externa.has(LojaExterna.ativo.is_(True))
    por_loja = select(
        nome.label("nome"),
        case((afiliado_ativo, Produto.afiliado_id), else_=None).label("afiliado"),
        case((afiliado_ativo, None), else_=Produto.loja_externa_id).label("externa"),
        func.min(Produto.preco).label("preco"),
        func.max(Produto.criado_em).label("criado"),
        func.max(case((Produto.imagem_url.is_not(None) & (func.trim(Produto.imagem_url) != ""), 1), else_=0)).label("foto"),
    ).where(Produto.ativo.is_(True), Produto.preco > 0, or_(afiliado_ativo, externa_ativa)).group_by(nome, "afiliado", "externa").subquery()
    menor, maior = func.min(por_loja.c.preco), func.max(por_loja.c.preco)
    grupos = select(por_loja.c.nome, ((maior-menor)/maior).label("economia"),
                    func.max(por_loja.c.criado).label("criado"),
                    func.max(por_loja.c.foto).label("foto")).group_by(por_loja.c.nome).having(
                        func.count() >= 2, maior > menor).subquery()
    # Somente chaves leves viajam do banco; fotos e precos sao lidos na selecao final.
    return [(r.nome, r.economia, r.criado, r.foto) for r in db.execute(select(grupos)).all()]


def _pool(db: Session):
    # SQLite de testes nao usa cache; producao renova candidatos a cada 5 minutos.
    bind = db.get_bind()
    if bind.dialect.name == "sqlite":
        return _candidatos(db)
    with _lock:
        agora = time.monotonic()
        entrada = _cache.get(bind)
        if entrada is not None and agora - entrada[0] < 300:
            return entrada[1]
        candidatos = _candidatos(db)
        _cache[bind] = (agora, candidatos)
        return candidatos


def _selecionar(pool, limite, ciclo):
    def chave(r):
        return hashlib.sha256(f"{ciclo}:{r[0]}".encode()).digest()
    recentes = sorted(pool, key=lambda r: (r[3], r[2], r[0]), reverse=True)
    economia = sorted(pool, key=lambda r: (r[3], r[1], r[0]), reverse=True)
    variados = sorted(pool, key=lambda r: (-r[3], chave(r)))
    escolhidos = {}
    # Garante diversidade real sem chamar diferenca entre lojas de desconto historico.
    for lista, quantidade in ((recentes[:max(100, limite*5)], limite*3//10),
                              (economia[:max(100, limite*5)], limite*3//10)):
        if quantidade:
            adicionados = 0
            for r in sorted(lista, key=chave):
                if r[0] not in escolhidos:
                    escolhidos[r[0]] = None
                    adicionados += 1
                    if adicionados >= quantidade:
                        break
    for r in variados:
        if len(escolhidos) >= limite:
            break
        escolhidos.setdefault(r[0], None)
    return list(escolhidos)


def listar_ofertas(db: Session, limite: int = 20) -> list[OfertaResponse]:
    nomes = _selecionar(_pool(db), limite, ciclo_rotacao())
    comparacoes = comparar_produtos(db, "", nomes=nomes)
    por_nome = {}
    for c in comparacoes:
        if len(c.precos) < 2 or c.menor_preco >= c.maior_preco:
            continue
        por_nome[c.produto.strip().lower()] = OfertaResponse(
            produto=c.produto, imagemUrl=c.imagemUrl, imagensUrls=c.imagensUrls,
            melhor_loja=c.melhores_lojas[0], preco=c.menor_preco,
            preco_mais_alto=c.maior_preco, economia=c.economia,
            percentual_economia=c.percentual_economia,
            precos=[PrecoOfertaResponse(loja=i.loja, preco=i.preco, imagemUrl=i.imagemUrl,
                                        imagensUrls=i.imagensUrls) for i in c.precos])
    return [por_nome[n] for n in nomes if n in por_nome]
