# Atualização do catálogo e nomes das filiais

Base: mercadez-backend-main(5).zip (30/11/2026). Não inclui alterações posteriores a esse ZIP. Nenhum arquivo do scraper foi modificado.

## Deploy

1. Faça backup ou crie uma branch no Neon. Confira a revisão com `py -m alembic current` no ambiente configurado para o banco correto. A nova revisão 0007 sucede 0006.
2. Copie os arquivos do ZIP para o repositório existente, mantendo `.git`, `.env` e configurações locais. Revise `git diff` antes do commit. Não use force push.
3. O railway.json já executa `alembic upgrade head` antes do Uvicorn. Não execute ALTER TABLE manualmente nem use stamp para pular a migração.
4. Confira GET /produtos?limit=10&com_imagem=true e GET /ofertas?limite=20.

```sql
SELECT id, nome AS nome_interno, nome_exibicao FROM lojas_externas ORDER BY id;
```

A migração adiciona somente uma coluna nullable em lojas_externas e preenche as 15 filiais pelo nome interno exato. IDs, nomes internos, preços e produtos permanecem intactos. Novas lojas sem nome_exibicao utilizam nome como fallback. Os filtros de pesquisa aceitam tanto nome antigo quanto nome público. As respostas existentes usam o mesmo campo mercado/loja, com o nome público. Interfaces que fazem comparação literal de nomes antigos precisarão ser ajustadas.

## Rotação

- GET /produtos mantém o formato original e usa ordem recomendados por padrão: faixa rotativa de IDs a cada 30 minutos; não usa ORDER BY RANDOM(). A ordem do afiliado permanece a original.
- GET /produtos?ordem=novidades prioriza IDs recentes; ordem=id recupera o comportamento antigo; menor e maior ordenam por preço. O parâmetro opcional ciclo é o timestamp Unix inteiro dividido por 1800; reutilize-o durante a paginação. Inserções e mudanças de disponibilidade ainda podem alterar a paginação, especialmente quando o maior ID cruza um múltiplo de mil. Reinicie offset quando mudar o ciclo.
- GET /ofertas mantém o esquema original: diferenças reais de preços entre pelo menos duas lojas ativas. Seleção a cada 30 minutos, aproximadamente 30% de candidatos recentes, 30% de maiores economias e 40% variados, com preferência por imagens. Não são descontos históricos. Agregação SQL em vez de carregar todo o catálogo no ORM; cache de candidatos por processo de até 5 minutos. Preços são relidos na consulta final. Mudanças recentes podem reduzir a quantidade retornada até a próxima atualização do cache.
- Sem alterações no scraper, sem endereços nesta entrega. Não há push/deploy realizado nem teste contra Neon real. A rotação no backend só é visível quando o cliente faz nova requisição; clientes com listas locais fixas podem exigir alterações.

## Testes

Três testes novos em tests/test_catalogo_rotativo.py (rotação/paginação, nomes/filtros, ofertas reais). Executados diretamente com SQLite em memória, sem o conftest, devido a dependências ausentes no ambiente de criação. Para executar a suíte completa em seu ambiente:

```powershell
py -m pip install -r requirements.txt
py -m pytest -q
```
