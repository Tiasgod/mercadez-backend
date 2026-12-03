from collections import defaultdict
from decimal import Decimal
from fastapi import HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session, joinedload, selectinload
from app.models.lista_compras import ListaCompras, ListaComprasItem
from app.models.produto import Produto
from app.models.loja_externa import LojaExterna
from app.models.usuario import Usuario
from app.routers.lojas import resposta as loja_resposta
from app.schemas.lista_compras import ListaResponse, ItemLista, ItemComparado, ComparacaoLista, ComparacaoLoja
from app.services.produto_service import _normalizado, normalizar_busca


def consulta_listas(usuario_id):
    return select(ListaCompras).where(ListaCompras.usuario_id == usuario_id).options(selectinload(ListaCompras.itens).joinedload(ListaComprasItem.produto))


def obter(db, usuario_id, lista_id, bloquear=False):
    stmt = consulta_listas(usuario_id).where(ListaCompras.id == lista_id)
    if bloquear:
        stmt = stmt.with_for_update()
    lista = db.scalar(stmt.execution_options(populate_existing=True))
    if not lista:
        raise HTTPException(404, 'Lista não encontrada.')
    return lista


def validar_loja(db, loja_id):
    if loja_id is not None:
        loja = db.get(LojaExterna, loja_id)
        if not loja or not loja.ativo:
            raise HTTPException(404, 'Supermercado não encontrado.')


def resposta(lista):
    itens = [ItemLista(id=i.id, produtoId=i.produto_id, nome=i.produto.nome_produto, quantidade=i.quantidade,
        lojaId=i.produto.loja_externa_id, preco=i.produto.preco, subtotal=i.produto.preco*i.quantidade,
        imagemUrl=i.produto.imagem_url, ativo=i.produto.ativo) for i in lista.itens]
    return ListaResponse(id=lista.id, nome=lista.nome, lojaReferenciaId=lista.loja_referencia_id,
        criadoEm=lista.criado_em, itens=itens, totalReferencia=sum((i.subtotal for i in itens), Decimal('0.00')))


def listar(db, usuario_id):
    return [resposta(l) for l in db.scalars(consulta_listas(usuario_id).order_by(ListaCompras.id.desc())).all()]


def criar(db, usuario_id, req):
    # Serializa a criação de listas por conta em PostgreSQL.
    db.scalar(select(Usuario.id).where(Usuario.id == usuario_id).with_for_update())
    if db.scalar(select(func.count()).select_from(ListaCompras).where(ListaCompras.usuario_id == usuario_id)) >= 50:
        raise HTTPException(400, 'Limite de 50 listas atingido.')
    validar_loja(db, req.lojaReferenciaId)
    lista = ListaCompras(usuario_id=usuario_id, nome=req.nome, loja_referencia_id=req.lojaReferenciaId)
    db.add(lista)
    db.commit()
    return resposta(lista)


def editar(db, usuario_id, lista_id, req):
    lista = obter(db, usuario_id, lista_id, True)
    validar_loja(db, req.lojaReferenciaId)
    if req.lojaReferenciaId is not None and any(i.produto.loja_externa_id != req.lojaReferenciaId for i in lista.itens):
        raise HTTPException(409, "Os itens existentes pertencem a outra filial de referência.")
    lista.nome, lista.loja_referencia_id = req.nome, req.lojaReferenciaId
    db.commit()
    return resposta(lista)


def apagar(db, usuario_id, lista_id):
    db.delete(obter(db, usuario_id, lista_id, True))
    db.commit()


def adicionar(db, usuario_id, lista_id, req):
    lista = obter(db, usuario_id, lista_id, True)
    produto = db.get(Produto, req.produtoId)
    if not produto or not produto.ativo or produto.preco <= 0:
        raise HTTPException(404, 'Produto ativo não encontrado.')
    validar_loja(db, produto.loja_externa_id)
    if produto.loja_externa_id is None:
        raise HTTPException(400, 'Selecione um produto de uma filial externa.')
    if lista.loja_referencia_id is not None and produto.loja_externa_id != lista.loja_referencia_id:
        raise HTTPException(409, "Selecione um produto da filial de referência.")
    item = next((i for i in lista.itens if i.produto_id == produto.id), None)
    if item:
        item.quantidade = req.quantidade
    else:
        if len(lista.itens) >= 100:
            raise HTTPException(400, 'Limite de 100 itens por lista.')
        # Evita a inclusão da mesma identidade por IDs de filiais diferentes.
        if any(normalizar_busca(i.produto.nome_produto) == normalizar_busca(produto.nome_produto) for i in lista.itens):
            raise HTTPException(409, 'Produto já existe na lista; altere sua quantidade.')
        lista.itens.append(ListaComprasItem(produto_id=produto.id, quantidade=req.quantidade))
    db.commit()
    return resposta(obter(db, usuario_id, lista_id))


def modificar_item(db, usuario_id, lista_id, item_id, quantidade=None):
    lista = obter(db, usuario_id, lista_id, True)
    item = next((i for i in lista.itens if i.id == item_id), None)
    if item is None:
        raise HTTPException(404, 'Item não encontrado.')
    if quantidade is None:
        lista.itens.remove(item)
    else:
        item.quantidade = quantidade
    db.commit()
    return resposta(obter(db, usuario_id, lista_id))


def comparar(db: Session, usuario_id, lista_id, lojas_ids=None):
    lista = obter(db, usuario_id, lista_id)
    stmt = select(LojaExterna).where(LojaExterna.ativo.is_(True))
    if lojas_ids is not None:
        stmt = stmt.where(LojaExterna.id.in_(lojas_ids))
    lojas = db.scalars(stmt).all()
    if lojas_ids is not None and set(lojas_ids) != {l.id for l in lojas}:
        raise HTTPException(404, 'Uma ou mais filiais não foram encontradas.')
    usuario = db.get(Usuario, usuario_id)
    nomes = {normalizar_busca(i.produto.nome_produto) for i in lista.itens}
    grupos = defaultdict(list)
    if nomes and lojas:
        # Uma consulta para todos os itens e filiais, utilizando o índice da 0006.
        candidatos = db.scalars(select(Produto).where(Produto.ativo.is_(True), Produto.preco > 0,
            Produto.loja_externa_id.in_([l.id for l in lojas]),
            func.trim(_normalizado(db, Produto.nome_produto)).in_(nomes))).all()
        for p in candidatos:
            grupos[(p.loja_externa_id, normalizar_busca(p.nome_produto))].append(p)
    resultados = []
    for loja in lojas:
        itens = []
        for i in lista.itens:
            candidatos = grupos[(loja.id, normalizar_busca(i.produto.nome_produto))]
            exato = next((p for p in candidatos if p.id == i.produto_id), None)
            # Sem EAN: múltiplos IDs de mesmo nome em outra filial são ambíguos.
            p = exato or (candidatos[0] if len(candidatos) == 1 else None)
            status = 'encontrado' if p else 'ambiguo' if candidatos else 'nao_encontrado'
            itens.append(ItemComparado(itemId=i.id, nome=i.produto.nome_produto, quantidade=i.quantidade,
                status=status, produtoId=p.id if p else None, preco=p.preco if p else None,
                subtotal=p.preco*i.quantidade if p else None))
        encontrados = sum(i.status == 'encontrado' for i in itens)
        parcial = sum((i.subtotal for i in itens if i.subtotal is not None), Decimal('0.00'))
        completa = bool(itens) and encontrados == len(itens)
        resultados.append(ComparacaoLoja(loja=loja_resposta(loja, usuario), completa=completa,
            itensEncontrados=encontrados, itensTotal=len(itens), total=parcial if completa else None,
            totalParcial=parcial, itens=itens))
    resultados.sort(key=lambda r: (not r.completa, r.total if r.completa else -r.itensEncontrados, r.loja.id))
    completas = [r for r in resultados if r.completa]
    return ComparacaoLista(listaId=lista.id, nome=lista.nome, mercados=resultados,
        melhorLojaId=completas[0].loja.id if completas else None,
        economia=completas[-1].total-completas[0].total if len(completas) >= 2 else None)
