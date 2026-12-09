# Planejamento - Prova Big Data 2 Sem 2026

Matheus de Paula - RA 6325065

## Problema de negócio
A MercadoFacil tem milhões de eventos de navegação e compra, mas não sabe em que
parte do funil perde cliente, quais produtos e categorias dão mais receita e o
que o pessoal reclama nas reviews. Com esses dados dá pra decidir quais produtos
promover e quais precisam melhorar.

## Objetivos
1. Calcular a conversão (view, carrinho e compra) por produto e categoria nos 5 milhões de eventos, entregando na 2ª tabela gold (de escolha livre) e validando pela existência da tabela com as colunas de conversão calculadas.
2. Calcular a receita por categoria usando só os eventos de compra.
3. Calcular o sentimento de 100% das reviews por léxico (contagem de tokens positivos e negativos, com empate virando `neu`) e comparar com a nota.
4. Rodar os 11 estágios com um comando só (./run.sh) e gerar todos os arquivos de saída.
5. Deixar os dados gold consultáveis no Athena e os principais indicadores na API.

## Dados e fontes
| Arquivo | Formato | Campos | Amostra | Escala |
|---|---|---|---|---|
| events | JSONL / Parquet | event_id, user_id, product_id, event_type, price, ts | 60 linhas | 5 mi |
| features | Parquet | event_id, price, price_ratio, event_type_idx, user_bucket, converteu | 60 | 5 mi |
| products | JSON / Parquet | product_id, category, brand, price, title | 10 | 250.000 |
| reviews | JSONL | review_id, product_id, rating, text | 15 | 1.250.000 |
| titles | TXT | título do produto | 10 | 250.000 |

Tudo é gerado pelo gerar_dados.py (com a mesma seed saem os mesmos dados). São 50 usuários e 1 evento por minuto a partir de 01/01/2024.

## Ferramentas de Big Data
| Ferramenta | Por quê |
|---|---|
| Docker | O run.sh tem que rodar igual na correção (Python 3.10 + JDK 17 pro Spark) |
| Spark | Na amostra de 60 linhas com 7.730 bytes (~130 bytes/evento), 5 mi de eventos dão ~650 MB e o cenário de 1 TB por base do nuvem.md passa de bilhões de registros. Por isso o Spark, que divide o trabalho entre partições e executores |
| Parquet | Os eventos já vêm em Parquet e dá pra ler só as colunas que precisa (price, event_type), fica bem mais rápido |
| RDD | Usa API de baixo nível do Spark pra ter controle explícito de partições e transformações no estágio exigido |
| SQL / DataFrame | Usa API estruturada do Spark pra filtros, joins e agregações em tabela no estágio exigido |
| Streaming (PySpark) | O README deixa livre e o `pyspark` já tá no `requirements.txt`, então uso ele em vez de instalar outra ferramenta |
| scikit-learn (`DecisionTreeClassifier`) | Usa `price`, `price_ratio` e `user_bucket` do `features.parquet` (exatamente nessa ordem e sem `event_type_idx`, conforme o README) pra prever `converteu`, já que o `scikit-learn` tá no `requirements.txt` |
| Léxico de sentimento (`nlp`) | Conta palavras positivas e negativas do `README` em `reviews.jsonl` (`pos`, `neg` ou `neu`), sem treinar modelo de ML |
| MapReduce (`wordcount`) | Segue o paradigma clássico do Hadoop em duas fases (**Map** e **Reduce**) nos títulos de `titles.txt` pra deixar as etapas explícitas no código |
| NoSQL (modelo documento) | Os produtos já vêm em JSON (`products.json`), então modelar como documento encaixa direto na estrutura e facilita contar por categoria |
| API (`http.server` / stdlib) | O README pede serviço HTTP local lendo os arquivos na subida, e usar a biblioteca padrão do Python evita adicionar dependência nova fora do `requirements.txt` |
| S3 | Guarda raw, silver e gold separados e não tem limite de tamanho |
| Glue | Roda o mesmo código Spark na AWS sem eu precisar manter cluster |
| Crawler + Athena | Transforma os arquivos gold em tabelas pra consultar receita e conversão em SQL |
| Terraform | A sessão do lab expira, então com a infra em código dá pra recriar tudo rápido |

## Arquitetura
![Arquitetura](img/arquitetura.png)

Dividi o desenho em duas partes, local (Docker) e AWS. No local a amostra passa
pelo run.sh, que roda os 11 estágios e gera as saídas que a API usa. Na AWS os
dados entram no S3 raw, o Glue limpa (silver) e agrega (gold), o Crawler cataloga
e o Athena consulta. Usei raw, silver e gold pra não perder o dado original e
conseguir refazer a limpeza se der algum problema. Os dados do S3 vêm via
`upload` de `gerar_dados.py --modo escala` para `S3 raw`, testo o `Glue job (teste local)`
com entrada/saída em disco antes da AWS pra validar silver/gold sem gastar lab à toa,
e quem consome no fim é `Usuário / analista` pela `API` e pelo `Athena (SQL)`.

## Riscos
| Risco | Se acontecer |
|---|---|
| CRLF quebrar o run.sh | Clonei com autocrlf=input e deixei o VS Code em LF |
| Sessão do lab AWS expirar | Deixo o Terraform validado antes, recrio tudo, rodo primeiro com `--volume` pequeno e depois completo, e faço `terraform destroy` ao fim de cada sessão |
| Faltar memória com 5 mi de eventos | Uso Spark + Parquet e testo antes com a amostra |
| Preço nulo, negativo ou diferente entre events e products | Valido e filtro na silver (mandando inválidos para `quarentena/` com motivo e registrando em `aws-lab/REGRAS_SILVER.md`) |
| Review vazia ou nota fora de 1 a 5 | Filtro na silver |

## Cronograma
| Fase / Bloco | O quê | Estimativa / Prazo |
|---|---|---|
| 07/12 | Setup + planejamento | Feito em 07/12 |
| Sessão 1 | Ambiente Docker, estrutura do projeto e `./run.sh` base | 2 a 3 h |
| Sessão 2 | Camada raw/silver, validações (`quarentena/`, `REGRAS_SILVER.md`) e parte dos estágios no `./run.sh` | 2 a 3 h |
| Sessão 3 | Estágios RDD, SQL/DataFrame, streaming e `wordcount` (MapReduce) | 2 a 3 h |
| Sessão 4 | Estágio `nlp` (léxico) e estágio `ml` (`DecisionTreeClassifier` para `converteu`) | 2 a 3 h |
| Sessão 5 | Estágio `nosql`, camada gold, `./run.sh` completo e API local | 2 a 3 h |
| Sessão 6 | Rodar `aws-lab/job/` localmente (disco), Terraform (3 h) e AWS: S3, Glue (`--volume` pequeno depois completo), Crawler, Athena e `terraform destroy` ao fim da sessão (4 h) | 7 a 9 h |
| Sessão 7 | Testes, evidências, `docs/` e revisão final | 3 a 4 h |
| Entrega (PR) | Abertura e conferência do PR de entrega | Até o prazo oficial (09/12) |
## O que mudou

- **Camada silver e regras de negócio:** a regra foi removida da camada `silver` porque o schema da base `events` não traz coluna de preço para cruzar com `products.json`, mantendo apenas a validação de preços nulos ou negativos em produtos, além da consolidação das saídas por categoria (`revenue_by_category.csv`, `top_categories.csv`, `dashboard_dataset.csv` e `pipeline_summary.json`).
- **Execução reprodutível com volume montado:** geração persistida dos artefatos em `saida/` via Docker (`-v "$(pwd -W)/saida:/saida"`), evitando perda de arquivos em containers `--rm` com `--network none` nos estágios analíticos.
- **Visualização (`docs/visualizacao.md` e `scripts/graficos.py`):** gráficos gerados no Python local (`matplotlib` e `pandas`) em `docs/img/` (`receita_por_categoria.png` e `participacao_receita.png`), com perguntas distintas (receita absoluta em `R$` na amostra e concentração percentual nas maiores categorias) e ressalva explícita de escopo amostral.
- **API HTTP (`docs/api.md`):** documentação e validação dos endpoints (`GET /health`, `GET /receita-por-categoria`, `GET /receita-por-categoria/{category}`, `GET /top-categorias`, `GET /resumo`, `404` e `405`) servindo os dados de `saida/`.
