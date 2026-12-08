Regras da Camada Silver — aws-lab
Decisoes gerais de desenho
Escopo da silver: entram na silver events e products (pois a tabela gold de receita por categoria depende da categoria do produto e nao faz sentido cruzar dado validado com dado bruto), enquanto reviews e features seguem na camada raw para esta etapa.

Ordem de execucao: primeiro valida-se o schema obrigatorio (falha de coluna ou schema aborta o job com erro), depois aplicam-se as validacoes linha a linha por registro, e por ultimo faz-se a deduplicacao por event_id (ou product_id em products) apenas entre registros que ja passaram na validacao individual. Assim um registro invalido nao rouba o lugar de um valido no desempate.

Criterio de desempate deterministico (sem depender de ordem de leitura do Spark): em duplicatas de event_id, mantem-se o registro com maior ts; em empate de ts, escolhe-se o de maior price e, se ainda empatar, o menor product_id (e em products, para product_id duplicado, maior price e desempate por title em ordem alfabetica).

Normalizacao antes da validacao: event_type recebe trim e lower (ex.: View ou espacos ao redor vira view), mantendo coerencia com o tratamento de texto no stream; ja price == 0 e invalido porque no MercadoFacil produtos tem preco positivo de catalogo/transacao (nao ha item gratuito no dominio) e price < 0 tambem e invalido.

Multiplos motivos e quarentena: quando um registro tem mais de um problema, os motivos ficam separados por ponto e virgula (ex.: preco_invalido;event_type_invalido). A quarentena fica em quarentena/events/ (e quarentena/products/), contendo todas as colunas originais do registro mais motivo_rejeicao e dt_processamento. Na validacao de testes, dt_processamento e coluna de auditoria e nao deve ser comparada a um valor fixo.

Integridade referencial e alinhamento com o planejamento.md: optei por nao rejeitar na silver um evento apenas por product_id ausente em products ou por diferenca de preco entre evento e catalogo, porque em gerar_dados.py o preco do evento tem variacao intencional em torno do preco base (0.9 a 1.1) e os arquivos podem ser processados sem exigir join rigido na silver; em vez de descartar no filtro da silver, o cruzamento e eventuais divergencias ficam tratadas na camada gold/analise. Essa mudanca em relacao ao risco anotado no planejamento.md fica registrada para a revisao final do planejamento.

Volume gerado vs. testes: como gerar_dados.py nao injeta sujeira de proposito, a quarentena pode ficar vazia no volume gerado; por isso, valido a quarentena tambem com um lote de teste contendo casos invalidos simulados.

Regras de validacao
| ID | Campo | Condicao de rejeicao | Motivo | Justificativa |

| :--- | :--- | :--- | :--- | :--- |

| R1 | event_id | Nulo, vazio ou fora do padrao ^evt-\d{12}$ | event_id_invalido | Garante identificador unico no formato exato do gerador (evt-000000000000) |

| R2 | event_type | Apos trim e lower, nulo, vazio ou fora de view, add_to_cart, purchase | event_type_invalido | Mantem apenas os eventos validos do funil e normaliza caixa e espacos |

| R3 | ts | Nulo, nao numerico/invalido ou <= 0 | ts_invalido | Assegura epoch seconds valido para ordenacao, desempate e particao por data |

| R4 | user_id | Nulo, nao inteiro ou <= 0 | user_id_invalido | Garante tipo inteiro valido para metricas por usuario |

| R5 | product_id (events) | Nulo, nao inteiro ou <= 0 | product_id_invalido | Garante tipo inteiro valido para vinculo com catalogo e conversao |

| R6 | price (events) | Nulo, nao numerico, NaN ou <= 0 | preco_invalido | Rejeita zero ou negativo, ja que nao ha produto gratuito no dominio |

| R7 | event_id | Duplicado apos validacao individual; perde no desempate (ts maior, depois price maior, depois product_id menor) | event_id_duplicado | Evita dupla contagem em receita e funil de forma deterministica no Spark |

| R8 | product_id (products) | Nulo, nao inteiro ou <= 0 | product_id_invalido | Garante chave de produto valida na dimensao/catalogo da silver |

| R9 | category (products) | Nulo, vazio ou fora de eletronicos, livros, casa, esporte, moda | categoria_invalida | Garante categoria valida para a tabela gold de receita por categoria |

| R10 | price (products) | Nulo, nao numerico, NaN ou <= 0 | preco_invalido | Evita preco invalido no catalogo usado nas analises |

| R11 | product_id (products) | Duplicado apos validacao individual; perde no desempate (price maior, depois title ascendente) | product_id_duplicado | Mantem um unico registro por produto de forma deterministica |

Schema do arquivo vs. registro: Falta de coluna obrigatória em nenhum registro do arquivo (schema inferido sem a coluna) indica mudança de formato/fonte e aborta o job com erro (ValueError). Já a ausência do campo em apenas alguns registros segue para a quarentena com o campo nulo/motivo correspondente.

Linhas em branco em events.jsonl: Linhas vazias ou só com espaços são descartadas antes da validação e da contagem; a conservação (raw == silver + quarentena) vale sobre as linhas não vazias.

Quarentena e desempates: Registros rejeitados preservam os valores originais/texto bruto (raw_line quando disponível) e o motivo (;). Duplicados mantêm 1 registro na Silver pelos critérios definidos e enviam os demais para a quarentena.