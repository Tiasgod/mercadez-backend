# Mercadez — backend para expansão mobile

Base: ZIP mercadez-backend-main(6), revisão 0007. Nova revisão 0008. O scraper V5.2, nomes internos, preços, IDs e rotas legadas permanecem intactos.

## Contrato HTTP

- GET /lojas: filiais externas ativas, id, nome público, código externo, endereço, bairro, cidade, latitude, longitude, urlMaps.
- GET /lojas/1: uma filial. GET /lojas/distancias (JWT): mesmos dados com distanciaKm calculada a partir da residência cadastrada. Distância em linha reta, não de condução. Sem coordenadas, retorna null. No mobile, combinar pelo lojaId, nunca pelo nome.
- GET /produtos?loja_id=1&limit=40&offset=0&ordem=recomendados; GET /produtos/buscar?q=arroz&loja_id=1; GET /produtos/sugestoes?q=ar&loja_id=1. Omitir loja_id para todos. Fixar ciclo durante paginação de recomendações (epoch UTC em segundos dividido por 1800, inteiro).
- GET /ofertas?limite=6&loja_id=1: ofertas reais em que a filial selecionada está entre as mais baratas; pode retornar menos resultados. Omitir filtro para todas. produtoId e lojaId identificam a melhor oferta, precos contém os concorrentes. Não confundir economia entre filiais com desconto histórico.
- GET /produtos/{id}/comparacao: respostas existentes acrescidas de lojaId, endereco, latitude, longitude, urlMaps. /comparacao e /ofertas também incluem metadados nas linhas de preço.
- GET /usuarios/me/localizacao (JWT): residência da própria conta. PUT com {"latitude":-23.5,"longitude":-46.3,"consentimento":true,"endereco":"opcional"}; DELETE remove os dados. Coordenadas de exemplo, não de um usuário real. Mobile deve solicitar autorização e converter endereço escolhido em coordenadas ou permitir marcar localização; não há geocodificação automática no backend. Nenhum rastreamento em segundo plano. Não expor endereço residencial em logs, analytics ou URLs de mapas.
- PUT /lojas/{id}/localizacao (JWT ADMIN): corrigir coordenadas e opcionalmente endereço da filial.

## Listas múltiplas (JWT do cliente)

A rota antiga /listas continua intacta. Novas rotas:

- POST /listas-compras: {"nome":"Compras do mês","lojaReferenciaId":1}. Referência opcional; quando escolhida, itens devem vir dessa filial.
- GET /listas-compras; GET /listas-compras/{id}; PUT /listas-compras/{id} com o mesmo corpo da criação; DELETE /listas-compras/{id}.
- POST /listas-compras/{id}/itens: {"produtoId":123,"quantidade":2}. Use o ID real retornado pelo catálogo. Repetir mesmo ID define quantidade, não incrementa. PUT /listas-compras/{id}/itens/{item_id}: {"quantidade":3}; DELETE no mesmo caminho remove item.
- GET /listas-compras/{id}/comparacao: todos os mercados ativos. Acrescentar ?loja_id=1&loja_id=2 para selecionar filiais. Cada mercado retorna itens, preços unitários e subtotais, completa, totalParcial, total (null se incompleta), distância opcional. melhorLojaId somente se houver lista completa. economia compara maior e menor total completo. Não tratar parcial como total. Limites: 50 listas por conta, 100 itens por lista, 999 unidades por item.
- Comparação usa nome completo normalizado, sem SKU/EAN na tabela produtos de produção; múltiplos candidatos em outra filial são ambíguos. Não substitui tamanhos/marcas por similares. Preço e presença no catálogo não garantem estoque físico. Valores monetários Decimal serializados como strings: converter com precisão decimal.

## Endereços e coordenadas

Os 15 códigos seguem o cadastro lojas_nagumo_regiao.json e o mapeamento atual do scraper. Endereços conferidos com https://institucional.nagumo.com.br/lojas.html e https://blog.nagumo.com.br/supermercado-em-guarulhos/. Coordenadas aproximadas obtidas dos destinos dos links “Como chegar” das páginas de cada filial em https://savelly.com.br/ (não são levantamento GPS independente). Revisar no mapa antes de uso definitivo, especialmente os pontos próximos de entradas e estacionamentos. A migração guarda as coordenadas e os endereços; links oficiais quando disponíveis. Distância em linha reta (Haversine).

## Instalação

Criar backup/branch de teste Neon antes do deploy. Copiar os arquivos do ZIP sobre a pasta do repositório local preservando .git e .env. Conferir git diff e git status. Com as dependências instaladas, executar `py -m compileall app alembic`, `py -m pytest -q`, `py -m alembic current`. Em uma branch de teste, executar `py -m alembic upgrade head`. Railway já executa a migração automaticamente no deploy. Não executar downgrade em produção (remove dados das novas listas e localização). Não usar push --force.

## Validação

Oito testes focados passaram em SQLite, com JWT real e um stub temporário de importação passlib (não incluído no ZIP, não utilizado para autenticar senhas). Compilação Python e geração SQL offline PostgreSQL da migração passaram. Suíte integral, PostgreSQL real, desempenho com 300 mil registros e integração Android ainda não validados. Não foi feito deploy nem acessado o Neon de produção.
