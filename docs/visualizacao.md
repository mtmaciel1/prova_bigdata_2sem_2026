# Visualização — MercadoFácil

> **Aviso de escopo:** os números abaixo vêm da execução sobre a amostra, que contém apenas **3 categorias** (`livros`, `eletronicos` e `moda`). Essa leitura descreve apenas a amostra e **não** deve ser extrapolada para o conjunto em escala.

## 1. Receita Total por Categoria

- **Pergunta de negócio:** qual categoria gerou maior receita absoluta na amostra analisada?
- **Leitura com dado real:** na amostra (apenas 3 categorias), **livros** lidera com **R$ 885,52**, seguido por **eletronicos** com **R$ 679,58** e **moda** com **R$ 251,16** (fonte: `saida/revenue_by_category.csv`).
- **Justificativa do gráfico:** barras horizontais ordenadas por valor permitem comparar magnitudes absolutas em reais (`R$`) e ler os nomes das categorias sem truncamento.
- **Imagem:** ![Receita total por categoria](img/receita_por_categoria.png)

## 2. Concentração da Receita por Categoria

- **Pergunta de negócio:** qual o nível de concentração da receita e quanto somam as duas maiores categorias na amostra?
- **Leitura com dado real:** na amostra, as duas maiores categorias (**livros** com **48,76%** e **eletronicos** com **37,42%**) somam **86,18%** da receita, enquanto **moda** responde por **13,83%** (fonte: `saida/dashboard_dataset.csv`). A soma `48,76 + 37,42 + 13,83 = 100,01%` ocorre por arredondamento individual de cada linha em duas casas decimais.
- **Justificativa do gráfico:** em vez de repetir a mesma leitura de escala em gráfico de pizza (que perde precisão comparativa entre fatias), barras horizontais ordenadas evidenciam o peso relativo de cada categoria e a concentração nas líderes.
- **Imagem:** ![Concentração da receita por categoria](img/participacao_receita.png)


## Como Reproduzir

O `matplotlib` e o `pandas` não estão no `requirements.txt` do container, então a geração dos PNGs é feita no Python local fora do container (após instalar `pip install matplotlib pandas`). **Execute os comandos abaixo a partir da raiz do repositório**, pois o script usa os caminhos relativos `saida/` e `docs/img/`.

1. Gerar os CSVs a partir dos estágios `sql`, `dw` e `viz` com volume montado em `saida/`:

```bash
docker build -t prova-bigdata .
mkdir -p saida
MSYS_NO_PATHCONV=1 docker run --rm --network none -v "$(pwd -W)/saida:/saida" prova-bigdata bash -c "/app/run.sh sql --input /app/data/amostra --output /saida/revenue_by_category.csv && /app/run.sh dw --input /saida/revenue_by_category.csv --output /saida/top_categories.csv && /app/run.sh viz --input /saida/top_categories.csv --output /saida/dashboard_dataset.csv"
```

2. Na raiz do repositório, gerar os PNGs em `docs/img/` no Python local:

```bash
python scripts/graficos.py
```
