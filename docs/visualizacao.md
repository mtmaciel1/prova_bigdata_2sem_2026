# Visualização — MercadoFácil

## 1. Receita Total por Categoria

- **Pergunta de negócio:** qual categoria gerou maior receita absoluta na amostra analisada?
- **Leitura com dado real:** na amostra, **livros** lidera com **R$ 885,52**, seguido por **eletronicos** com **R$ 679,58** e **moda** com **R$ 251,16** (fonte: `saida/revenue_by_category.csv`).
- **Justificativa do gráfico:** barras horizontais ordenadas por valor facilitam comparar magnitudes absolutas em reais (`R$`) e ler os rótulos das categorias com clareza.
- **Imagem:** ![Receita total por categoria](img/receita_por_categoria.png)

## 2. Participação Percentual na Receita

- **Pergunta de negócio:** qual é a participação percentual (`%`) de cada categoria no total de receita?
- **Leitura com dado real:** **livros** concentra **48,76%** da receita, **eletronicos** representa **37,42%** e **moda** responde por **13,83%** (fonte: `saida/dashboard_dataset.csv`).
- **Justificativa do gráfico:** barras horizontais ordenadas evitam os problemas de leitura comparativa de um gráfico de pizza e destacam o peso relativo de cada categoria em percentual (`%`).
- **Imagem:** ![Participação percentual na receita](img/participacao_receita.png)

## Como Reproduzir

O `matplotlib` e o `pandas` não estão no `requirements.txt` do container, então a geração dos gráficos é feita no Python local fora do container (após instalar `pip install matplotlib pandas`):

1. Gerar os CSVs a partir dos estágios `sql`, `dw` e `viz` montando a pasta `saida/`:

```bash
docker build -t prova-bigdata . && mkdir -p saida && MSYS_NO_PATHCONV=1 docker run --rm --network none \
  -v "$(pwd -W)/saida:/saida" \
  prova-bigdata bash -c "/app/run.sh sql --input /app/data/amostra --output /saida/revenue_by_category.csv && /app/run.sh dw --input /saida/revenue_by_category.csv --output /saida/top_categories.csv && /app/run.sh viz --input /saida/top_categories.csv --output /saida/dashboard_dataset.csv"
python scripts/graficos.py
