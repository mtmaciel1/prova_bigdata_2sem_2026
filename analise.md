
### Limitação dos dados sintéticos no funil de conversão

Na tabela de conversão (`conversao_produto_categoria`), ocorrem taxas de conversão superiores a `1,0` (por exemplo, `taxa_carrinho_compra = 5,0`, indicando mais compras do que carrinhos para um mesmo produto/recorte). Isso acontece porque o gerador de dados sintéticos sorteia os tipos de evento de forma independente, sem impor a precedência causal real de um funil de e-commerce (`visualização` -> `adição ao carrinho` -> `compra`). Em uma análise de negócio real, essa independência distorce métricas de funil e exige validação de integridade/sequência ou modelagem de jornada por sessão/usuário antes de usar as taxas como indicador operacional.
