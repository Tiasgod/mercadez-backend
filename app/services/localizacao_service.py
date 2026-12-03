"""Metadados públicos de filiais e distância geográfica em linha reta."""
from math import asin, cos, radians, sin, sqrt
from urllib.parse import urlencode


def link_maps(loja):
    if loja.url_maps:
        return loja.url_maps
    if loja.latitude is not None and loja.longitude is not None:
        consulta = f'{loja.latitude},{loja.longitude}'
    elif loja.endereco:
        consulta = f'{loja.nome_publico}, {loja.endereco}, Brasil'
    else:
        return None
    return 'https://www.google.com/maps/search/?' + urlencode({'api': 1, 'query': consulta})


def dados_loja_produto(produto):
    if produto.afiliado is not None and produto.afiliado.ativo:
        return {'endereco': produto.afiliado.endereco}
    loja = produto.loja_externa
    if loja is None:
        return {}
    return dict(lojaId=loja.id, endereco=loja.endereco, latitude=loja.latitude,
                longitude=loja.longitude, urlMaps=link_maps(loja))


def distancia_km(lat1, lon1, lat2, lon2):
    if any(v is None for v in (lat1, lon1, lat2, lon2)):
        return None
    a, b = radians(lat1), radians(lat2)
    h = sin((b-a)/2)**2 + cos(a)*cos(b)*sin(radians(lon2-lon1)/2)**2
    return round(6371.0088 * 2 * asin(sqrt(max(0, min(1, h)))), 2)
