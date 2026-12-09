# Modelo Dimensional — MercadoFácil

## 1. Grão da Tabela Fato

O grão de `fato_eventos_mercadofacil` é **uma linha por evento registrado na origem** (`event_id` único).

* **Justificativa:** manter o grão atômico no nível do evento preserva todas as interações (`view`, `cart`, `purchase` etc.), permite calcular métricas de funil, conversão e receita sem perder granularidade e evita duplicação ou perda de eventos ao agregar cedo demais.

## 2. Fato, Medidas e Dimensões

* **Tabela fato (`fato_eventos_mercadofacil`):**
  * **Medidas aditivas / semi-aditivas:** `quantidade` (`1` por evento para contagem e agregações de volume) e `preco_unitario` / `valor_evento` (em `DECIMAL(12,2)`).
  * **Chaves estrangeiras de dimensões:** `sk_produto`, `sk_usuario`, `sk_tempo` e `sk_tipo_evento`, além do atributo degenerado `event_id` e `dt` de partição.
* **Dimensões:**
  * **`dim_produto`:** `sk_produto`, `product_id` (chave natural), `category`, `brand` e `title`.
  * **`dim_usuario`:** `sk_usuario`, `user_id` (chave natural/pseudonimizada) e `user_bucket` (faixa/agrupamento do usuário).
  * **`dim_tempo`:** `sk_tempo`, `data_completa` (`DATE`), `ano`, `mes`, `dia`, `dia_da_semana` e `dt`.
  * **`dim_tipo_evento`:** `sk_tipo_evento`, `event_type` (`view`, `cart`, `purchase` etc.) e `event_type_idx`.

## 3. Chaves Substitutas (`SK`) vs. Chaves Naturais (`NK`)

* **Chave natural (`NK`):** identificador de origem do sistema transacional/gerador (ex.: `product_id`, `user_id`, `event_type`). É útil para rastreabilidade e cruzamento com fontes externas, mas pode mudar de formato, reutilizar códigos ou não cobrir eventos sintéticos/sem cadastro.
* **Chave substituta (`SK`):** chave inteira/gerada no modelo dimensional (`BIGINT` / chave determinística) para ligar a fato às dimensões de forma estável, leve para `JOIN`s e independente de alterações na chave natural.
