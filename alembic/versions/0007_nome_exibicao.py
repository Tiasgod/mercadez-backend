"""Nome publico de lojas, mantendo identidade usada pelo scraper."""
from alembic import op
import sqlalchemy as sa

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None

NOMES = {
    "Nagumo Poa": "Nagumo Poá",
    "Nagumo Poa_Kemel": "Nagumo Poá Kemel",
    "Nagumo Itaqua": "Nagumo Itaquaquecetuba",
    "Nagumo Suzano": "Nagumo Suzano",
    "Nagumo_Suzano_Dona_Benta": "Nagumo Dona Benta (Suzano)",
    "Nagumo_Mogi_Alto_Ipiranga": "Nagumo Alto Ipiranga (Mogi das Cruzes)",
    "Nagumo_Itaqua_Vila_Zeferina": "Nagumo Vila Zeferina (Itaquaquecetuba)",
    "Nagumo_Guarulhos_Merc_Bonsucesso": "Nagumo Guarulhos Mercado Bonsucesso",
    "Nagumo_Guarulhos_Bonsucesso": "Nagumo Guarulhos Bonsucesso",
    "Nagumo_Guarulhos_Cumbica": "Nagumo Guarulhos Cumbica",
    "Nagumo_Guarulhos_Shopping_Pimentas": "Nagumo Guarulhos Shopping Pimentas",
    "Nagumo_Guarulhos_Continental": "Nagumo Guarulhos Continental",
    "Nagumo_Guarulhos_Elenco": "Nagumo Guarulhos Elenco",
    "Nagumo_Guarulhos_Anel_Viario": "Nagumo Guarulhos Anel Viário",
    "Nagumo_Guarulhos_Alvorada": "Nagumo Guarulhos Alvorada",
}


def upgrade():
    op.add_column("lojas_externas", sa.Column("nome_exibicao", sa.String(150), nullable=True))
    tabela = sa.table("lojas_externas", sa.column("nome", sa.String), sa.column("nome_exibicao", sa.String))
    for interno, publico in NOMES.items():
        op.execute(tabela.update().where(tabela.c.nome == interno).values(nome_exibicao=publico))


def downgrade():
    op.drop_column("lojas_externas", "nome_exibicao")
