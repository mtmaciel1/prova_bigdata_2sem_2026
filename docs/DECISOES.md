# Decisões técnicas

> Template. Apague as instruções em itálico e preencha tudo com as **suas**
> escolhas. Cada estágio e cada parte da nuvem precisa de uma entrada.
> Argumentos genéricos ("é a mais usada", "é mais fácil") não pontuam.
> Use fatos dos dados da MercadoFacil: tamanho, formato, cardinalidade,
> distribuição, custo, tempo medido.

## Como preencher uma entrada

| Campo | O que escrever |
|---|---|
| **Problema** | O que o estágio precisa resolver, em uma frase, com o contexto dos dados. |
| **Escolha** | O que você usou (ferramenta, API, técnica ou modelo) e como ficou o desenho. |
| **Alternativas consideradas** | Ao menos uma outra opção real, e o que ela faria diferente. |
| **Por que a escolha** | Argumentos ligados ao problema e aos dados, com números ou testes seus quando possível. |
| **Limitações e riscos** | Onde a sua escolha falha, fica cara ou não escala. |
| **O que mudaria em outro cenário** | Que mudança nos dados ou nos requisitos faria você trocar de escolha. |

### Exemplo de forma (domínio fictício, não faz parte da prova)

> **Problema:** deduplicar 2 milhões de cadastros de clientes de uma rede de
> farmácias que chegam em CSV diário.
> **Escolha:** chave composta de CPF normalizado e data de nascimento, mantendo o registro mais recente.
> **Alternativas consideradas:** comparação aproximada de nomes.
> **Por que a escolha:** 98% dos registros têm CPF válido (medido em 50 mil
> linhas), a chave exata é determinística e roda em uma passada. A comparação aproximada custaria
> comparações quadráticas sem ganho para esses 98%.
> **Limitações e riscos:** os 2% sem CPF não são deduplicados; CPF digitado errado gera duplicata.
> **O que mudaria:** se a proporção sem CPF passasse de 10%, eu avaliaria combinar com comparação aproximada.

---

## wordcount
- **Problema:** contar a frequência de tokens separados por espaço em branco em `titles.txt` (10 linhas na amostra; até 250 mil títulos na escala) sem alterar maiúsculas/minúsculas, ordenando por contagem decrescente e desempate por palavra crescente, com saída CSV em UTF-8 e quebra `\n`.
- **Escolha:** implementação em Python puro com funções explícitas para as fases do MapReduce (`map_stage`, `shuffle_sort_stage`, `reduce_stage`) acionadas via `src.cli` a partir do `run.sh`.
- **Alternativas consideradas:** usar `collections.Counter` direto (esconderia as etapas explícitas do paradigma MapReduce) ou usar Spark RDD (exigiria subir uma JVM, o que adiciona latência inicial sem ganho para o tamanho do estágio).
- **Por que a escolha:** deixa as três etapas do MapReduce claras e fáceis de testar localmente sem o custo de iniciar uma JVM.
- **Limitações e riscos:** `readlines()` lê todas as linhas em memória e o agrupamento fica em memória, o que pode pressionar a RAM em volumes muito maiores; além disso, `os.makedirs` assume caminho com diretório pai.
- **O que mudaria em outro cenário:** com milhões de títulos ou maior pressão de memória, eu migraria o processamento para leitura em fluxo ou Spark RDD e trataria caminhos sem diretório pai de forma centralizada.

## stream
- **Problema:** consumir `events.jsonl` como fluxo de eventos (60 linhas na amostra; 5 milhões de eventos na escala), contabilizar o total acumulado por `event_type` em ordem crescente de `event_type` e gravar `event_counts.csv` (`event_type,count` em UTF-8 com quebra `\n`), encerrando com código 0 após processar os dados disponíveis.
- **Escolha:** Spark Structured Streaming (`readStream` com `StructType` explícito, cópia do arquivo de entrada para diretório temporário monitorado com `maxFilesPerTrigger=1`, `trigger(availableNow=True)` com `query.awaitTermination()`, sink `memory` com `outputMode("complete")`, diretório de checkpoint temporário e escrita de CSV único em Python).
- **Alternativas consideradas:**
  - *Leitura e sink:* `spark.read.json()` em lote (não caracteriza consumo em fluxo/micro-lotes), Apache Kafka (inviável em execução offline isolada no container `--network none`), gerador Python linha a linha sem Structured Streaming (mais simples em memória, mas não exercita o modelo declarativo de streaming do Spark).
  - *Modos de saída (`Output Modes`):* `append` (recusado pelo Spark em agregações sem janela/watermark porque uma contagem sem limite temporal nunca é considerada imutável) e `update` (emite apenas as linhas alteradas no último micro-lote e não é suportado pelo sink `memory` na tabela de compatibilidade do Structured Streaming, além de não entregar a tabela completa acumulada de uma vez).
- **Por que a escolha:** o modo `complete` reescreve a tabela inteira de resultado acumulado a cada micro-lote, é compatível com consultas de agregação sem watermark e com o sink `memory`, e deixa o resultado final completo pronto para exportação em um único CSV após `availableNow=True`; já o checkpoint em diretório temporário isola cada execução sem poluir o repositório ou a pasta de saída.
- **Limitações e riscos:** com um único arquivo de entrada tudo roda em um micro-lote (a menos que se particione a entrada em múltiplos arquivos com `maxFilesPerTrigger=1`), o sink `memory` materializa o estado no driver (inadequado para cardinalidade gigante de chaves) e o checkpoint temporário não persiste estado entre execuções separadas.
- **O que mudaria em outro cenário:** em produção contínua com fonte real de eventos (como Kafka ou diretório incremental persistente), eu manteria um diretório de checkpoint durável fora da pasta de saída e usaria um sink externo persistente com trigger intervalado adequado à SLA.

## RDD
- **Problema:** calcular a receita total (`revenue` formatada em 2 casas decimais com `f"{x:.2f}"`) apenas de eventos `purchase` por `user_id` a partir de `events.jsonl` (60 linhas na amostra; 5 milhões de eventos na escala), incluindo somente usuários com ao menos uma compra e ordenando por `user_id` numérico crescente em `revenue_by_user.csv` (UTF-8, quebra `\n`).
- **Escolha:** `SparkContext` em modo `local[*]` com `SPARK_LOCAL_IP=127.0.0.1` e API RDD (`textFile`, `filter`, `map`, `reduceByKey`, `sortBy` com chave numérica `int` e ação `collect`), gravando o CSV final via Python para entregar um único arquivo em `--output`.
- **Alternativas consideradas:** usar DataFrame/Spark SQL (não atende ao requisito de competência deste estágio, que exige RDD explícito com transformações e ações), ordenar apenas no Python após o `collect()` (deixa a ordenação fora do RDD) ou usar `saveAsTextFile` direto (criaria diretório de partições `part-*` em vez de um arquivo único em `--output`).
- **Por que a escolha:** mantém todo o pipeline de transformações e ordenação numérica explícito no RDD até a ação `collect()`, e escreve um único arquivo CSV no destino exigido.
- **Limitações e riscos:** o `collect()` traz o resultado agregado para o driver (viável na escala porque há no máximo 50 usuários, já que a agregação reduz bastante o volume, mas arriscado se a cardinalidade da chave crescer muito); além disso, a soma de `float` em partições e o `f"{x:.2f}"` seguem a representação binária do ponto flutuante (por exemplo, `Decimal(10.005)` mostra que `10.005` é armazenado como `10.0050000000000007815970093361102044582366943359375`, ligeiramente acima de `10.005`, fazendo `f"{10.005:.2f}"` resultar em `"10.01"`).
- **O que mudaria em outro cenário:** se a quantidade de usuários agregados fosse muito alta para caber no driver ou se o destino fosse um lakehouse particionado, eu avaliaria escrita particionada e tipos decimais exatos (`Decimal`) conforme os requisitos do estágio.

## SQL
- **Problema:** calcular a receita total (`revenue` formatada em 2 casas decimais com `f"{x:.2f}"`) por `category` a partir de `events.parquet` (60 linhas na amostra; 5 milhões de eventos na escala) e `products.parquet` (10 produtos na amostra; 250.000 produtos na escala), filtrando apenas eventos `purchase` e ordenando por `category` crescente em `revenue_by_category.csv` (UTF-8, quebra `\n`).
- **Escolha:** `SparkSession(sc)` reaproveitando a configuração local do `SparkContext`, registro de `events` e `products` com `createOrReplaceTempView`, consulta em `spark.sql` usando `INNER JOIN` por `product_id`, aliases explícitos (`e.price` vs `p.price`), `WHERE e.event_type = 'purchase' AND p.category IS NOT NULL`, `GROUP BY p.category` e `ORDER BY p.category ASC`, com escrita de arquivo único via Python.
- **Alternativas consideradas:** encadear chamadas da API de DataFrame (`df.join(...).filter(...).groupBy(...).orderBy(...)`) sem consulta SQL explícita, usar `LEFT JOIN` para eventos sem correspondência em `products` (que não teriam categoria válida no catálogo), ou omitir `p.category IS NOT NULL` (o que permitiria categoria nula na saída).
- **Por que a escolha:** atende diretamente à competência de expressar a agregação em SQL no Spark, deixa explícito que a receita vem do preço praticado no evento (`e.price`) e não do catálogo (`p.price`), evita categoria nula na saída e garante arquivo único no formato exato do contrato.
- **Limitações e riscos:** o `INNER JOIN` exclui compras cujo `product_id` não exista em `products.parquet`, o filtro `p.category IS NOT NULL` descarta eventuais compras de produtos sem categoria, a formatação `f"{revenue:.2f}"` usa ponto flutuante binário (`float`) e o `collect()` assume que o número de categorias cabe com folga na memória do driver.
- **O que mudaria em outro cenário:** se houvesse necessidade de auditar eventos órfãos de catálogo ou produtos sem categoria, eu geraria uma métrica ou quarentena separada; para saídas de alta cardinalidade, avaliaria escrita particionada.

## NLP
- **Problema:** classificar o sentimento (`pos`, `neg` ou `neu`) e contar os tokens (`text.split()`) de cada avaliação em `reviews.jsonl` (15 linhas na amostra, com `review_id` no formato `rev-000000000000`), ordenando por `review_id` crescente e gerando `sentiment.csv` em UTF-8 com quebra `\n`.
- **Escolha:** classificação por léxico usando conjuntos (`set`) de palavras positivas e negativas definidos no `README.md`, leitura linha a linha com `json.loads` ignorando linhas vazias e ordenação por `review_id` crescente.
- **Alternativas consideradas:** usar um modelo de machine learning ou NLP treinado (exige dados rotulados, mais custo e complexidade além do escopo do léxico) ou ordenar numericamente extraindo sufixo inteiro.
- **Por que a escolha:** o léxico é determinístico, simples e atende diretamente ao contrato do estágio, e `set` garante busca em tempo médio constante por token.
- **Limitações e riscos:** ordenação lexicográfica em `review_id` pressupõe tamanho fixo e zeros à esquerda (ex.: `rev-000000000002`); a comparação exata não normaliza maiúsculas ou pontuação (como `Excelente!` ou `não.`), e o léxico não capta ironia ou contexto.
- **O que mudaria em outro cenário:** se o formato do `review_id` mudasse sem zeros à esquerda, eu ordenaria pela chave numérica ou formato padronizado; se o domínio exigisse contexto ou nuances maiores, avaliaria um modelo treinado.

## ML
- **Problema:** treinar um modelo de árvore de decisão a partir de `features.parquet` (60 linhas na amostra; 5 milhões de eventos na escala) usando exatamente as features `price`, `price_ratio` e `user_bucket` para prever `converteu`, salvando a acurácia em `ml_metrics.json` (UTF-8, chaves ordenadas, arredondada em 4 casas).
- **Escolha:** leitura via `pandas.read_parquet` (com `pyarrow`), divisão com `train_test_split(..., test_size=0.3, random_state=42, shuffle=True)`, `DecisionTreeClassifier(random_state=42)`, avaliação por `accuracy_score` com `round(..., 4)` e gravação JSON via `json.dump(..., sort_keys=True)`.
- **Alternativas consideradas:** outros estimadores de classificação, como regressão logística ou random forest, que ficam descartados porque o contrato do estágio fixa o `DecisionTreeClassifier(random_state=42)` para reprodutibilidade.
- **Por que a escolha:** segue rigorosamente o contrato do `README.md`, garante reprodutibilidade com sementes fixas e usa o `pyarrow` já presente no ambiente.
- **Limitações e riscos:** `pandas` carrega o DataFrame em memória e uma árvore de decisão simples sobre amostra reduzida pode sofrer sobreajuste ou sensibilidade a poucos exemplos no conjunto de teste.
- **O que mudaria em outro cenário:** para volumes maiores que a memória local ou pipelines distribuídos, eu avaliaria processamento particionado/Spark e análises exploratórias separadas do contrato fixo de entrega.

## NoSQL
- **Problema:** modelar e consultar o catálogo de produtos (`products.json`, 10 produtos na amostra; 250.000 produtos na escala) para contar produtos por categoria com chaves ordenadas em `catalog_query.json` (UTF-8, quebra `\n`), garantindo round-trip (`parse_catalog(format_catalog(parse_catalog(x))) == parse_catalog(x)`), normalização de tipos (`product_id` para `int`, `price` para `float`) e ordem dos campos `product_id`, `category`, `brand`, `price`, `title`.
- **Escolha:** modelagem orientada a documentos em memória (`DocumentCollection` com documentos JSON normalizados e agregação por `category` no estilo `$group`), mantendo campos extras após os 5 campos oficiais, acompanhada de `parse_catalog`, `format_catalog` e teste de propriedade com `hypothesis` (`st.permutations` e `allow_nan=False`).
- **Alternativas consideradas:** modelo chave-valor (ex.: `product_id -> documento`, que facilita lookup por chave primária mas exige varrer os valores para agregar por categoria) ou contagem direta em dicionário/lista sem abstração de coleção e agregação.
- **Por que a escolha:** o modelo de documento reflete diretamente a estrutura JSON de cada produto e torna explícita a consulta de agregação por `category` em ambiente offline sem banco externo; na amostra os 10 `product_id` são distintos, então cada documento conta uma vez.
- **Limitações e riscos:** o carregamento e a agregação em memória não escalam para volumes massivos sem particionamento ou streaming, e caso surjam `product_id` duplicados em outras cargas é preciso definir explicitamente se haverá deduplicação antes da contagem.
- **O que mudaria em outro cenário:** se o volume do catálogo ultrapassasse a memória local confortavelmente ou exigisse consultas concorrentes de escrita/leitura, eu avaliaria persistência em banco de documentos ou processamento distribuído, além de regra explícita de deduplicação se houvesse duplicatas de `product_id`.

## DW
- **Problema:** selecionar até as 5 categorias de maior receita a partir de `revenue_by_category.csv` (3 categorias na amostra do catálogo da MercadoFacil; poucas categorias agregadas no total) e gerar `top_categories.csv` (`category,revenue,rank` em UTF-8 com quebra `\n`), ordenando por receita numérica decrescente, desempatando por `category` crescente com `rank` sequencial distinto (`1, 2, ...`) e formatando `revenue` com 2 casas decimais (`f"{x:.2f}"`).
- **Escolha:** leitura via `pandas.read_csv` com validação explícita do cabeçalho `category,revenue`, descarte de linhas com `category` nula ou vazia antes de converter para string (`str.strip()`), conversão de `revenue` para `float` antes da ordenação (`mergesort` por `revenue_num` decrescente e `category` ascendente), corte em `.head(5)`, atribuição sequencial de `rank` a partir de `1` e escrita do CSV final via `csv.writer` com `f"{x:.2f}"` e `\n`; se não houver linhas válidas, grava apenas o cabeçalho `category,revenue,rank`.
- **Alternativas consideradas:** Spark SQL com função de janela `ROW_NUMBER()` (padrão em Data Warehouses; já `RANK()` daria o mesmo número em empates e pularia posições, contrariando o desempate com ranks distintos), implementação em Python puro com `csv.DictReader` e `sorted()`, ou ordenar `revenue` como texto (incorreto porque `"9.50"` ficaria acima de `"10.00"`).
- **Por que a escolha:** para uma tabela agregada pequena (uma linha por categoria), o `pandas` já está no ambiente, oferece ordenação estável com `kind="mergesort"` e facilita a conversão numérica e o fatiamento top 5 sem subir uma JVM do Spark para poucas linhas.
- **Limitações e riscos:** o `.str.strip()` normaliza espaços nas bordas de `category` e o filtro de categoria vazia remove registros sem rótulo válido; além disso, a formatação `f"{x:.2f}"` sobre `float` mantém as aproximações binárias do ponto flutuante e o carregamento em memória só é adequado enquanto a tabela de categorias for pequena.
- **O que mudaria em outro cenário:** se o estágio rodasse sobre tabelas dimensionais grandes ou integradas diretamente a um lakehouse/DW em SQL, eu avaliaria processamento distribuído ou consulta SQL com `ROW_NUMBER() OVER (ORDER BY revenue DESC, category ASC)`.

## visualização
- **Problema:** enriquecer `top_categories.csv` (até 5 categorias selecionadas no `dw`) com a coluna `pct_share` (`(revenue / soma_revenue_entrada) * 100` formatada com 2 casas decimais) e gerar `dashboard_dataset.csv` (`category,revenue,rank,pct_share` em UTF-8 com quebra `\n`), mantendo `rank` inteiro e ordenação por `rank` crescente.
- **Escolha:** leitura via `pandas.read_csv` com validação explícita do cabeçalho `category,revenue,rank`, conversão de `revenue` para `float` e `rank` para `int`, ordenação estável por `rank_int` crescente (`mergesort`), cálculo de `pct_share` sobre a soma das receitas do arquivo de entrada (definindo `"0.00"` quando a soma total é `0.0`, sem normalizar forçadamente para somar `100.00`) e escrita de arquivo único via `csv.writer` com `f"{x:.2f}"` e `\n`.
- **Alternativas consideradas:** ajustar artificialmente o último percentual para forçar a soma exata em `100.00` (o que distorceria o cálculo proporcional individual quando há arredondamento em 2 casas, como `33.33` em três partes iguais somando `99.99`), ou deixar `rank` como float (`1.0`).
- **Por que a escolha:** atende exatamente ao contrato do estágio, mantém `rank` inteiro e `revenue` com 2 casas decimais, evita divisão por zero quando a soma é zero e roda rápido em memória para a tabela reduzida do dashboard.
- **Limitações e riscos:** arredondamentos em 2 casas podem fazer a soma exibida de `pct_share` diferir em centésimos de `100.00`, e a aritmética com `float` herda a precisão binária do ponto flutuante.
- **O que mudaria em outro cenário:** se o conjunto de visualização crescesse ou alimentasse um BI diretamente sobre tabelas analíticas em nuvem, eu moveria o cálculo para a camada semântica/SQL do DW ou BI mantendo a mesma regra de denominador e arredondamento.

## pipeline integrado
- **Problema:** orquestrar os estágios anteriores a partir de um diretório de entrada bruto (`data/amostra`) e gravar um único arquivo `pipeline_summary.json` em UTF-8 com chaves ordenadas (`sort_keys=True`) contendo exatamente `event_counts`, `products_por_categoria`, `usuarios_com_receita`, `categorias_ranqueadas`, `top_category`, `ml_accuracy` e `sentiment_counts`, falhando com código diferente de zero se faltar algum arquivo obrigatório.
- **Escolha:** chamar diretamente as funções `run_*` (`run_stream`, `run_nosql`, `run_rdd`, `run_sql`, `run_dw`, `run_ml` e `run_nlp`) no mesmo processo; gravar todos os artefatos intermediários em um diretório temporário (`tempfile.TemporaryDirectory`) mantendo `--output` exclusivo para `pipeline_summary.json`; não executar `wordcount` e `viz`; definir `top_category` como `null` (`None` em Python) quando não houver categorias ranqueadas; e validar todos os arquivos obrigatórios logo no início (`events.jsonl`, `events.parquet`, `products.json`, `products.parquet`, `features.parquet` e `reviews.jsonl`).
- **Alternativas consideradas:**
  - *Subprocessos (`./run.sh` ou `python -m src.cli`):* descartado na chamada interna porque adiciona o custo de subir novo interpretador Python e nova JVM/Spark a cada estágio, além de exigir parsing de saída/códigos de retorno por etapa.
  - *Incluir `wordcount` e `viz`:* descartado porque o resumo final (`pipeline_summary.json`) não consome nenhuma saída desses estágios, então executá-los só desperdiçaria tempo e processamento.
  - *`top_category` vazio ou string vazia quando sem categorias:* descartado em favor de `null` (`None`), que representa explicitamente a ausência de categoria líder sem confundir com um nome de categoria real.
- **Por que a escolha:** chamar as funções `run_*` evita overhead repetido de processos e permite ler os resultados tipados em memória/arquivos temporários; usar pasta temporária mantém `--output` limpo com um único arquivo; omitir `wordcount` e `viz` mantém o pipeline focado no que alimenta o contrato; e `null` deixa claro quando não há ranking.
- **Limitações e riscos:** executar vários estágios Spark em sequência dentro do mesmo processo faz o Spark ser iniciado e encerrado repetidamente (quando há `stop()` no `finally`), gerando custo de tempo de inicialização/encerramento da JVM e exigindo cuidado para que o encerramento de um estágio não afete a sessão do próximo; além disso, os leitores esperam os formatos exatos produzidos pelos estágios reais.
- **O que mudaria em outro cenário:** em um pipeline maior ou em produção distribuída, eu avaliaria reutilizar ou isolar melhor o ciclo de vida das sessões/jobs e separar etapas independentes em tarefas orquestradas com retries e observabilidade por estágio.

## api
- **Problema:** expor os resultados consolidados do pipeline por meio de um serviço HTTP concorrente (`./run.sh api --input <diretorio> [--port <porta>]`, padrão `8000`, em `0.0.0.0`) que carregue os artefatos na inicialização, falhe antes de atender se algum arquivo faltar ou estiver inválido, respeite os tipos (`rank` inteiro e `revenue`/`pct_share` como texto), trate `404` e `405` em JSON e propague sinais de encerramento corretamente.
- **Escolha:** implementar o servidor em `src/api.py` usando `ThreadingHTTPServer` e `BaseHTTPRequestHandler` da biblioteca padrão do Python, carregando `pipeline_summary.json`, `revenue_by_category.csv`, `top_categories.csv` e `dashboard_dataset.csv` na inicialização, ordenando `/receita-por-categoria` por `category` e `/top-categorias` por `rank`, aplicando `urlparse` e `unquote` no roteamento, retornando `405` apenas para métodos não permitidos em rotas existentes e `404` para caminhos inexistentes, e usando `exec python3 -m src.cli ...` no `run.sh`.
- **Alternativas consideradas:**
  - *Flask ou FastAPI:* descartados porque não estão no `requirements.txt` do ambiente e adicionariam dependências externas desnecessárias para o contrato HTTP solicitado.
  - *`HTTPServer` sequencial:* descartado porque atende uma requisição por vez, enquanto a competência exige atendimento concorrente de requisições.
  - *Retornar `405` para qualquer método diferente de `GET` em qualquer URL (mesmo inexistente):* descartado em favor de `404` quando o caminho não existe e `405` quando o caminho existe mas o método (`POST`, `PUT`, `DELETE`) não é permitido.
  - *Chamar `python3 -m src.cli` sem `exec` no `run.sh`:* descartado porque o processo `bash` ficaria no meio e poderia não repassar sinais diretamente ao processo Python, deixando o servidor órfão ao ser encerrado.
- **Por que a escolha:** `ThreadingHTTPServer` atende múltiplas conexões simultaneamente (uma thread por requisição com `daemon_threads = True`) sem depender de frameworks extras, falhar no startup evita subir uma API inconsistente, o `exec` garante que o processo Python receba os sinais diretamente no encerramento e a separação entre `404` e `405` mantém a semântica HTTP clara.
- **Limitações e riscos:** como o estado é carregado em memória na inicialização, alterações nos arquivos de entrada exigem reiniciar o serviço; além disso, o `BaseHTTPRequestHandler` da biblioteca padrão é adequado para consulta local/concorrente leve, mas não substitui um servidor WSGI/ASGI de produção com workers gerenciados e TLS/autenticação.
- **O que mudaria em outro cenário:** em um serviço de produção com maior volume, carga contínua ou atualizações dinâmicas de dados, eu usaria um framework web maduro com servidor de aplicação dedicado, recarga/observabilidade estruturada e testes de carga mais abrangentes.

## Nuvem (AWS)
Uma entrada para cada decisão abaixo, com os mesmos campos:
- Alternativa ao recurso bloqueado para criar o bucket
- Definição e propósito de cada camada (`raw`, `silver`, `gold`)
- Regras de validação da silver e tratamento dos rejeitados
- Escolha das tabelas gold
- Tipo e número de workers do job
- Organização física dos dados comparada no Athena

## Ambiente de execução (Dockerfile e run.sh)
- **Problema:** construir um ambiente reproduzível e offline para rodar os 11 estágios da prova com Python 3.10, JDK 17 e as versões exatas do requirements.txt, sem rede na execução e sem embutir arquivos grandes ou sensíveis na imagem.
- **Escolha:** imagem base python:3.10-slim-bookworm, instalação de openjdk-17-jdk-headless com JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64, dependências instaladas via pip a partir do requirements.txt, exclusões via .dockerignore e entrypoint/orquestrador em run.sh convertendo caminhos relativos para absolutos com base no diretório de chamada.
- **Alternativas consideradas:** usar imagem base sem fixar a versão do Debian, instalar apenas JRE no lugar do JDK ou depender de acesso à rede/arquivos soltos fora da imagem.
- **Por que a escolha:** fixar bookworm evita quebra de pacote ou mudança de versão do JDK entre builds; o JDK 17 atende ao Spark 3.5.1 com ferramentas completas da JVM; copiar requirements.txt antes do código aproveita o cache de camadas do Docker; e o .dockerignore mantém fora do build pastas pesadas (como aws-lab/data/) e arquivos sensíveis (.env, state e credenciais).
- **Limitações e riscos:** JAVA_HOME está fixado para arquitetura amd64, o que exige ajuste se o container rodar em arquitetura ARM (como Apple Silicon); o run.sh ainda não cria automaticamente a pasta pai de --output nem restringe a faixa numérica de --port (1 a 65535).
- **O que mudaria em outro cenário:** se o ambiente de execução fosse nativamente ARM64 sem emulação, eu parametrizaria ou detectaria o caminho do JDK conforme a arquitetura; se o volume de dados ou dependências mudasse, eu revisaria as regras de exclusão e camadas da imagem.

## Silver e Gold (`aws-lab/job/etl_silver_gold.py`)
- **Problema:** transformar os dados brutos da MercadoFacil (`events.jsonl` com 1.000 linhas na amostra pequena e 5.000.000 na escala; `products.json` com 50 produtos na amostra pequena e 250.000 na escala) nas camadas `silver` (particionada por `dt`), `quarentena` e `gold` (`receita_por_categoria` e `conversao_produto_categoria`), mantendo conservação (`raw == silver + quarentena` sobre linhas não vazias) e registrando valores originais/motivos de rejeição.
- **Escolha:** PySpark com `spark.sql.session.timeZone` fixado em `UTC`, regras R1–R11 com `F.when` e `F.concat_ws(";", ...)`, deduplicação por janela (`row_number`), leitura de `products.json` com `option("multiLine", "true")`, validação de schema pelo schema inferido do arquivo (`ValueError` se coluna obrigatória faltar em todo o arquivo; registro com campo nulo vai para a quarentena com o valor bruto/motivo), descarte de linhas em branco em `events.jsonl` antes da validação, `.cache()` nos DataFrames reutilizados e conferência de conservação com `raise RuntimeError` para `events` e `products`.
- **Alternativas consideradas:** remontar `products.json` linha a linha com `collect_list` + `.first()` (risco de perda de ordem entre partições e estouro de memória no driver em 250.000 produtos), checar schema apenas nas 50 primeiras linhas (dependente da ordem do arquivo), gravar apenas valores já convertidos/nulos na quarentena (perde o valor original inválido como `"abc"` ou `"-10.0"`), descartar produtos malformados sem quarentena ou usar `assert` na conservação (pode ser desativado com `python -O`).
- **Por que a escolha:** garante ordem e memória seguras no `multiLine`, separa falha de schema do arquivo de falha de um registro específico, preserva o dado original para auditoria na quarentena, evita recomputações repetidas em `count()` e `write()` com `.cache()`, mantém a partição `dt` consistente em `UTC` (inclusive em eventos às `23:59 UTC`) e validou localmente (`1000 = 1000 + 0` e `50 = 50 + 0` na amostra pequena; `6 = 2 + 4` em `events` e `5 = 3 + 2` em `products` no lote sujo via `aws-lab/scripts/rodar_evidencia_local.sh`).
- **Limitações e riscos:** como o array JSON de `products.json` é lido com `multiLine`, um elemento malformado registra o texto fixo `elemento_json_nulo_ou_invalido` em `raw_line` em vez do trecho bruto isolado; além disso, `F.round` opera sobre `double` e pode divergir pontualmente de `f"{x:.2f}"` em casos limítrofes (como `10.005`), e linhas em branco em `events.jsonl` ficam fora da contagem de conservação.
- **O que mudaria em outro cenário:** se os dados chegassem em formato JSON Lines por produto ou se a camada Gold exigisse arredondamento decimal exato (`Decimal` / `ROUND_HALF_UP`) alinhado a outra regra, eu ajustaria a leitura do catálogo e o tipo numérico da agregação conforme o contrato.