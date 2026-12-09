# Execução em Nuvem, Custos, Organização Física e IAM — MercadoFácil

## 1. Reprodução

### Sequência de comandos executados (região `us-east-1`)
```bash
MSYS_NO_PATHCONV=1 docker run --rm -v "$(pwd -W)/aws-lab/data/escala:/app/saida" prova-bigdata /app/run.sh gerar --saida /app/saida/escala
export AWS_DEFAULT_REGION=us-east-1
date && aws sts get-caller-identity
cd ~/prova_bigdata_2sem_2026/aws-lab/infra
cp terraform.tfvars.example terraform.tfvars
terraform init
date && terraform apply -auto-approve
cd ~/prova_bigdata_2sem_2026
date && bash aws-lab/scripts/upload_raw.sh aws-lab/data/escala
aws s3 ls s3://mercadofacil-bigdata-6325065-2026/raw/ --recursive --human-readable --summarize
date && aws glue start-job-run --job-name mercadofacil-etl-silver-gold
aws glue get-job-runs --job-name mercadofacil-etl-silver-gold --query "JobRuns[0].[JobRunState,ExecutionTime,StartedOn,CompletedOn]"
date && aws glue start-crawler --name mercadofacil-gold-crawler
aws glue get-crawler --name mercadofacil-gold-crawler --query "Crawler.[State,LastCrawl.Status]"
cd ~/prova_bigdata_2sem_2026/aws-lab/infra
date && terraform destroy -auto-approve
```

Comandos executados no console do Amazon Athena (workgroup `mercadofacil-wg`, banco `mercadofacil_gold_6325065`):

```sql
CREATE EXTERNAL TABLE mercadofacil_gold_6325065.silver_events_parquet (
  event_id STRING,
  user_id STRING,
  product_id STRING,
  event_type STRING,
  ts STRING
)
PARTITIONED BY (dt STRING)
STORED AS PARQUET
LOCATION 's3://mercadofacil-bigdata-6325065-2026/silver/events/';

MSCK REPAIR TABLE mercadofacil_gold_6325065.silver_events_parquet;

SELECT * FROM "mercadofacil_gold_6325065"."receita_por_categoria" LIMIT 20;
```
Justificativa de terraform_data + AWS CLI no lugar de aws_s3_bucket
No AWS Academy Learner Lab, o recurso declarativo aws_s3_bucket é bloqueado pelas restrições do ambiente, enquanto comandos da AWS CLI (aws s3api / aws s3 / aws s3 rb) funcionam dentro das permissões da LabRole (inclusive a configuração de public access block no bucket.tf). O uso de terraform_data com AWS CLI mantém o provisionamento e a limpeza do bucket integrados ao ciclo do Terraform sem falhar no apply ou no destroy.

## 2. Custo e Dimensionamento

### Configuração do cluster e medições reais

* **Worker type e quantidade:** `G.1X` (`1 DPU` por worker, 4 vCPU e 16 GB de RAM) com **`2` workers** (`2 DPUs`), que é o mínimo do runtime `glueetl`. Para `938,7 MiB` de entrada, `2` DPUs evitam desperdício de recursos frente ao tempo de inicialização do cluster Spark.
* **Volume medido na `raw`:** `938,7 MiB` no total (`623,7 MiB` em `events.jsonl`).
* **Tempo e consumo medidos no Glue Job (`mercadofacil-etl-silver-gold`):** `1.109 s` (`0,3081 h`) com `2 DPUs`:
  $$\text{Consumo medido} = 2\text{ DPUs} \times \frac{1.109}{3.600}\text{ h} = 0,6161\text{ DPU-hora}$$

### Preços unitários oficiais (`us-east-1` — consultados em `08/12/2026`)

| Serviço / Componente | Preço Unitário (`us-east-1`) | Regra de Cobrança | Fonte Oficial (Data) |
| :--- | :--- | :--- | :--- |
| **AWS Glue ETL (Spark)** | **$0,44 / DPU-hora** | Cobrado por segundo, mínimo de 1 minuto | `https://aws.amazon.com/glue/pricing/` (`08/12/2026`) |
| **AWS Glue Crawler** | **$0,44 / DPU-hora** | Cobrado por segundo, mínimo de 10 minutos por execução | `https://aws.amazon.com/glue/pricing/` (`08/12/2026`) |
| **AWS Glue Data Catalog** | **$0,00** (faixa gratuita) | Até 1 milhão de objetos e 1 milhão de solicitações/mês gratuitos | `https://aws.amazon.com/glue/pricing/` (`08/12/2026`) |
| **Amazon S3 Standard** | **$0,023 / GB-mês** | Primeiros 50 TB/mês | `https://aws.amazon.com/s3/pricing/` (`08/12/2026`) |
| **Amazon Athena (SQL)** | **$5,00 / TB escaneado** | Mínimo de 10 MB por consulta | `https://aws.amazon.com/athena/pricing/` (`08/12/2026`) |

### Premissas e extrapolação (`1 TB` por base)

1. **Bases processadas vs. armazenadas:** o job `mercadofacil-etl-silver-gold` processa apenas `events` e `products` (`2 TB` processados no total), enquanto `reviews` e `features` permanecem apenas armazenadas na `raw` (`4 TB` brutos armazenados no S3).
2. **Proporcionalidade e tempo fixo:** os `1.109 s` medidos incluem o tempo fixo de inicialização do cluster Glue/Spark (que não cresce com o volume). Na extrapolação abaixo, assume-se crescimento linear do tempo sobre os dados de entrada mantendo `2 DPUs`.
3. **Frequência, retenção e consultas:** 1 execução diária (`30` dias/mês), retenção ativa de `~5.400 GB-mês` (`4 TB` raw + `~1,4 TB` silver/gold) e `1.500` consultas/mês no Athena escaneando `100 MB` em média (`0,15 TB/mês`).

$$\text{Fator de escala} = \frac{953.674,3\text{ MiB}}{623,7\text{ MiB}} \approx 1.529,06\times$$
$$t_{\text{1 TB}} \approx 1.109\text{ s} \times 1.529,06 \approx 1.695.727\text{ s} \approx 471,04\text{ h}$$
$$\text{DPU-hora (1 TB)} = 2 \times 471,04 = 942,07\text{ DPU-horas}$$
$$\text{DPU-hora/dia (events + products)} = 2 \times 942,07 = 1.884,14\text{ DPU-horas/dia}$$

| Etapa do Pipeline | Cálculo Mensal (30 dias) | Custo Mensal Estimado (USD) |
| :--- | :--- | :---: |
| **1. Processamento (Glue ETL)** | $1.884,14\text{ DPU-h/dia} \times 30 \times \$0,44$ | **$24.870,65** |
| **2. Armazenamento (S3 Standard)** | $5.400\text{ GB-mês} \times \$0,023$ | **$124,20** |
| **3. Catálogo (Crawler + Catalog)** | $30 \times 2\text{ DPUs} \times \frac{10}{60}\text{ h} \times \$0,44$ (Catalog na faixa gratuita) | **$4,40** |
| **4. Consultas (Athena)** | $0,15\text{ TB/mês} \times \$5,00$ | **$0,75** |

### Componente dominante e melhorias

* **Componente dominante:** o **processamento no AWS Glue ETL** concentra mais de 99% do custo mensal.
* **Gargalo e otimização:** a camada `silver` gerou cerca de **3.470 partições diárias (`dt`) com ~4 arquivos pequenos cada**, aumentando o custo de listagem e abertura de arquivos (*small files*). Em produção, deve-se adotar carga incremental por data (evitando reprocessar `2 TB` diários), compactar a saída em arquivos Parquet maiores (`128 MB–256 MB`) e ajustar a granularidade do particionamento.

## 3. Organização Física

| Organização Física | Camada / Tabela | Consulta Executada | Data Scanned | Run Time |
| :--- | :--- | :--- | :---: | :---: |
| **Parquet particionado por `dt`** | `silver/events/` | Contagem de compras (`event_type = 'purchase'`) em `dt = '2024-01-02'` | **0,94 KB** | **580 ms** |
| **JSONL sem partição** | `raw/events.jsonl` (`623,7 MiB`) | *(Não medida antes do `destroy`)* | ~`623,7 MiB` (esperado) | Não medido |

A tabela `silver` de eventos possui as colunas `ts` e `dt` (sem `category` ou `event_timestamp`). Ao filtrar por `dt = '2024-01-02'`, o Athena aplica **partition pruning** (lendo apenas a pasta `dt=2024-01-02`) e **leitura colunar** no Parquet (acessando apenas a coluna `event_type` e metadados de rodapé), o que explica o volume de apenas `0,94 KB`.

A consulta sobre `raw/events.jsonl` sem partição não foi concluída antes do `terraform destroy` para garantir o encerramento dos recursos dentro do prazo da sessão. Sem partição e em formato texto orientado a linhas, o Athena precisaria varrer os `623,7 MiB` completos do arquivo.

## 4. IAM de Menor Privilégio

| Finalidade | Ações IAM | Recurso Restrito (ARN) | Observação |
| :--- | :--- | :--- | :--- |
| **Listar prefixos do bucket** | `s3:ListBucket` | `arn:aws:s3:::mercadofacil-bigdata-6325065-2026` | Condição `StringLike` em `s3:prefix` |
| **Ler `raw/` e `jobs/`** | `s3:GetObject` | `arn:aws:s3:::mercadofacil-bigdata-6325065-2026/raw/*`<br>`arn:aws:s3:::mercadofacil-bigdata-6325065-2026/jobs/*` | Leitura da entrada e do script PySpark |
| **Gravar/ler `silver/` e `gold/`** | `s3:GetObject`, `s3:PutObject`, `s3:DeleteObject` | `arn:aws:s3:::mercadofacil-bigdata-6325065-2026/silver/*`<br>`arn:aws:s3:::mercadofacil-bigdata-6325065-2026/gold/*` | `GetObject` em `gold/*` permite ao crawler ler o schema |
| **Gravar/sobrescrever `quarentena/`** | `s3:PutObject`, `s3:DeleteObject` | `arn:aws:s3:::mercadofacil-bigdata-6325065-2026/quarentena/*` | `DeleteObject` necessário para modo `overwrite` |
| **Resultados do Athena** | `s3:GetObject`, `s3:PutObject` | `arn:aws:s3:::mercadofacil-bigdata-6325065-2026/athena-results/*` | Saída do workgroup `mercadofacil-wg` |
| **Catálogo do Glue** | `glue:GetDatabase`, `glue:GetTable`, `glue:CreateTable`, `glue:UpdateTable`, `glue:GetPartition`, `glue:BatchCreatePartition`, `glue:BatchUpdatePartition` | `arn:aws:glue:us-east-1:<ACCOUNT_ID>:catalog`<br>`arn:aws:glue:us-east-1:<ACCOUNT_ID>:database/*`<br>`arn:aws:glue:us-east-1:<ACCOUNT_ID>:table/*/*` | Criação e atualização de tabelas/partições |
| **Logs no CloudWatch Logs** | `logs:CreateLogGroup`, `logs:CreateLogStream`, `logs:PutLogEvents` | `arn:aws:logs:us-east-1:<ACCOUNT_ID>:log-group:/aws-glue/jobs/*:log-stream:*`<br>`arn:aws:logs:us-east-1:<ACCOUNT_ID>:log-group:/aws-glue/crawlers*:log-stream:*` | `CreateLogStream` e `PutLogEvents` no nível de `log-stream` |

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::mercadofacil-bigdata-6325065-2026",
      "Condition": {
        "StringLike": {
          "s3:prefix": [
            "raw/*",
            "jobs/*",
            "silver/*",
            "gold/*",
            "quarentena/*",
            "athena-results/*"
          ]
        }
```
      }
```
    },
    {
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": [
        "arn:aws:s3:::mercadofacil-bigdata-6325065-2026/raw/*",
        "arn:aws:s3:::mercadofacil-bigdata-6325065-2026/jobs/*",
        "arn:aws:s3:::mercadofacil-bigdata-6325065-2026/gold/*"
      ]
    },
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:DeleteObject"
      ],
      "Resource": [
        "arn:aws:s3:::mercadofacil-bigdata-6325065-2026/silver/*",
        "arn:aws:s3:::mercadofacil-bigdata-6325065-2026/gold/*",
        "arn:aws:s3:::mercadofacil-bigdata-6325065-2026/quarentena/*"
      ]
    },
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject"
      ],
      "Resource": "arn:aws:s3:::mercadofacil-bigdata-6325065-2026/athena-results/*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "glue:GetDatabase",
        "glue:GetTable",
        "glue:CreateTable",
        "glue:UpdateTable",
        "glue:GetPartition",
        "glue:BatchCreatePartition",
        "glue:BatchUpdatePartition"
      ],
      "Resource": [
        "arn:aws:glue:us-east-1:<ACCOUNT_ID>:catalog",
        "arn:aws:glue:us-east-1:<ACCOUNT_ID>:database/*",
        "arn:aws:glue:us-east-1:<ACCOUNT_ID>:table/*/*"
      ]
    },
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": [
        "arn:aws:logs:us-east-1:<ACCOUNT_ID>:log-group:/aws-glue/jobs/*:log-stream:*",
        "arn:aws:logs:us-east-1:<ACCOUNT_ID>:log-group:/aws-glue/crawlers*:log-stream:*"
      ]
    }
```
  ]
}
```
