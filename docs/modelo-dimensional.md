# Modelo Dimensional — MercadoFácil

## 1. Grão da Tabela Fato

O grão de `fato_eventos_mercadofacil` é **uma linha por evento registrado na origem** (`event_id` único).

* **Justificativa:** manter o grão atômico no nível do evento preserva todas as interações (`view`, `add_to_cart`, `purchase` etc.), permite calcular métricas de funil, conversão e receita sem perder granularidade e evita duplicação ou perda de eventos ao agregar cedo demais.
* **Chave degenerada (`event_id`):** fica na tabela fato (e não vira dimensão) porque identifica unicamente cada ocorrência do evento na origem sem possuir atributos descritivos adicionais próprios.

## 2. Fato, Medidas e Dimensões

* **Tabela fato (`fato_eventos_mercadofacil`):**
  * **Medidas aditivas:** `quantidade` (`1` por evento para contagem de eventos) e `valor_evento` (receita/valor monetário efetivo do evento: igual a `price` quando `event_type = 'purchase'` e `0.00` para eventos não concluídos como `view` ou `add_to_cart`, evitando somar visualizações ou carrinhos como receita).
  * **Medida não aditiva:** `preco_unitario` (`DECIMAL(12,2)`), que representa o preço unitário no momento do evento e não deve ser somado diretamente entre linhas diferentes.
  * **Chaves estrangeiras de dimensões:** `sk_produto`, `sk_usuario`, `sk_tempo` e `sk_tipo_evento`, além da chave degenerada `event_id` e `dt` de partição.
* **Dimensões:**
  * **`dim_produto`:** `sk_produto`, `product_id` (`BIGINT`, alinhado ao identificador numérico da origem), `category`, `brand` e `title`.
  * **`dim_usuario`:** `sk_usuario`, `user_id` (`BIGINT`, alinhado ao identificador numérico da origem) e `user_bucket` (`INT`, alinhado ao agrupamento numérico do usuário).
  * **`dim_tempo`:** `sk_tempo`, `data_completa` (`DATE`), `ano`, `mes`, `dia`, `dia_da_semana` e `dt`.
  * **`dim_tipo_evento`:** `sk_tipo_evento`, `event_type` (`view`, `add_to_cart`, `purchase` conforme `events.jsonl`) e `event_type_idx`.

## 3. Chaves Substitutas (`SK`), Chaves Naturais (`NK`) e Restrições

* **Chave natural (`NK`):** identificador de origem (`product_id`, `user_id`, `event_type`). Mantidos como `BIGINT`/`INT` para alinhar ao tipo numérico dos dados de origem e facilitar rastreabilidade com as fontes.
* **Chave substituta (`SK`):** chave numérica gerada no modelo dimensional (`BIGINT`/`INT`) para ligar a fato às dimensões de forma estável e independente de alterações na chave natural.
* **Restrições `PRIMARY KEY` e `FOREIGN KEY`:** declaradas no DDL para explicitar a integridade do modelo; em motores analíticos colunares/lakehouse como Amazon Athena ou Apache Spark/Parquet, essas restrições servem como documentação de esquema/modelagem e não são obrigatoriamente impostas em tempo de escrita.

## 4. Consulta Analítica

**Pergunta de negócio:** qual é a receita total gerada por categoria de produto a cada mês considerando apenas compras (`purchase`)?

A consulta em `docs/modelo-dimensional.sql` faz `JOIN` de `fato_eventos_mercadofacil` com `dim_produto`, `dim_tempo` e `dim_tipo_evento`, filtrando `e.event_type = 'purchase'` para calcular a receita real por categoria e mês.

