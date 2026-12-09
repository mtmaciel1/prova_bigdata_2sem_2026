# Execução em Nuvem, Custos, Organização Física e IAM — MercadoFácil

## 1. Reprodução

### Sequência de comandos executados (região `us-east-1`)

```bash
# 1. Geração do dataset sintético em escala (5.000.000 de eventos)
python3 gerar_dados.py

# 2. Configuração e validação das credenciais do AWS Academy Learner Lab
export AWS_DEFAULT_REGION=us-east-1
date && aws sts get-caller-identity

# 3. Provisionamento da infraestrutura com Terraform (S3, Glue Job, Crawler, Workgroup Athena)
cd aws-lab/infra
terraform init
date && terraform apply -auto-approve

# 4. Upload dos arquivos raw e do script PySpark para o bucket S3
cd ~/prova_bigdata_2sem_2026
date && bash aws-lab/scripts/upload_raw.sh
aws s3 ls s3://mercadofacil-bigdata-6325065-2026/raw/ --recursive --human-readable --summarize

# 5. Execução do job ETL no AWS Glue (raw -> silver + quarentena -> gold)
date && aws glue start-job-run --job-name mercadofacil-etl-6325065
aws glue get-job-runs --job-name mercadofacil-etl-6325065 \
  --query "JobRuns[0].[JobRunState,ExecutionTime,StartedOn,CompletedOn]"

# 6. Catalogação da camada gold com AWS Glue Crawler
date && aws glue start-crawler --name mercadofacil-gold-crawler
aws glue get-crawler --name mercadofacil-gold-crawler \
  --query "Crawler.[State,LastCrawl.Status]"

# 7. Consulta analítica no Amazon Athena (workgroup mercadofacil-wg, banco mercadofacil_gold_6325065)
# Executada no console AWS Athena (us-east-1):
# SELECT * FROM "mercadofacil_gold_6325065"."receita_por_categoria" LIMIT 20;

# 8. Limpeza completa dos recursos antes da expiração da sessão
cd ~/prova_bigdata_2sem_2026/aws-lab/infra
date && terraform destroy -auto-approve

### Justificativa de `terraform_data` + AWS CLI no lugar de `aws_s3_bucket`

O ambiente do AWS Academy Learner Lab restringe operações de criação e alteração de políticas/ACLs de nível de conta gerenciadas pelo recurso declarativo `aws_s3_bucket` (como chamadas auxiliares de ownership, public access block e tags). O uso de `terraform_data` aliado a comandos explícitos da AWS CLI (`aws s3api create-bucket` / `aws s3 cp` / `aws s3 rb --force`) garante:
1. Compatibilidade total com as permissões da `LabRole` na região `us-east-1`.
2. Controle determinístico do ciclo de vida dos objetos (`raw/`, `jobs/`, `silver/`, `gold/`, `quarentena/` e `athena-results/`), evitando falhas de `BucketNotEmpty` durante o `terraform destroy` dentro da janela limitada da sessão.

---

## 2. Custo e Dimensionamento

### Configuração do cluster e medições reais

* **Worker type e quantidade:** `G.1X` (`1 DPU` por worker, equivalente a 4 vCPU e 16 GB de RAM) com **`2` workers** (`2 DPUs` no total), que é o mínimo exigido pelo runtime `glueetl` (Apache Spark). Como a carga de teste tem menos de `1 GiB`, aumentar workers além do mínimo não compensaria o overhead de inicialização dos executores Spark.
* **Volume medido na `raw`:** `938,7 MiB` no total, sendo `623,7 MiB` correspondentes ao arquivo `events.jsonl` (e o restante distribuído entre produtos, reviews, features e títulos).
* **Tempo e consumo medidos no Glue Job:** `1.109 s` (`18,48 min` / `0,3081 h`) com `2 DPUs`, totalizando:
  $$\text{Consumo medido} = 2\text{ DPUs} \times \frac{1.109}{3.600}\text{ h} = 0,6161\text{ DPU-hora}$$

### Preços unitários oficiais (`us-east-1` — consultados em `08/12/2026`)

| Serviço / Componente | Preço Unitário (`us-east-1`) | Regra de Cobrança | Fonte Oficial (Data) |
| :--- | :--- | :--- | :--- |
| **AWS Glue ETL (Spark)** | **$0,44 / DPU-hora** (Glue 2.0–5.1) | Cobrado por segundo, mínimo de 1 minuto | `https://aws.amazon.com/glue/pricing/` (`08/12/2026`) |
| **AWS Glue Crawler** | **$0,44 / DPU-hora** | Cobrado por segundo, mínimo de 10 minutos por execução | `https://aws.amazon.com/glue/pricing/` (`08/12/2026`) |
| **AWS Glue Data Catalog** | **$0,00** (faixa gratuita) | Até 1 milhão de objetos e 1 milhão de requisições/mês gratuitos | `https://aws.amazon.com/glue/pricing/` (`08/12/2026`) |
| **Amazon S3 Standard** | **$0,023 / GB-mês** | Primeiros 50 TB/mês (+ requisições PUT/GET) | `https://aws.amazon.com/s3/pricing/` (`08/12/2026`) |
| **Amazon Athena (SQL)** | **$5,00 / TB escaneado** | Arredondado ao MB mais próximo, mínimo de 10 MB/consulta | `https://aws.amazon.com/athena/pricing/` (`08/12/2026`) |

### Premissas para extrapolação em produção (`1 TB` por base = `4 TB` totais)

1. **Volume de entrada:** `1 TB` (`1.000 GB` / `953.674,3 MiB` na base decimal de armazenamento AWS) para cada uma das 4 bases principais (`events`, `products`, `reviews` e `features`), totalizando **`4 TB` (`4.000 GB`)** na camada `raw`.
2. **Proporcionalidade computacional:** assume-se que o tempo de processamento e a leitura/escrita crescem linearmente com o volume de entrada, mantendo a mesma densidade de registros por megabyte e a mesma complexidade de junções/agregações.
3. **Armazenamento derivado (`silver` + `gold`):** a camada `silver` em Parquet com compressão Snappy reduz o volume bruto em ~65% (`~1.400 GB`), enquanto a `gold` agregada ocupa `< 5 GB`.
4. **Frequência e retenção:** 1 execução diária do pipeline (`30 execuções/mês`), com retenção mensal ativa de 1 ciclo completo no S3 Standard (`~5.405 GB-mês`).
5. **Consultas analíticas no Athena:** 50 consultas/dia (`1.500 consultas/mês`) sobre a camada `gold` e partições filtradas da `silver`, escaneando em média `100 MB` por consulta (`150 GB` = `0,15 TB/mês`).

### Extrapolação de tempo, DPU-hora e custo mensal por etapa

* **Fator de escala sobre a medição base (`events.jsonl` = `623,7 MiB`):**
  $$\text{Fator} = \frac{953.674,3\text{ MiB}}{623,7\text{ MiB}} \approx 1.529,06\times$$
* **Tempo extrapolado por base de `1 TB` (mantendo `2 DPUs`):**
  $$t_{\text{1 TB}} = 1.109\text{ s} \times 1.529,06 \approx 1.695.727\text{ s} \approx 471,04\text{ h}$$
  *(Nota: em produção, aumenta-se o paralelismo para, por exemplo, `32` ou `64 DPUs` para concluir o lote diário dentro da janela operacional, mantendo o mesmo total de DPU-horas.)*
* **Consumo computacional por base de `1 TB` e para as `4 bases` (`4 TB`):**
  $$\text{DPU-hora (1 TB)} = 2\text{ DPUs} \times 471,04\text{ h} = 942,07\text{ DPU-horas}$$
  $$\text{DPU-hora (4 TB / execução diária)} = 4 \times 942,07 = 3.768,28\text{ DPU-horas/dia}$$

| Etapa do Pipeline | Cálculo Mensal (30 dias) | Custo Mensal Estimado (USD) | Participação |
| :--- | :--- | :---: | :---: |
| **1. Processamento (AWS Glue ETL)** | $3.768,28\text{ DPU-h/dia} \times 30 \times \$0,44$ | **$49.741,30** | **99,74%** |
| **2. Armazenamento (Amazon S3)** | $5.405\text{ GB-mês} \times \$0,023$ | **$124,32** | **0,25%** |
| **3. Catálogo (Glue Crawler + Catalog)** | $30\text{ exec.} \times 2\text{ DPUs} \times \frac{10}{60}\text{ h} \times \$0,44$ (Catalog na faixa gratuita) | **$4,40** | **0,01%** |
| **4. Consultas (Amazon Athena)** | $0,15\text{ TB/mês} \times \$5,00$ | **$0,75** | **< 0,01%** |
| **Total Estimado** | | **$49.870,77 / mês** | **100%** |

### Componente dominante e melhorias arquiteturais

* **Componente dominante:** o **processamento no AWS Glue ETL** domina amplamente o custo (`> 99%`), pois reprocessa integralmente os `4 TB` brutos a cada execução diária.
* **Gargalo identificado nos dados (small files e excesso de partições):** a camada `silver` gerou cerca de **3.470 partições diárias (`dt`) com ~4 arquivos pequenos cada** (`~13.880` arquivos fragmentados). Esse padrão degrada o desempenho e eleva o custo por três motivos:
  1. **Overhead de listagem e abertura de arquivos (`S3 LIST/GET`)** durante o planejamento do Spark e do Crawler.
  2. **Baixa eficiência de compressão colunar** do Parquet em blocos muito pequenos (inferiores ao tamanho padrão de *row group* de `128 MB`).
  3. **Pressão sobre o metastore** do Glue Data Catalog com milhares de partições granulares.
* **O que mudar em produção:**
  1. **Processamento incremental (CDC / watermark por data):** processar apenas os novos lotes diários em vez de reprocessar todo o histórico de `4 TB`.
  2. **Particionamento mais grosso e compactação (`coalesce` / `repartition`):** particionar por ano/mês (`year/month`) em vez de dia para séries históricas longas e consolidar a saída em arquivos Parquet entre `128 MB` e `256 MB`.
  3. **Workers Graviton (`G.1X` com Glue 6.0+ ou Flex):** migrar para Glue 6.0 (`$0,308/DPU-h` ou `$0,203/DPU-h` em modo Flex para lotes tolerantes a atraso), reduzindo o custo computacional em até **30% a 54%**.

---

## 3. Organização Física

### Medição observada e análise técnica

| Organização Física | Camada / Tabela | Consulta Executada | Data Scanned | Run Time |
| :--- | :--- | :--- | :---: | :---: |
| **Parquet particionado por `dt`** | `silver/events/` (`silver_events_parquet`) | Contagem de compras (`event_type = 'purchase'`) em `dt = '2024-01-02'` | **0,94 KB** | **580 ms** |
| **JSONL sem partição** | `raw/events.jsonl` (`623,7 MiB`) | *(Não medida no Athena antes do `destroy`)* | ~**623,7 MiB** (esperado) | Ordem de segundos (esperado) |

### Por que o Parquet particionado escaneou apenas `0,94 KB`

1. **Partition pruning (poda de partições):** como a tabela é particionada pela chave `dt` no S3 (`.../silver/events/dt=2024-01-02/`), o otimizador do Athena descarta todas as outras ~3.469 pastas diárias antes mesmo de abrir qualquer arquivo, lendo apenas o diretório da data filtrada.
2. **Leitura colunar e metadados de rodapé (Parquet):** o formato Parquet armazena os dados por coluna e mantém estatísticas (*min/max*, contagem de nulos) e offsets no rodapé do arquivo. Para filtrar `event_type = 'purchase'` e contar registros, o Athena lê somente os blocos da coluna `event_type`, ignorando completamente `event_id`, `user_id`, `product_id`, `category` e `event_timestamp`.
3. **Compressão binária:** os valores repetidos de `event_type` são compactados com dicionário e Snappy, reduzindo a transferência de rede para menos de `1 KB`.

### Transparência sobre a organização sem partição (`raw/events.jsonl`)

Por restrição de tempo antes da expiração da sessão do laboratório e necessidade de priorizar o `terraform destroy`, a consulta equivalente sobre a tabela externa JSONL isolada não foi concluída antes da destruição dos recursos (uma tentativa inicial apontando para `/raw/` falhou por haver arquivos `.parquet` misturados no mesmo prefixo).

Tecnicamente, espera-se que a consulta sobre `raw/events.jsonl` escaneie integralmente os **`623,7 MiB`** do arquivo (`~679.000×` mais dados que os `0,94 KB` da `silver`), pois:
* O formato JSONL é orientado a linhas em texto puro, impedindo projeção colunar (o motor precisa ler todas as chaves e valores de cada linha JSON).
* Sem particionamento físico por data, o Athena precisa descompactar/parsear todas as 5 milhões de linhas para avaliar `substr(event_timestamp, 1, 10) = '2024-01-02'`.

---

## 4. IAM de Menor Privilégio

Em um ambiente de produção fora do AWS Academy, a role de execução do pipeline (`mercadofacil-etl-role`) não deve usar políticas amplas como a `LabRole`, devendo seguir o princípio do **menor privilégio**: conceder apenas as ações estritamente necessárias e restringir cada recurso ao bucket e ao prefixo exato utilizado.

### Matriz de permissões necessárias por etapa

| Etapa / Finalidade | Ações IAM | Recurso Restrito (ARN) | Condição / Restrição |
| :--- | :--- | :--- | :--- |
| **Listagem controlada do bucket** | `s3:ListBucket` | `arn:aws:s3:::mercadofacil-bigdata-6325065-2026` | `StringLike` em `s3:prefix` apenas para `raw/*`, `silver/*`, `gold/*`, `jobs/*`, `quarentena/*` e `athena-results/*` |
| **Leitura da camada `raw`** | `s3:GetObject` | `arn:aws:s3:::mercadofacil-bigdata-6325065-2026/raw/*` | Apenas leitura (`GetObject`) |
| **Leitura do script PySpark (`jobs/`)** | `s3:GetObject` | `arn:aws:s3:::mercadofacil-bigdata-6325065-2026/jobs/*` | Apenas leitura do código do job |
| **Escrita na `silver` e `gold`** | `s3:PutObject`, `s3:DeleteObject` | `arn:aws:s3:::mercadofacil-bigdata-6325065-2026/silver/*`<br>`arn:aws:s3:::mercadofacil-bigdata-6325065-2026/gold/*` | `DeleteObject` restrito à sobrescrita controlada de partições/saídas |
| **Escrita na `quarentena/`** | `s3:PutObject` | `arn:aws:s3:::mercadofacil-bigdata-6325065-2026/quarentena/*` | Apenas gravação de registros rejeitados na validação |
| **Resultados do Athena (`athena-results/`)** | `s3:GetObject`, `s3:PutObject`, `s3:GetBucketLocation` | `arn:aws:s3:::mercadofacil-bigdata-6325065-2026/athena-results/*`<br>(`GetBucketLocation` no ARN do bucket) | Restrito ao prefixo de saída do workgroup `mercadofacil-wg` |
| **Glue Data Catalog (Crawler e Job)** | `glue:GetDatabase`, `glue:GetTable`, `glue:GetTables`, `glue:CreateTable`, `glue:UpdateTable`, `glue:GetPartition`, `glue:GetPartitions`, `glue:CreatePartition`, `glue:UpdatePartition`, `glue:BatchCreatePartition`, `glue:BatchUpdatePartition` | `arn:aws:glue:us-east-1:<ACCOUNT_ID>:catalog`<br>`arn:aws:glue:us-east-1:<ACCOUNT_ID>:database/mercadofacil_*`<br>`arn:aws:glue:us-east-1:<ACCOUNT_ID>:table/mercadofacil_*/*` | Restrito à região `us-east-1` e aos bancos com prefixo `mercadofacil_` (sem `DeleteDatabase` ou acesso a outros bancos) |
| **Logs de execução (CloudWatch Logs)** | `logs:CreateLogGroup`, `logs:CreateLogStream`, `logs:PutLogEvents` | `arn:aws:logs:us-east-1:<ACCOUNT_ID>:log-group:/aws-glue/jobs/*`<br>`arn:aws:logs:us-east-1:<ACCOUNT_ID>:log-group:/aws-glue/crawlers*` | Apenas criação e escrita de fluxos nos grupos de log do Glue |

### Exemplo de política IAM JSON mínima (trecho S3 + Catálogo + Logs)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ListOnlyPipelinePrefixes",
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::mercadofacil-bigdata-6325065-2026",
      "Condition": {
        "StringLike": {
          "s3:prefix": [
            "raw/*",
            "silver/*",
            "gold/*",
            "jobs/*",
            "quarentena/*",
            "athena-results/*"
          ]
        }
      }
    },
    {
      "Sid": "ReadRawAndJobs",
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": [
        "arn:aws:s3:::mercadofacil-bigdata-6325065-2026/raw/*",
        "arn:aws:s3:::mercadofacil-bigdata-6325065-2026/jobs/*"
      ]
    },
    {
      "Sid": "WriteCuratedAndQuarantine",
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:DeleteObject"
      ],
      "Resource": [
        "arn:aws:s3:::mercadofacil-bigdata-6325065-2026/silver/*",
        "arn:aws:s3:::mercadofacil-bigdata-6325065-2026/gold/*"
      ]
    },
    {
      "Sid": "WriteQuarantineOnly",
      "Effect": "Allow",
      "Action": "s3:PutObject",
      "Resource": "arn:aws:s3:::mercadofacil-bigdata-6325065-2026/quarentena/*"
    },
    {
      "Sid": "AthenaQueryResults",
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject"
      ],
      "Resource": "arn:aws:s3:::mercadofacil-bigdata-6325065-2026/athena-results/*"
    },
    {
      "Sid": "GlueCatalogScoped",
      "Effect": "Allow",
      "Action": [
        "glue:GetDatabase",
        "glue:GetTable",
        "glue:GetTables",
        "glue:CreateTable",
        "glue:UpdateTable",
        "glue:GetPartition",
        "glue:GetPartitions",
        "glue:CreatePartition",
        "glue:UpdatePartition",
        "glue:BatchCreatePartition",
        "glue:BatchUpdatePartition"
      ],
      "Resource": [
        "arn:aws:glue:us-east-1:<ACCOUNT_ID>:catalog",
        "arn:aws:glue:us-east-1:<ACCOUNT_ID>:database/mercadofacil_*",
        "arn:aws:glue:us-east-1:<ACCOUNT_ID>:table/mercadofacil_*/*"
      ]
    },
    {
      "Sid": "GlueCloudWatchLogs",
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": [
        "arn:aws:logs:us-east-1:<ACCOUNT_ID>:log-group:/aws-glue/jobs/*",
        "arn:aws:logs:us-east-1:<ACCOUNT_ID>:log-group:/aws-glue/crawlers*"
      ]
    }
  ]
}
