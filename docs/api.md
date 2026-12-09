# API HTTP — MercadoFácil

## Visão Geral

A API expõe em JSON os resultados consolidados do pipeline analítico do **MercadoFácil** (leitura apenas, sem mutação de estado). Os arquivos de entrada são carregados em memória na inicialização a partir de `--input`.

## Como Subir

Localmente:
`./run.sh api --input saida --port 8000`

Via Docker (porta padrão `8000`):
`MSYS_NO_PATHCONV=1 docker run --rm -p 8000:8000 -v "$(pwd -W)/saida:/saida" prova-bigdata /app/run.sh api --input /saida`

## Entradas

A API lê 4 arquivos do diretório em `--input`:
- `revenue_by_category.csv` (estágio `sql`)
- `top_categories.csv` (estágio `dw`)
- `dashboard_dataset.csv` (estágio `viz`)
- `pipeline_summary.json` (estágio `pipeline`)

## Contrato

`Content-Type: application/json; charset=utf-8`, chaves ordenadas, `revenue` e `pct_share` como string com 2 casas decimais, e `rank` como inteiro.

| Método | Caminho | Status | Resposta |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | `200` | `{"status": "ok"}` |
| `GET` | `/receita-por-categoria` | `200` | `[{"category": "...", "revenue": "0.00"}]` |
| `GET` | `/receita-por-categoria/{category}` | `200` / `404` | `{"category": "...", "revenue": "0.00"}` ou `{"erro": "..."}` |
| `GET` | `/top-categorias` | `200` | `[{"category": "...", "pct_share": "0.00", "rank": 1, "revenue": "0.00"}]` |
| `GET` | `/resumo` | `200` | Objeto JSON do `pipeline_summary.json` |
| `GET` | `<rota-inexistente>` | `404` | `{"erro": "Recurso nao encontrado"}` |
| `<outro>` | `<qualquer rota>` | `405` | `{"erro": "Metodo nao permitido"}` |

## Erros

- `404` categoria inexistente: `{"erro": "Categoria nao encontrada"}`
- `404` rota inexistente: `{"erro": "Recurso nao encontrado"}`
- `405` método não permitido: `{"erro": "Metodo nao permitido"}`

## Exemplos

- `GET /health` -> `200 OK` -> `{"status": "ok"}`
- `GET /receita-por-categoria` -> `200 OK` -> `[{"category": "eletronicos", "revenue": "679.58"}, {"category": "livros", "revenue": "885.52"}, {"category": "moda", "revenue": "251.16"}]`
- `GET /receita-por-categoria/livros` -> `200 OK` -> `{"category": "livros", "revenue": "885.52"}`
- `GET /receita-por-categoria/naoexiste` -> `404 Not Found` -> `{"erro": "Categoria nao encontrada"}`
- `GET /top-categorias` -> `200 OK` -> `[{"category": "livros", "pct_share": "48.76", "rank": 1, "revenue": "885.52"}, {"category": "eletronicos", "pct_share": "37.42", "rank": 2, "revenue": "679.58"}, {"category": "moda", "pct_share": "13.83", "rank": 3, "revenue": "251.16"}]`
- `GET /resumo` -> `200 OK` -> `{"categorias_ranqueadas": ["livros", "eletronicos", "moda"], "event_counts": {"add_to_cart": 14, "purchase": 6, "view": 40}, "ml_accuracy": 0.9444, "products_por_categoria": {"eletronicos": 4, "livros": 3, "moda": 3}, "sentiment_counts": {"neg": 10, "neu": 3, "pos": 2}, "top_category": "livros", "usuarios_com_receita": 6}`
- `GET /rota-inexistente` -> `404 Not Found` -> `{"erro": "Recurso nao encontrado"}`
- `POST /health` -> `405 Method Not Allowed` -> `{"erro": "Metodo nao permitido"}`

## Concorrência

A API usa `ThreadingHTTPServer`; veja os detalhes em `DECISOES.md`.

## Testes

Os testes ficam em `tests/test_api.py` e rodam com `pytest tests/test_api.py`.
