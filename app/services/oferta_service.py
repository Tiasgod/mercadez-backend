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


def _candidatos(db: Session, loja_id=None):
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
                    func.max(por_loja.c.foto).label("foto"),
                    (maior-menor).label("economia_reais"),
                    menor.label("menor_preco")).group_by(por_loja.c.nome).having(
                        func.count() >= 2, maior > menor)
    if loja_id is not None:
        grupos = grupos.having(func.min(case((por_loja.c.externa == loja_id, por_loja.c.preco), else_=None)) == menor)
    grupos = grupos.subquery()
    # Somente chaves leves viajam do banco; fotos e precos sao lidos na selecao final.
    return [(r.nome, r.economia, r.criado, r.foto, r.economia_reais, r.menor_preco) for r in db.execute(select(grupos)).all()]


def _pool(db: Session, loja_id=None):
    # SQLite de testes nao usa cache; producao renova candidatos a cada 5 minutos.
    bind = db.get_bind()
    if bind.dialect.name == "sqlite":
        return _candidatos(db, loja_id)
    with _lock:
        agora = time.monotonic()
        entradas = _cache.setdefault(bind, {})
        for k in list(entradas):
            if agora - entradas[k][0] >= 300:
                del entradas[k]
        entrada = entradas.get(loja_id)
        if entrada is not None and agora - entrada[0] < 300:
            return entrada[1]
        candidatos = _candidatos(db, loja_id)
        if len(entradas) >= 32:
            entradas.pop(next(iter(entradas)))
        entradas[loja_id] = (agora, candidatos)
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


def listar_ofertas(db: Session, limite: int = 20, loja_id=None, ordem: str = "rotativas") -> list[OfertaResponse]:
    if loja_id is not None:
        loja = db.get(LojaExterna, loja_id)
        if not loja or not loja.ativo:
            return []
    # A Home continua rotativa. A tela de ofertas pode consultar o ranking
    # dos candidatos de todo o catalogo, e nao apenas uma amostra rotativa.
    pool = _pool(db, loja_id)
    if ordem == "rotativas":
        nomes = _selecionar(pool, limite, ciclo_rotacao())
    else:
        chave = {
            "economia_percentual": lambda r: (-r[1], -r[4], r[0]),
            "economia_reais": lambda r: (-r[4], -r[1], r[0]),
            "menor": lambda r: (r[5], -r[1], r[0]),
            "maior": lambda r: (-r[5], -r[1], r[0]),
        }[ordem]
        # Pequena reserva para candidatos cujo preco mudou desde o cache.
        nomes = [r[0] for r in sorted(pool, key=chave)[:min(len(pool), limite + 25)]]
    comparacoes = comparar_produtos(db, "", nomes=nomes)
    por_nome = {}
    for c in comparacoes:
        if len(c.precos) < 2 or c.menor_preco >= c.maior_preco:
            continue
        selecionada = next((i for i in c.precos if i.lojaId == loja_id and i.preco == c.menor_preco), None) if loja_id is not None else None
        if loja_id is not None and selecionada is None:
            continue
        melhor = selecionada or c.precos[0]
        por_nome[c.produto.strip().lower()] = OfertaResponse(
            produtoId=melhor.produtoId, lojaId=melhor.lojaId,
            produto=c.produto, imagemUrl=c.imagemUrl, imagensUrls=c.imagensUrls,
            melhor_loja=selecionada.loja if selecionada else c.melhores_lojas[0], preco=c.menor_preco,
            preco_mais_alto=c.maior_preco, economia=c.economia,
            percentual_economia=c.percentual_economia,
            precos=[PrecoOfertaResponse(produtoId=i.produtoId, loja=i.loja, preco=i.preco, imagemUrl=i.imagemUrl,
                                        imagensUrls=i.imagensUrls, lojaId=i.lojaId, endereco=i.endereco, latitude=i.latitude, longitude=i.longitude, urlMaps=i.urlMaps) for i in c.precos])
    resultado = [por_nome[n] for n in nomes if n in por_nome]
    if ordem != "rotativas":
        chave_final = {
            "economia_percentual": lambda o: (-o.percentual_economia, -o.economia, o.produto.casefold()),
            "economia_reais": lambda o: (-o.economia, -o.percentual_economia, o.produto.casefold()),
            "menor": lambda o: (o.preco, -o.percentual_economia, o.produto.casefold()),
            "maior": lambda o: (-o.preco, -o.percentual_economia, o.produto.casefold()),
        }[ordem]
        resultado.sort(key=chave_final)
    return resultado[:limite]
