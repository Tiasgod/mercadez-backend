from decimal import Decimal
from app.models.loja_externa import LojaExterna
from app.models.produto import Produto
from app.services.produto_service import listar_todos, buscar, comparar_por_id
from app.services.oferta_service import listar_ofertas, _selecionar, _candidatos


def preparar(db):
    a = LojaExterna(nome='Nagumo Poa_Kemel', nome_exibicao='Nagumo Poá Kemel', dominio='nagumo.com.br')
    b = LojaExterna(nome='Nagumo Suzano', dominio='nagumo.com.br')
    db.add_all([a,b]); db.flush()
    for i in range(24):
        for loja, preco in ((a, '10.00'), (b, '15.00')):
            db.add(Produto(nome_produto=f'Produto {i:02}', preco=Decimal(preco), loja_externa_id=loja.id, origem='EXTERNO', imagem_url='https://example.com/a.png'))
    db.commit()
    return a,b


def test_rotacao_e_paginacao(db_session):
    preparar(db_session)
    ids = lambda ciclo,offset,limit: [p.id for p in listar_todos(db_session, limit=limit, offset=offset, ciclo=ciclo)]
    todos = ids(12,0,48)
    assert len(set(todos)) == 48
    assert ids(12,0,15)+ids(12,15,15)+ids(12,30,18) == todos
    assert ids(12,48,10) == []
    assert ids(12,0,10) != ids(13,0,10)
    assert listar_todos(db_session, limit=1, ordem='novidades')[0].id == max(todos)


def test_nome_publico_e_filtros(db_session):
    a,b = preparar(db_session)
    assert a.nome == 'Nagumo Poa_Kemel'
    assert a.nome_publico == 'Nagumo Poá Kemel'
    assert b.nome_publico == 'Nagumo Suzano'
    for filtro in ('Nagumo Poá Kemel','Nagumo Poa_Kemel'):
        r = buscar(db_session, 'Produto', mercado=filtro)
        assert len(r) == 24 and all(p.mercado == a.nome_publico for p in r)
    assert len(comparar_por_id(db_session, 1)) == 2


def test_ofertas_rotativas_reais(db_session, monkeypatch):
    preparar(db_session)
    from app.services import oferta_service
    monkeypatch.setattr(oferta_service,'ciclo_rotacao',lambda:12)
    a = listar_ofertas(db_session,10)
    monkeypatch.setattr(oferta_service,'ciclo_rotacao',lambda:13)
    b = listar_ofertas(db_session,10)
    assert len(a) == len(b) == 10
    assert len({x.produto for x in a}) == 10
    assert [x.produto for x in a] != [x.produto for x in b]
    assert all(x.economia == Decimal('5.00') and x.melhor_loja == 'Nagumo Poá Kemel' for x in a)
