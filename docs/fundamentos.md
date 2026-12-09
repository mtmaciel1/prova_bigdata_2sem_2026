# Fundamentos de Big Data — MercadoFácil

## 1. Características de Big Data (Vs) e Números Reais

| Característica | Escolha | Métrica / Número Real Observado | Justificativa da Escolha e Descarte |
| :--- | :--- | :--- | :--- |
| **Volume** | Usada | `938,7 MiB` na `raw` em escala (`623,7 MiB` em `events.jsonl`), `5.000.000` de eventos, `250.000` produtos e `1.250.000` reviews; cenário projetado de `1 TB` por base | Demonstra escala além de planilhas locais e fundamenta dimensionamento de cluster e armazenamento |
| **Variedade** | Usada | `4` formatos (`JSONL`, `JSON` array, `Parquet` e `TXT`) mais texto livre não estruturado nas reviews (`ls -la aws-lab/data/escala`) | Exige parsers distintos, validação de esquema e tratamento de dados estruturados, semiestruturados e textuais |
| **Veracidade** | Usada | Registros enviados à quarentena nas regras da `silver` e taxas de conversão `> 1,0` no funil sintético (ex.: `5,0` por ausência de sequência causal) | Evidencia inconsistências de qualidade e necessidade de validação antes do consumo analítico |
| **Valor** | Usada | Receita agregada por categoria e `top_category` na camada `gold` | Justifica o pipeline ao transformar eventos brutos em indicadores acionáveis de negócio |
| **Velocidade** | Parcial / Simuladas | Gerador configurado a `1 evento por minuto` e consumo em micro-lotes no estágio de stream | Mantida apenas como referência de ritmo simulado; não representa ingestão contínua em tempo real de produção |

## 2. Estratégia de Escalabilidade

A escalabilidade adequada para o pipeline do MercadoFácil no Spark/AWS Glue é **horizontal** (aumentar o número de workers/`DPUs`), em vez de vertical (apenas ampliar recursos de uma única máquina). Na execução com `5.000.000` de eventos (`938,7 MiB` na `raw`), o job levou `1.109 s` com `2 DPUs` (`G.1X`); adicionar workers permite distribuir partições de dados em paralelo entre executores e reduzir o tempo de processamento quando o volume cresce.

Apesar do ganho de paralelismo, a escalabilidade horizontal apresenta trade-offs diretos. O tempo fixo de subida/inicialização do cluster não desaparece só adicionando workers, o custo cresce linearmente em `DPU-hora` e aumentar o paralelismo sem consolidar saídas pode agravar o problema de arquivos pequenos (*small files*) nas cerca de `3.470` partições diárias.

## 3. Ética e Privacidade (LGPD — Lei nº 13.709/2018)

| Dado nos Arquivos | Risco de Privacidade | Medida Adotada / Recomendada (LGPD) |
| :--- | :--- | :--- |
| **`user_id`** | Dado pessoal pseudonimizado (arts. 5º e 13º) que pode ser reidentificado quando cruzado com outras bases ou identificadores | Pseudonimização/anonimização em camadas analíticas, segregação de acessos e eliminação/retenção limitada (arts. 12º, 15º e 16º) |
| **Histórico de compras / comportamento** | Revela hábitos e perfil de consumo do titular (arts. 5º e 7º) | Minimização de dados e finalidade legítima/adequada (art. 6º, incisos I, II e III), além de base legal aplicável (art. 7º) |
| **Texto livre das `reviews`** | Titular pode inserir nome, telefone, endereço ou dado sensível no comentário (arts. 5º, 7º e 11º) | Redação/sanitização de PII, controle de acesso por IAM de menor privilégio (conforme `aws-lab/nuvem.md`), retenção limitada e criptografia em repouso no S3 |

## 4. Armazenamento Distribuído — Cálculo HDFS (`events.jsonl` em escala)

Considerando o arquivo `events.jsonl` com **`623,7 MiB`** (base binária, onde `1 MiB = 2^20 bytes` e tamanho padrão de bloco HDFS = **`128 MiB`**) e fator de replicação **`3`**:

* **Número de blocos:**
  $$\text{Blocos} = \left\lceil \frac{623,7\text{ MiB}}{128\text{ MiB}} \right\rceil = \lceil 4,8727 \rceil = 5\text{ blocos}$$
  São `4` blocos completos de `128 MiB` (`512,0 MiB`) e `1` último bloco contendo apenas o restante real do arquivo (`111,7 MiB`), pois o HDFS não reserva espaço físico ocioso para completar o bloco final.

* **Espaço bruto total ocupado no cluster (replicação `3`):**
  $$\text{Espaço bruto} = 623,7\text{ MiB} \times 3 = 1.871,1\text{ MiB}\ (\approx 1,83\text{ GiB})$$

* **O que cada parâmetro garante:**
  * **Tamanho do bloco (`128 MiB`):** define a granularidade mínima de divisão do arquivo, controlando o nível de paralelismo distribuído (número de tarefas de leitura/*map* processadas simultaneamente) e reduzindo a sobrecarga de metadados no *NameNode*.
  * **Fator de replicação (`3`):** garante tolerância a falhas (o cluster suporta a perda de até `2` nós sem perda de dados) e favorece a localidade de dados (*data locality*), permitindo agendar tarefas de processamento nos mesmos nós onde as réplicas já residem.
