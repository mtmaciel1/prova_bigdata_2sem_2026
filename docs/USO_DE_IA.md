# Relatório de Uso de IA

Aluno: Matheus de Paula
RA: 6325065

---

## Entrada 1

- **Data:** 07/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), modelo Claude Opus 5.5
- **Etapa:** Leitura do enunciado e planejamento
- **Pergunta literal:**
  "vamos fazer a prova do segundo bimestre agora, do mesmo jeito que fizemos a ultima. Vou te mandar o readme e me diga o que fazer e eu faco a parte exigida pelo professor para nao me perder"
- **Resumo da resposta:** A IA organizou o trabalho em 8 fases (setup, planejamento,
  Dockerfile/run.sh, estágios do mais fácil ao mais difícil, Terraform local,
  execução na AWS, documentação e entrega). Também alertou sobre o problema de
  quebra de linha CRLF no Windows, que poderia quebrar o run.sh dentro do container Linux.
- **O que aproveitei:** A ordem das fases, a priorização dos estágios mais fáceis
  e o clone com `core.autocrlf=input`.
- **O que descartei:** O uso do WSL para comandos Git; usei o Git Bash.
- **Como validei:** Conferi a ordem das fases com os critérios de nota do README
  e verifiquei a configuração com `git config core.autocrlf` (resultado: input).

- **Registro da conversa:**
  - ![Pergunta inicial](ia/2026-12-07_planejamento_01_pergunta.webp)
  - ![Plano em fases](ia/2026-12-07_planejamento_02_fases.webp)
  - ![Alerta sobre CRLF](ia/2026-12-07_planejamento_03_crlf.webp)

---

## Entrada 2

- **Data:** 07/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Planejamento
- **Pergunta literal:** o planejamento seria esse?
- **Resumo da resposta:** A IA orientou como levantar e organizar os dados e informações para compor o planejamento, deixando a estrutura do documento sob minha condução.
- **O que aproveitei:** As orientações sobre como extrair e resumir os dados.
- **O que descartei:** nada
- **Como validei:** Estruturei o planejamento por conta própria e conferi os números com `wc -l`, `grep` e o `gerar_dados.py`.

---

## Entrada 3

- **Data:** 07/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Planejamento
- **Pergunta literal:** Rodei os comandos. O --help deu erro porque o python do Windows não tem pandas, então olhei os valores direto no gerar_dados.py. Resultado:

- events.jsonl: 60 linhas (40 view, 14 add_to_cart, 6 purchase). Campos: event_id, user_id, product_id, event_type, price, ts
- reviews.jsonl: 15 linhas. Campos: review_id, product_id, rating, text
- titles.txt: 10 linhas
- products.json: 10 produtos. Campos: product_id, category, brand, price, title
- features.parquet: event_id, price, price_ratio, event_type_idx, user_bucket, converteu
- escala: 5.000.000 eventos (--volume), 50 usuários, 1 evento por minuto a partir de 01/01/2024

Me ajuda a montar o docs/planejamento.md com as 7 seções? Quero tudo informal e o mais resumido possível. E me diz o que é obrigatório pelo README pra eu não perder ponto.
- **Resumo da resposta:** Se recusou a escrever o documento. Passou o que o README exige e um teste rápido por seção. Avisou que não ia validar a contagem por event_type porque é resultado esperado de um estágio.
- **O que aproveitei:** O roteiro e os testes por seção.
- **O que descartei:** A contagem por event_type que eu tinha colocado no planejamento.
- **Como validei:** Passei cada seção pelo teste que ele deu.

---

## Entrada 4

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Planejamento (revisão)
- **Pergunta literal:** "eu atualizei o planejamento, pode conferir para mim e me dizer o que deve ser ajustado ou onde devo prosseguir?"
- **Resumo da resposta:** Validou os volumes da escala e o desenho inicial, mas apontou erro na confusão entre ML (`DecisionTreeClassifier`) e sentimento (`nlp`), além de tabela de cronograma quebrada e ausência de `wordcount`, `nosql` e detalhes na arquitetura.
- **O que aproveitei:** Corrigi a linha do `scikit-learn` (prevendo `converteu` com `price`, `price_ratio` e `user_bucket`), separei o cálculo de sentimento por léxico (`nlp`), adicionei `wordcount` (MapReduce) e `nosql` (documento), completei o cronograma com 3 colunas e horas e detalhei o fluxo na arquitetura.
- **O que descartei:** Nada.
- **Como validei:** Reli as seções `ml`, `nlp`, `wordcount`, `nosql`, `api` e `aws-lab/job/` no `README.md` e conferi o preview da tabela no VS Code.
- **Registro da conversa:**
  - ![Revisão do planejamento sobre ML, NLP e cronograma](ia/2026-12-08_planejamento_05_revisao_tutor.webp)

---

## Entrada 5

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Planejamento (revisão do desenho)
- **Pergunta literal:** "atualizei o desenho de arquitetura, confira por favor"
- **Resumo da resposta:** Confirmou que o desenho de arquitetura estava completo, com os 4 formatos (`JSONL, JSON, Parquet, TXT`) na caixa `data/amostra`, camadas `raw -> silver -> gold`, áreas LOCAL/AWS, API e `.excalidraw` sincronizado com o `.png`.
- **O que aproveitei:** Mantive o desenho finalizado (`arquitetura.excalidraw` e `arquitetura.png`) e segui para fechar os ajustes finais de texto no `planejamento.md`.
- **O que descartei:** Nada.
- **Como validei:** Conferi visualmente o `.png` exportado e o `.excalidraw` atualizado contra a checklist do `README.md`.
- **Registro da conversa:**
  - ![Conferência do desenho de arquitetura atualizado](ia/2026-12-08_planejamento_06_desenho.webp)

---

## Entrada 6

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Planejamento (revisão final)
- **Pergunta literal:** "Atualizei e salvei o planejamento.md com todos os ajustes: ml prevendo converteu, nlp por léxico, cronograma com as 3 colunas e horas, wordcount e nosql na tabela de ferramentas, frase da arquitetura sobre upload, job local e consumo. Pode reler o arquivo e me dizer se já dá pra fazer o commit?"
- **Resumo da resposta:** Confirmou que todos os ajustes exigidos estavam aplicados no `planejamento.md` (incluindo `--volume` pequeno, `terraform destroy` por sessão e `quarentena/` nos riscos) e liberou o commit.
- **O que aproveitei:** Finalizei a revisão do `planejamento.md` e prossegui para atualizar o `USO_DE_IA.md` e preparar o commit.
- **O que descartei:** Nada.
- **Como validei:** Conferi o arquivo `docs/planejamento.md` salvo no preview do VS Code e verifiquei os arquivos alterados antes do commit.
- **Registro da conversa:**
  - ![Revisão final do planejamento liberando o commit](ia/2026-12-08_planejamento_07_revisao_final.webp)

---

## Entrada 7

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Ambiente de execução (Dockerfile e run.sh)
- **Pergunta literal:**
  "Criei o Dockerfile e o run.sh. Rodei o build e os testes e tudo passou. Pode revisar o Dockerfile e o run.sh antes de eu atualizar o DECISOES.md?"
- **Resumo da resposta:** Validou a imagem base `bookworm`, JDK 17, `JAVA_HOME`, ordem do `COPY requirements.txt`, `set -euo pipefail` e modo `100755` do `run.sh`. Apontou a falta de `.dockerignore`, a necessidade de resolver caminhos relativos no `run.sh` antes de trocar de pasta e a limitação de arquitetura do `JAVA_HOME` (`-amd64`).
- **O que aproveitei:** Criação do `.dockerignore`, conversão de `--input` e `--output` para caminhos absolutos usando `CALL_DIR` e registro da limitação do `-amd64` no `DECISOES.md`.
- **O que descartei:** Nada.
- **Como validei:** Refiz o build da imagem e conferi o comportamento de caminhos relativos a partir de outro diretório.
- **Registro da conversa:**
  - ![Revisão do Dockerfile e do run.sh](ia/2026-12-08_ambiente_08_revisao_docker.webp)

---

## Entrada 8

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Ambiente de execução (.dockerignore e Git Bash)
- **Pergunta literal:**
  "fiz o .dockerignore e mexi no run.sh pra tentar resolver os caminhos e validar a porta, mas o docker build deu certo e na hora de testar no git bash o caminho virou C:/... e deu erro 125 e 127. pode olhar o que fiz e me falar como arrumar isso no git bash?"
- **Resumo da resposta:** Explicou que o Git Bash (MSYS) converte argumentos iniciados com `/` para caminhos do Windows (causando códigos 125 e 127), recomendou `MSYS_NO_PATHCONV=1` ou rodar no WSL, e apontou dois problemas no `.dockerignore`: a exclusão de `data/` (removendo a amostra do container) e falta de `**/` para padrões em subpastas.
- **O que aproveitei:** Remoção de `data/` do `.dockerignore` (mantendo `aws-lab/data/`), adição de `**/` nos padrões e execução do teste no container com `MSYS_NO_PATHCONV=1`.
- **O que descartei:** Nada.
- **Como validei:** Rodei o build e executei `MSYS_NO_PATHCONV=1 docker run --rm --network none -w /tmp prova-bigdata /app/run.sh wordcount --input /app/data/amostra/titles.txt --output /tmp/x.csv`.
- **Registro da conversa:**
  - ![Erro 125/127 do Git Bash e ajustes no .dockerignore](ia/2026-12-08_ambiente_09_gitbash.webp)

---

## Entrada 9

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Ambiente de execução (validação final)
- **Pergunta literal:**
  "arrumei o .dockerignore tirando data/ e colocando / nas pastas e arquivos de estado e env, adicionei o Dockerfile no git e rodei o build e o teste com MSYS_NO_PATHCONV=1. saiu com codigo diferente de 0 e a mensagem de nao implementado ainda. pode conferir se ta tudo certo?"
- **Resumo da resposta:** Confirmou que `.dockerignore`, `run.sh` (modo `100755` e caminhos relativos resolvidos a partir de `/tmp`) e `Dockerfile` estão corretos, sugerindo opcionalmente proteger também `**/.aws/`, `**/*.tfvars`, `**/credentials` e `**/*.pem` no `.dockerignore`.
- **O que aproveitei:** Inclusão das proteções extras no `.dockerignore` e atualização de `docs/DECISOES.md` e `docs/USO_DE_IA.md` antes do commit.
- **O que descartei:** Nada.
- **Como validei:** Conferi `git status` e as entradas preenchidas em `docs/DECISOES.md` e `docs/USO_DE_IA.md`.
- **Registro da conversa:**
  - ![Validação final do ambiente](ia/2026-12-08_ambiente_10_validacao.webp)

---

## Entrada 10

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Estágio wordcount (revisão)
- **Pergunta literal:**
  "fiz o wordcount em src/wordcount.py com as etapas separadas, liguei no run.sh e rodei no container. deu codigo 0 e a saida veio assim: ..."
- **Resumo da resposta:** Aprovou a separação das fases do MapReduce, o formato CSV com `\n` e a ordenação, apontando melhorias para caminhos sem pasta pai, import tardio no `cli.py`, separação da ordenação final, type hints/comentários e `rstrip` redundante, além de pedir teste em `tests/`, entrada no `DECISOES.md` e registro no `USO_DE_IA.md`.
- **O que aproveitei:** Criei o teste em `tests/test_wordcount.py` e registrei a decisão do `wordcount` em `docs/DECISOES.md` e `docs/USO_DE_IA.md`.
- **O que descartei:** Ajustes não obrigatórios para o funcionamento imediato do estágio nesta etapa.
- **Como validei:** Executei o teste unitário com `pytest` e conferi a saída e o formato do CSV gerado.
- **Registro da conversa:**
  - ![Revisão do estágio wordcount](ia/2026-12-08_wordcount_11_revisao.webp)

---

## Entrada 11

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Estágio NLP (revisão e fechamento)
- **Pergunta literal:**
  "fiz o wordcount no DECISOES.md, criei o src/nlp.py com as listas do README, liguei no src/cli.py e fiz o teste em tests/test_nlp.py. na hora de rodar o teste falhou nos empates e deu pos em vez de neu, acho que errei a condicao ali. pode revisar o que fiz e me falar o que arrumar antes de eu preencher a parte do nlp no DECISOES.md e no USO_DE_IA.md?"
- **Resumo da resposta:** Apontou duas causas da falha no teste: na `classify_sentiment`, havia apenas dois retornos e a condição jogava empate (inclusive 0 a 0) em `pos` em vez de `neu`; e no `tests/test_nlp.py`, a frase `"sem palavras da lista aqui"` tem 5 tokens e não 4 como estava no valor esperado. Também orientou registrar no `DECISOES.md` a premissa de tamanho fixo na ordenação de `review_id`.
- **O que aproveitei:** Corrigi a `classify_sentiment` para retornar `pos`, `neg` e `neu`, ajustei o esperado de tokens para `5` no `tests/test_nlp.py` e documentei a entrada do `nlp` com a premissa de ordenação do `review_id` no `docs/DECISOES.md`.
- **O que descartei:** Nada.
- **Como validei:** Refiz o `docker build`, executei `pytest` no container e rodei o estágio `nlp` em `data/amostra/reviews.jsonl` com código de saída 0.
- **Registro da conversa:**
  - ![Revisão do estágio nlp (empate e teste)](ia/2026-12-08_nlp_12_revisao.webp)

---

## Entrada 12

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Estágio ML e organização do DECISOES.md
- **Pergunta literal:**
  "fiz o estagio ml em src/ml.py lendo features.parquet com pandas/pyarrow, usando train_test_split e DecisionTreeClassifier, liguei no cli.py, preenchi o ML no DECISOES.md e fiz o teste em tests/test_ml.py. rodei no container e saiu o JSON com accuracy. pode revisar?"
- **Resumo da resposta:** Apontou que o `DecisionTreeClassifier` na linha 28 do `src/ml.py` não usava o parâmetro exigido pelo `README.md`, que o teste verificava apenas formato e reprodutibilidade sem validar a configuração do modelo, e que o `docs/DECISOES.md` estava com título duplicado de `ML`, linha de template sobrando e a entrada de `NLP` vazia. Também recomendou ajustar as seções de alternativas e limitações de `ML`.
- **O que aproveitei:** Ajustei o `DecisionTreeClassifier(random_state=42)` no `src/ml.py`, separei `create_model()` para testar o parâmetro no `tests/test_ml.py`, reorganizei as seções `NLP` e `ML` no `docs/DECISOES.md` e revisei os textos de alternativas e limitações.
- **O que descartei:** Nada.
- **Como validei:** Refiz o `docker build`, executei os testes com `pytest` no container e rodei o estágio `ml` em `data/amostra/features.parquet`.
- **Registro da conversa:**
  - ![Revisão do estágio ml (random_state e DECISOES)](ia/2026-12-08_ml_13_revisao.webp)

---

## Entrada 13

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Estágio NoSQL (revisão e fechamento)
- **Pergunta literal:**
  "fiz o estagio nosql em src/nosql.py com DocumentCollection, parse_catalog e format_catalog, liguei no cli.py, preenchi o NoSQL no DECISOES.md e fiz o teste com hypothesis em tests/test_nosql.py. rodei o build, o pytest e o estagio na amostra e saiu codigo 0. pode revisar?"
- **Resumo da resposta:** Apontou que `parse_catalog` mantinha a ordem das chaves da entrada em vez de ordenar por `FIELD_ORDER`, que o teste com `hypothesis` não testava chaves fora de ordem nem inspecionava `first_parse`, que a escala no `DECISOES.md` deveria ser 250.000 produtos (e não 10 mil), que o template tinha `## NoSQL` duplicado e que era preciso explicitar a decisão sobre `product_id` repetido e campos extras.
- **O que aproveitei:** Ajustei `parse_catalog` para ordenar pelos 5 campos oficiais (mantendo campos extras após eles), atualizei `tests/test_nosql.py` com `st.permutations` e verificação em `first_parse`, corrigi para 250.000 produtos e removi a duplicidade no `docs/DECISOES.md`.
- **O que descartei:** Nada.
- **Como validei:** Refiz o `docker build`, rodei `pytest` no container e executei o estágio `nosql` em `data/amostra/products.json`.
- **Registro da conversa:**
  - ![Revisão do estágio NoSQL](ia/2026-12-08_nosql_14_revisao.webp)

---

## Entrada 14

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Estágio RDD (revisão e fechamento)
- **Pergunta literal:**
  "fiz o estagio rdd em src/rdd.py com SparkContext em local, liguei no cli.py, preenchi o RDD no DECISOES.md e fiz o teste em tests/test_rdd.py. rodei no container: o estagio na amostra deu codigo 0 e gerou o CSV, mas no pytest falhou o teste do rdd porque veio 10,8.30 antes de 2,10.01. pode revisar?"
- **Resumo da resposta:** Apontou que a chave de ordenação convertia `user_id` de volta para `str` (fazendo `"10"` vir antes de `"2"`), recomendou mover a ordenação numérica para dentro do RDD (`sortBy`) convertendo `user_id` para `int` já nos pares, pediu para rodar um comando com `Decimal(10.005)` para verificar como o valor fica guardado em memória e alertou para registrar o limite do `collect()` (50 usuários) no `DECISOES.md`.
- **O que aproveitei:** Converti `user_id` para `int` na formação dos pares, movi a ordenação para `.sortBy(...)` no RDD, conferi `Decimal(10.005)` no container para manter o esperado `"10.01"` no `tests/test_rdd.py` e documentei o valor exato e o limite de escala do `collect()` no `docs/DECISOES.md`.
- **O que descartei:** Nada.
- **Como validei:** Rodei o comando Python com `Decimal(10.005)` no container, refiz o `docker build`, executei `pytest` no container (6 passed) e rodei o estágio `rdd` em `data/amostra/events.jsonl`.
- **Registro da conversa:**
  - ![Revisão do estágio RDD](ia/2026-12-08_rdd_14_revisao.webp)
  - ![Correção do arredondamento de 10.005](ia/2026-12-08_rdd_14_revisao_2.webp)

---

## Entrada 15

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Estágio SQL (revisão e fechamento)
- **Pergunta literal:**
  "fiz o estagio sql em src/sql.py usando SparkSession e spark.sql usando INNER JOIN e aliases, liguei no cli.py, preenchi o SQL no DECISOES.md e fiz os testes em tests/test_sql.py. rodei o build e o pytest no container: 7 passaram, mas falhou test_sql_join_filtro_preco_evento_e_ordenacao e o ./run.sh sql saiu com codigo 1 dando AttributeError: 'Builder' object has no attribute 'sparkContext' na linha 12 do src/sql.py. pode me orientar antes de eu mexer?"
- **Resumo da resposta:** Explicou que `SparkSession.builder` não possui método `.sparkContext(sc)`, orientou instanciar `SparkSession(sc)` diretamente a partir do `SparkContext` já criado e pediu para decidir e registrar no `DECISOES.md` a manutenção ou remoção de `AND p.category IS NOT NULL`.
- **O que aproveitei:** Alterei `get_spark_session` para usar `SparkSession(sc)`, decidi manter `AND p.category IS NOT NULL` para não emitir categoria nula e registrei essa regra no `docs/DECISOES.md`.
- **O que descartei:** Nada.
- **Como validei:** Refiz o `docker build`, rodei `pytest` no container (8 passed) e executei o estágio `sql` em `data/amostra`.
- **Registro da conversa:**
  - ![Erro do Builder e orientação](ia/2026-12-08_sql_15_revisao.webp)
  - ![Fechamento do estágio sql](ia/2026-12-08_sql_15_revisao_2.webp)

---

## Entrada 16

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Estágio DW (revisão e fechamento)
- **Pergunta literal:**
  "fiz o estagio dw em src/dw.py convertendo revenue para float antes de ordenar, com desempate por category crescente e rank distinto (1..N), liguei no cli.py e fiz os testes em tests/test_dw.py. rodei o build, o pytest e o estagio na saida do sql: passaram os 11 testes, saiu codigo 0 e gerou o top_categories.csv (livros,885.52,1, eletronicos,679.58,2, moda,251.16,3). pode revisar?"
- **Resumo da resposta:** Validou a lógica do `dw` (conversão numérica, desempate com `ascending=[False, True]`, ordenação estável com `kind="mergesort"`, corte com `head(5)`, `f"{x:.2f}"` e tratamento de cabeçalho/arquivo vazio), pediu para substituir os valores copiados da amostra no segundo teste por valores inventados, tratar categorias vazias (`NaN` -> `"nan"`), justificar o `.str.strip()`, e preencher `## DW` no `DECISOES.md` (comparando com `ROW_NUMBER()` vs `RANK()` e Python puro) e o `USO_DE_IA.md`.
- **O que aproveitei:** Troquei o segundo teste de `tests/test_dw.py` para valores inventados, adicionei filtro contra categoria nula/vazia em `src/dw.py`, preenchi `## DW` no `docs/DECISOES.md` e registrei esta entrada no `docs/USO_DE_IA.md`.
- **O que descartei:** Nada.
- **Como validei:** Refiz o `docker build`, rodei `pytest` no container e executei o estágio `dw` sobre a saída do `sql`.
- **Registro da conversa:**
  ![Revisão do estágio dw](ia/2026-12-08_dw_16_revisao.webp)

---

## Entrada 17

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Estágio VIZ (revisão e fechamento)
- **Pergunta literal:**
  "fiz o estagio viz no src/viz.py com pct_share, rank inteiro e caso de soma zero, liguei no cli.py e fiz os testes no test_viz.py. rodei no docker: passaram os 13 testes, deu codigo 0 e gerou o dashboard_dataset.csv com livros, eletronicos e moda. pode dar uma olhada?"
- **Resumo da resposta:** Validou o cálculo de `pct_share` sobre a soma do arquivo de entrada, a não-forçagem para `100.00`, o `rank` inteiro, o tratamento de soma zero (`0.00`), a ordenação estável com `mergesort` e a validação de cabeçalho; orientou preencher `## visualização` no `DECISOES.md`, registrar a revisão no `USO_DE_IA.md`, opcionalmente adicionar um teste de cabeçalho inválido e anotar que os gráficos PNG de `docs/visualizacao.md` devem ser gerados fora do container para não alterar o `requirements.txt`.
- **O que aproveitei:** Adicionei o teste de cabeçalho inválido em `tests/test_viz.py`, preenchi `## visualização` no `docs/DECISOES.md` e registrei esta entrada no `docs/USO_DE_IA.md`.
- **O que descartei:** Nada.
- **Como validei:** Refiz o `docker build`, rodei `pytest` no container e executei o pipeline encadeado `sql` -> `dw` -> `viz` em `data/amostra`.
- **Registro da conversa:**
  ![Revisão do estágio viz](ia/2026-12-08_viz_17_revisao.webp)

---

## Entrada 18

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Estágio STREAM (depuração de Output Mode e fechamento)
- **Pergunta literal:**
  "bati num erro no stream: deu AnalysisException falando que Append output mode nao funciona em agregacao de streaming sem watermark, e o codigo saiu 1. como resolvo isso no outputMode?"
- **Resumo da resposta:** Explicou por que `append` falha em agregação sem watermark (as contagens podem mudar a cada micro-lote), comparou `complete` e `update` na tabela de Output Modes e compatibilidade com sinks do Structured Streaming 3.5 e orientou escolher `complete` (que reemite a tabela inteira acumulada e é compatível com o sink `memory`) e registrar a justificativa no `DECISOES.md`.
- **O que aproveitei:** Alterei o `outputMode` para `"complete"` em `src/stream.py`, atualizei `## stream` no `docs/DECISOES.md` comparando `complete`, `update` e `append` e a compatibilidade com o sink `memory`, e registrei esta entrada no `docs/USO_DE_IA.md`.
- **O que descartei:** Nada.
- **Como validei:** Refiz o `docker build`, rodei `pytest` no container e executei o estágio `stream` duas vezes seguidas em `data/amostra/events.jsonl` para verificar o resultado e o comportamento do checkpoint.
- **Registro da conversa:**
  ![Erro do append e escolha do outputMode](ia/2026-12-08_stream_18_revisao.webp)

---

## Entrada 19

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Estágio PIPELINE (implementação, depuração, testes e revisão final)
- **Pergunta literal:** *Ver prints anexos da conversa.*
- **Resumo da resposta:** Apontou o bug que zerava `sentiment_counts` (leitor procurava coluna `count`/JSON em vez de contar linha a linha a coluna `sentiment` do CSV do `nlp`) e o uso de formatos extras inexistentes nos leitores; indicou usar `--modo amostra --seed ... --saida ... --volume ...` e `capture_output=True` no `subprocess` do teste com `gerar_dados.py`; identificou que `src/pipeline.py` havia sido sobrescrito com código de teste (recuperável via Timeline do VS Code) e que `.build.swp` devia ser removido; e aprovou o commit (`328c96d`), pedindo apenas o preenchimento de `## pipeline integrado` no `DECISOES.md`.
- **O que aproveitei:** Contagem linha a linha de `sentiment_counts` com as três chaves sempre presentes, simplificação dos leitores, validação inicial completa dos arquivos, argumentos corretos do `gerar_dados.py` no teste real, recuperação do `src/pipeline.py`, remoção do `.build.swp` e documentação das decisões em `DECISOES.md`.
- **O que descartei:** Nada.
- **Como validei:** Rodei `docker build`, `pytest` no container e `./run.sh pipeline` na amostra, fiz o commit (`328c96d`) e registrei a revisão final.
- **Registro da conversa:**
  ![Bug do sentiment_counts e leitores no pipeline](ia/2026-12-08_pipeline_19_sentiment.webp)
  ![Argumentos do gerar_dados.py e capture_output no teste](ia/2026-12-08_pipeline_19_gerador.webp)
  ![ImportError e recuperacao do src/pipeline.py via Timeline](ia/2026-12-08_pipeline_19_importerror.webp)
  ![Revisao final do pipeline e pendencia no DECISOES.md](ia/2026-12-08_pipeline_19_revisao_final.webp)
---

## Entrada 20

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Estágio API (implementação inicial e revisão face ao contrato do README)
- **Pergunta literal:** fiz o estagio api no src/api.py com ThreadingHTTPServer e BaseHTTPRequestHandler, lendo os arquivos no inicio e validando tudo, tratando rotas, unquote, 404/405 em json, sort_keys, tipos certos e sem pyspark. botei exec no run.sh, liguei no cli.py, fiz os testes em tests/test_api.py e rodei no docker: passaram os 20 testes.
- **Resumo da resposta:** Validou a base da API (`ThreadingHTTPServer`, `BaseHTTPRequestHandler`, leitura e validação dos ficheiros na inicialização, `unquote`, `404`/`405` em JSON, `exec` no `run.sh` e ausência de PySpark), mas apontou que `GET /top-categorias` não existia (os dados estavam em `/dashboard` embrulhados em `{"itens": ...}` e sem ordenação por `rank`), `GET /receita-por-categoria` devolvia `{"categorias": ...}` em vez de lista ordenada por `category`, e havia rotas a mais (`/categorias` e `/dashboard`) fora do contrato
- **O que aproveitei:** Estrutura concorrente com `ThreadingHTTPServer`, validação dos ficheiros de entrada, `exec` no `run.sh` e correção das rotas, formatos e ordenações exigidos pelo README
- **O que descartei:** Manter as rotas extras `/categorias` e `/dashboard` e o formato embrulhado em objeto nesses dois endpoints
- **Como validei:** Corrigi os endpoints e os testes, executei o `pytest` no contentor e testei os endpoints com `curl`
- **Registro da conversa:**
  ![Revisão da API e diferenças face ao contrato do README](ia/2026-12-08_api_20_revisao.webp)
---

## Entrada 21

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Job Silver / Gold (`aws-lab/job/etl_silver_gold.py`) e teste com lote sujo
- **Pergunta literal:**
  "rodei o script via spark-submit --master "local[*]" no container montando aws-lab e apontando pros arquivos em aws-lab/data/pequeno. bateu 1000 eventos (1000 silver, 0 quarentena) e 50 produtos (50 silver, 0 quarentena), e gerou as duas tabelas na gold (receita_por_categoria e conversao_produto_categoria). ve o que precisa ajustar antes de eu testar com dados sujos e anotar no DECISOES.md e USO_DE_IA.md?"
- **Resumo da resposta:** Apontou quatro pontos críticos antes do teste com dados sujos (leitura de `products` com `collect_list` + `.first()`, regra de schema sem efeito com `from_json`, perda de valores originais/`raw_line` na quarentena e produtos inválidos sumindo sem entrar na quarentena nem na conservação), além de pontos médios (`spark.sql.session.timeZone`, diferença de arredondamento do `F.round` em relação a `f"{x:.2f}"`, `.cache()`, `raise` no lugar de `assert`, linhas em branco e distinção entre problema de schema do arquivo vs. registro).
- **O que aproveitei:** Leitura de `products.json` com `multiLine`, schema inferido por arquivo vs. validação por registro, preservação de valores originais e `raw_line` na quarentena, envio de produtos inválidos para a quarentena com conferência de conservação via `raise RuntimeError`, `spark.sql.session.timeZone = UTC`, `.cache()` e script de evidência local (`aws-lab/scripts/rodar_evidencia_local.sh`).
- **O que descartei:** Nada.
- **Como validei:** Executei o job no container Docker com `aws-lab/data/pequeno` (`1000 = 1000 + 0` e `50 = 50 + 0`) e com o lote sujo completo via `aws-lab/scripts/rodar_evidencia_local.sh` (`EVENTS -> raw=6, silver=2, quarentena=4` e `PRODUCTS -> raw=5, silver=3, quarentena=2`).
- **Registro da conversa:**
  - ![Revisão do job: products, schema, quarentena e conservação](ia/2026-12-08_job_21_revisao.webp)
  - ![Revisão do job: schema por arquivo, lote sujo e evidência](ia/2026-12-08_job_21_revisao_2.webp)
---

## Entrada 22

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Visualização (`docs/visualizacao.md`, `scripts/graficos.py`) e documentação da API (`docs/api.md`)
- **Pergunta literal:** onde encontro o `dashboard_dataset.csv` depois de rodar o container e como fechar os gráficos e a documentação da API para a entrega?
- **Resumo da resposta:** Explicou que o `docker run --rm` apaga os arquivos internos do container se não houver volume montado em `saida/`, orientou rodar `matplotlib` e `pandas` no Python local fora do container, e revisou os dois gráficos de visualização junto com os testes reais da API.
- **O que aproveitei:** Montagem de volume (`-v "$(pwd -W)/saida:/saida"`) para persistir os CSVs e JSONs, geração dos PNGs localmente via `scripts/graficos.py` e registro das respostas reais de `curl` em `docs/api.md`.
- **O que descartei:** Trocar o segundo gráfico para outra métrica — mantive o `pct_share` em barras horizontais ordenadas para mostrar a concentração da receita nas maiores categorias.
- **Como validei:** Conferi os arquivos gerados em `saida/`, executei `python scripts/graficos.py` verificando as imagens em `docs/img/` e testei todos os endpoints da API com `curl -i`.
---

## Parte C — Uso de IA no Lab AWS (`aws-lab/nuvem.md`)

- **Etapas apoiadas por IA:** estruturação das 4 seções de `aws-lab/nuvem.md` (reprodução, custo/dimensionamento, organização física e IAM de menor privilégio), organização dos cálculos de extrapolação a partir das medições reais (`938,7 MiB` na `raw`, `623,7 MiB` em `events.jsonl`, `1.109 s` com `2` DPUs na `G.1X`).
- **Validação e autoria:** todos os comandos, métricas, capturas de tela (com Account ID mascarado) e premissas foram conferidos com os logs reais da execução no AWS Academy Learner Lab (`us-east-1`), ajustando o que foi necessário antes do encerramento da sessão.

## Revisão estrutural e ajustes no `aws-lab/nuvem.md` e `docs/analise.md`

* **Ferramenta:** Claude (conversa de revisão técnica).
* **Uso:** orientação sobre a estrutura das 4 seções obrigatórias de `aws-lab/nuvem.md`, revisão de inconsistências factuais (nome do job `mercadofacil-etl-silver-gold`, justificativa do bloqueio de `aws_s3_bucket`, escopo das bases processadas na extrapolação, colunas `ts` e `dt` da `silver` e permissões de IAM para `gold/*`, `quarentena/*` e `log-stream`) e organização dos tópicos exigidos em `docs/analise.md`.
* **Validação:** todos os comandos, números e arquivos foram executados e conferidos diretamente no ambiente local e no AWS Academy Learner Lab.

## Reflexão Final

O apoio da IA acelerou bastante a revisão de contratos, o diagnóstico de erros de ambiente (como CRLF no Windows, permissões do AWS Academy Learner Lab e isolamento de rede no Docker) e a organização dos testes automatizados. Por outro lado, em alguns momentos a ferramenta sugeriu caminhos ou rotas que fugiam do contrato estrito do README ou que não existiam no ambiente, exigindo conferência linha a linha. Sempre que houve divergência, priorizei o que estava especificado no enunciado e validado pelos testes reais no container e na AWS. Com isso, consolidei na prática o fluxo completo de engenharia de dados ponta a ponta — da ingestão e quarentena na camada silver até o catálogo no Glue, consultas no Athena e entrega via API HTTP.
