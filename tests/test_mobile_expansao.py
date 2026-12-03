from decimal import Decimal
from app.models.usuario import Usuario
from app.models.loja_externa import LojaExterna
from app.models.produto import Produto
from app.core.security import gerar_token
from app.services.localizacao_service import distancia_km


def seed(db):
    u = Usuario(nome='Cliente', email='cliente@example.com', senha='hash-nao-utilizado')
    v = Usuario(nome='Outro', email='outro@example.com', senha='hash-nao-utilizado')
    a = LojaExterna(nome='interno A', nome_exibicao='Filial A', dominio='example.com', endereco='Rua A, 1', latitude=-23.5, longitude=-46.3)
    b = LojaExterna(nome='interno B', nome_exibicao='Filial B', dominio='example.com', endereco='Rua B, 2', latitude=-23.6, longitude=-46.3)
    c = LojaExterna(nome='interno C', nome_exibicao='Filial C', dominio='example.com')
    db.add_all([u,v,a,b,c]); db.flush()
    p = Produto(nome_produto='Arroz Marca 5 kg', preco=Decimal('10'), loja_externa_id=a.id, origem='EXTERNO')
    q = Produto(nome_produto='Arroz Marca 5 kg', preco=Decimal('8'), loja_externa_id=b.id, origem='EXTERNO')
    r = Produto(nome_produto='Arroz Marca 1 kg', preco=Decimal('1'), loja_externa_id=c.id, origem='EXTERNO')
    s = Produto(nome_produto='Feijão Marca 1 kg', preco=Decimal('5'), loja_externa_id=a.id, origem='EXTERNO')
    t = Produto(nome_produto='Feijão Marca 1 kg', preco=Decimal('6'), loja_externa_id=b.id, origem='EXTERNO')
    db.add_all([p,q,r,s,t]); db.commit()
    headers = lambda u: {'Authorization': 'Bearer '+gerar_token(u.id,u.email,'CLIENTE')}
    return (a,b,c,p,q,r,s,t,headers(u),headers(v))


def test_catalogo_filtrado(client, db_session):
    a,b,c,p,q,r,s,t,h,_ = seed(db_session)
    lojas = client.get('/lojas').json()
    assert len(lojas)==3 and lojas[0]['nome']=='Filial A'
    for path in ('/produtos?loja_id=', '/produtos/buscar?q=arroz&loja_id='):
        res=client.get(path+str(b.id)); assert res.status_code==200, res.text
        assert res.json() and all(x['lojaId']==b.id for x in res.json())
    res=client.get(f'/produtos/{p.id}/comparacao'); assert res.status_code==200
    assert {x['lojaId'] for x in res.json()}=={a.id,b.id}
    assert all(x['endereco'] for x in res.json())
    ofertas=client.get(f'/ofertas?loja_id={b.id}'); assert ofertas.status_code==200, ofertas.text
    assert len(ofertas.json())==1 and ofertas.json()[0]['melhor_loja']=='Filial B'
    assert ofertas.json()[0]['precos'][0]['lojaId']==b.id


def test_localizacao_privada(client, db_session):
    a,b,c,p,q,r,s,t,h,h2=seed(db_session)
    path='/usuarios/me/localizacao'
    assert client.get(path).status_code==401
    assert client.put(path,headers=h,json={'latitude':-23.5,'longitude':-46.3,'consentimento':False}).status_code==400
    res=client.put(path,headers=h,json={'latitude':-23.5,'longitude':-46.3,'consentimento':True}); assert res.status_code==200,res.text
    assert res.json()['habilitada'] and res.headers['cache-control']=='no-store'
    assert not client.get(path,headers=h2).json()['habilitada']
    dist=client.get('/lojas/distancias',headers=h).json()
    assert dist[0]['id']==a.id and dist[0]['distanciaKm']==0
    assert dist[-1]['distanciaKm'] is None
    assert 'residencia_latitude' not in client.get('/usuarios/me',headers=h).json()
    assert client.put(f'/lojas/{a.id}/localizacao',headers=h,json={'latitude':0,'longitude':0}).status_code==403
    assert client.delete(path,headers=h).status_code==204
    assert not client.get(path,headers=h).json()['habilitada']


def test_lista_completa_e_isolamento(client, db_session):
    a,b,c,p,q,r,s,t,h,h2=seed(db_session)
    res=client.post('/listas-compras',headers=h,json={'nome':'Compras','lojaReferenciaId':a.id}); assert res.status_code==201,res.text
    path='/listas-compras/'+str(res.json()['id'])
    assert client.get(path,headers=h2).status_code==404
    assert client.get(path+'/comparacao',headers=h).json()['melhorLojaId'] is None
    for produto,n in [(p,2),(s,1)]:
        res=client.post(path+'/itens',headers=h,json={'produtoId':produto.id,'quantidade':n}); assert res.status_code==200,res.text
    assert Decimal(res.json()['totalReferencia'])==25
    assert client.post(path+'/itens',headers=h,json={'produtoId':q.id,'quantidade':1}).status_code==409
    res=client.get(path+'/comparacao',headers=h); assert res.status_code==200,res.text
    data=res.json(); assert data['melhorLojaId']==b.id and Decimal(data['economia'])==3
    assert data['mercados'][-1]['total'] is None and not data['mercados'][-1]['completa']
    assert len(client.get(path+f'/comparacao?loja_id={a.id}',headers=h).json()['mercados'])==1
    assert client.get(path+'/comparacao?loja_id=99999',headers=h).status_code==404
    item=res.json()['mercados'][0]['itens'][0]['itemId']
    assert client.put(path+f'/itens/{item}',headers=h,json={'quantidade':3}).status_code==200
    assert client.delete(path+f'/itens/{item}',headers=h).status_code==200
    assert client.delete(path,headers=h).status_code==204
    assert client.get(path,headers=h).status_code==404


def test_distancia():
    assert distancia_km(0,0,0,1)==111.2
    assert distancia_km(None,None,0,1) is None
