# Análise de Dados e Avaliação Crítica — MercadoFácil

## 1. Resultados na amostra e em escala

* **Amostra:** execução local do pipeline (`./run.sh`) processando o conjunto reduzido para validação funcional das camadas `raw`, `silver`, `gold`, sentimento e modelo preditivo.
* **Escala:** execução sobre `5.000.000` de eventos (`938,7 MiB` na `raw`, sendo `623,7 MiB` em `events.jsonl`), gerando `~3.470` partições diárias na `silver` e consolidações por categoria/produto na `gold` (`receita_por_categoria` com `~100.951` compras em `casa`, `100.496` em `eletronicos`, `100.446` em `moda`, `99.347` em `livros` e `99.098` em `esporte`).

## 2. Avaliação crítica do modelo e linha de base (`converteu`)

* **Linha de base (classe majoritária):** um classificador trivial que sempre prevê a classe mais frequente de `converteu` obtém acurácia igual à frequência relativa dessa classe majoritária no conjunto de teste, sem aprender relação entre atributos e conversão.
* **Avaliação comparativa:** como os eventos sintéticos são gerados de forma independente entre usuários, produtos e tipos de ação, o sinal preditivo real nos atributos comportamentais é fraco, fazendo com que a acurácia do modelo fique próxima à linha de base da classe majoritária e evidenciando que acurácia isolada não garante poder discriminativo real.

## 3. Por que `event_type_idx` não pode ser feature

O atributo `event_type_idx` codifica numericamente o próprio tipo de evento da interação (incluindo o evento de compra/conversão). Incluí-lo como feature introduz vazamento de informação (*data leakage*), pois o modelo passa a inferir o alvo `converteu` diretamente a partir da codificação do evento em vez de utilizar características prévias do usuário, produto ou histórico agregado.

## 4. Sentimento calculado vs. `rating` (`sentiment.csv` x `reviews.jsonl`)

Ao cruzar `sentiment.csv` com o campo `rating` de `reviews.jsonl`, observa-se alinhamento parcial entre polaridade textual e nota numérica (reviews com termos positivos tendem a ter `rating` mais alto e termos negativos tendem a `rating` menor), mas há divergências em avaliações curtas, ambíguas ou com expressões mistas em que a nota atribuída pelo usuário não reflete literalmente a contagem de palavras do léxico.

## 5. Limitações do léxico, funil sintético e melhorias

* **Limitações do léxico:** a contagem simples de palavras positivas e negativas não interpreta negações, contexto, sarcasmo ou vocabulário específico de categorias de produto.
* **Limitação dos dados sintéticos no funil de conversão:** na tabela `conversao_produto_categoria`, aparecem taxas de conversão maiores que `1,0` (por exemplo, `taxa_carrinho_compra = 5,0`, indicando mais compras do que carrinhos). Isso acontece porque o gerador sorteia cada evento de forma independente, sem impor a sequência causal real de um funil (`visualização` -> `adição ao carrinho` -> `compra`).
* **Melhorias recomendadas:** impor geração sequencial por sessão/usuário no simulador, validar invariantes de funil na qualidade de dados e expandir o léxico com tratamento de negação e pesos por domínio.
