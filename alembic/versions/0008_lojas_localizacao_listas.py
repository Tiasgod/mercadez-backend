"""Filiais, localização opcional e listas múltiplas sem alterar a lista legada."""
from alembic import op
import sqlalchemy as sa

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None

FILIAIS = [{'nome': 'Nagumo Poa',
  'codigo_externo': '22',
  'endereco': 'Av. Getúlio Vargas, 1100, Calmon Viana, Poá - SP',
  'bairro': 'Calmon Viana',
  'cidade': 'Poá',
  'url_maps': None,
  'latitude': -23.53412,
  'longitude': -46.339545},
 {'nome': 'Nagumo Poa_Kemel',
  'codigo_externo': '45',
  'endereco': 'Rua Maria do Rosário, 76, Jardim Ivonete, Poá - SP',
  'bairro': 'Jardim Ivonete',
  'cidade': 'Poá',
  'url_maps': None,
  'latitude': -23.51741,
  'longitude': -46.366129},
 {'nome': 'Nagumo Itaqua',
  'codigo_externo': '30',
  'endereco': 'Estrada de São Bento, 549, Jardim Odete, Itaquaquecetuba - SP',
  'bairro': 'Jardim Odete',
  'cidade': 'Itaquaquecetuba',
  'url_maps': None,
  'latitude': -23.463668,
  'longitude': -46.330502},
 {'nome': 'Nagumo Suzano',
  'codigo_externo': '27',
  'endereco': 'Av. Brasília, 700, Vila Mazza, Suzano - SP',
  'bairro': 'Vila Mazza',
  'cidade': 'Suzano',
  'url_maps': None,
  'latitude': -23.544106,
  'longitude': -46.300553},
 {'nome': 'Nagumo_Suzano_Dona_Benta',
  'codigo_externo': '23',
  'endereco': 'Av. Francisco Marengo, 2301, Jardim Dona Benta, Suzano - SP',
  'bairro': 'Jardim Dona Benta',
  'cidade': 'Suzano',
  'url_maps': None,
  'latitude': -23.500481,
  'longitude': -46.296732},
 {'nome': 'Nagumo_Mogi_Alto_Ipiranga',
  'codigo_externo': '52',
  'endereco': 'Av. Henrique Eroles, 1333, Alto Ipiranga, Mogi das Cruzes - SP',
  'bairro': 'Alto Ipiranga',
  'cidade': 'Mogi das Cruzes',
  'url_maps': None,
  'latitude': -23.540892,
  'longitude': -46.201126},
 {'nome': 'Nagumo_Itaqua_Vila_Zeferina',
  'codigo_externo': '39',
  'endereco': 'Estrada de Santa Isabel, 1254, Vila Zeferina, Itaquaquecetuba - SP',
  'bairro': 'Vila Zeferina',
  'cidade': 'Itaquaquecetuba',
  'url_maps': None,
  'latitude': -23.483966,
  'longitude': -46.356328},
 {'nome': 'Nagumo_Guarulhos_Merc_Bonsucesso',
  'codigo_externo': '41',
  'endereco': 'Estrada Acácio Antônio Batista, 763, Vila Nova Bonsucesso, Guarulhos - SP',
  'bairro': 'Vila Nova Bonsucesso',
  'cidade': 'Guarulhos',
  'url_maps': None,
  'latitude': -23.399857,
  'longitude': -46.400244},
 {'nome': 'Nagumo_Guarulhos_Bonsucesso',
  'codigo_externo': '55',
  'endereco': 'Rua Tamotsu Iwasse, 3, Vila Nova Bonsucesso, Guarulhos - SP',
  'bairro': 'Vila Nova Bonsucesso',
  'cidade': 'Guarulhos',
  'url_maps': 'https://maps.app.goo.gl/gUyHf83JuWnY3EK49',
  'latitude': -23.405334,
  'longitude': -46.387513},
 {'nome': 'Nagumo_Guarulhos_Cumbica',
  'codigo_externo': '42',
  'endereco': 'Av. Caminho do Campo do Rincão, 254, Jardim Cumbica, Guarulhos - SP',
  'bairro': 'Jardim Cumbica',
  'cidade': 'Guarulhos',
  'url_maps': 'https://maps.app.goo.gl/yxwihBbSKq8aVETv5',
  'latitude': -23.453068,
  'longitude': -46.440819},
 {'nome': 'Nagumo_Guarulhos_Shopping_Pimentas',
  'codigo_externo': '49',
  'endereco': 'Estrada Presidente Juscelino Kubitschek de Oliveira, 2615, Parque São Miguel, Guarulhos - SP',
  'bairro': 'Parque São Miguel',
  'cidade': 'Guarulhos',
  'url_maps': 'https://maps.app.goo.gl/oCw9J3DnCzCfEt796',
  'latitude': -23.456101,
  'longitude': -46.408854},
 {'nome': 'Nagumo_Guarulhos_Continental',
  'codigo_externo': '51',
  'endereco': 'Av. João Palma Aleman, 715, Parque Continental I, Guarulhos - SP',
  'bairro': 'Parque Continental I',
  'cidade': 'Guarulhos',
  'url_maps': 'https://maps.app.goo.gl/sTa5ANR67zbYZeFe6',
  'latitude': -23.437489,
  'longitude': -46.558042},
 {'nome': 'Nagumo_Guarulhos_Elenco',
  'codigo_externo': '56',
  'endereco': 'Estrada do Elenco, 848, Jardim Dona Meri, Guarulhos - SP',
  'bairro': 'Jardim Dona Meri',
  'cidade': 'Guarulhos',
  'url_maps': 'https://maps.app.goo.gl/zfUc81wWikKKb5Hq5',
  'latitude': -23.419708,
  'longitude': -46.500352},
 {'nome': 'Nagumo_Guarulhos_Anel_Viario',
  'codigo_externo': '57',
  'endereco': 'Av. Presidente Humberto de Alencar Castelo Branco, 3413, Vila Leonor, Guarulhos - SP',
  'bairro': 'Vila Leonor',
  'cidade': 'Guarulhos',
  'url_maps': 'https://maps.app.goo.gl/oAyxfBba8WRg8n6m9',
  'latitude': -23.472844,
  'longitude': -46.546539},
 {'nome': 'Nagumo_Guarulhos_Alvorada',
  'codigo_externo': '61',
  'endereco': 'Av. Santana do Mundaú, 1078, Cidade Parque Alvorada, Guarulhos - SP',
  'bairro': 'Cidade Parque Alvorada',
  'cidade': 'Guarulhos',
  'url_maps': 'https://maps.app.goo.gl/biE9kZ2TZFSmaJBN8',
  'latitude': -23.438029,
  'longitude': -46.422618}]


def upgrade():
    for nome, tipo in (("codigo_externo", sa.String(50)), ("endereco", sa.String(255)), ("cidade", sa.String(100)), ("bairro", sa.String(100)), ("latitude", sa.Float()), ("longitude", sa.Float()), ("url_maps", sa.String(2048))):
        op.add_column("lojas_externas", sa.Column(nome, tipo, nullable=True))
    tabela = sa.table("lojas_externas", sa.column("nome", sa.String), *[sa.column(n, sa.String) for n in ("codigo_externo", "endereco", "cidade", "bairro", "url_maps")], sa.column("latitude", sa.Float), sa.column("longitude", sa.Float))
    for filial in FILIAIS:
        op.execute(tabela.update().where(tabela.c.nome == filial["nome"]).values(**{k:v for k,v in filial.items() if k != "nome"}))
    for nome, tipo in (("residencia_latitude", sa.Float()), ("residencia_longitude", sa.Float()), ("residencia_endereco", sa.String(255))):
        op.add_column("usuarios", sa.Column(nome, tipo, nullable=True))
    op.create_table("listas_compras",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("usuario_id", sa.Integer, sa.ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False),
        sa.Column("nome", sa.String(120), nullable=False),
        sa.Column("loja_referencia_id", sa.Integer, sa.ForeignKey("lojas_externas.id", ondelete="SET NULL"), nullable=True),
        sa.Column("criado_em", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_listas_compras_usuario_id", "listas_compras", ["usuario_id"])
    op.create_table("listas_compras_itens",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("lista_id", sa.Integer, sa.ForeignKey("listas_compras.id", ondelete="CASCADE"), nullable=False),
        sa.Column("produto_id", sa.Integer, sa.ForeignKey("produtos.id"), nullable=False),
        sa.Column("quantidade", sa.Integer, nullable=False),
        sa.UniqueConstraint("lista_id", "produto_id", name="uk_lista_compras_produto"),
        sa.CheckConstraint("quantidade >= 1 AND quantidade <= 999", name="ck_lista_compras_quantidade"))
    op.create_index("ix_listas_compras_itens_lista_id", "listas_compras_itens", ["lista_id"])


def downgrade():
    op.drop_table("listas_compras_itens")
    op.drop_table("listas_compras")
    for nome in ("residencia_latitude", "residencia_longitude", "residencia_endereco"):
        op.drop_column("usuarios", nome)
    for nome in ("codigo_externo", "endereco", "cidade", "bairro", "latitude", "longitude", "url_maps"):
        op.drop_column("lojas_externas", nome)
