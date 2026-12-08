import pandas as pd
import pytest

from src.sql import run_sql


def test_sql_join_filtro_preco_evento_e_ordenacao(tmp_path):
    entrada_dir = tmp_path / "entrada"
    entrada_dir.mkdir()
    saida = tmp_path / "revenue_by_category.csv"

    events_df = pd.DataFrame(
        [
            {"product_id": 1, "event_type": "purchase", "price": 12.50},
            {"product_id": 1, "event_type": "purchase", "price": 7.50},
            {"product_id": 2, "event_type": "purchase", "price": 30.00},
            {"product_id": 2, "event_type": "view", "price": 999.00},
            {"product_id": 999, "event_type": "purchase", "price": 50.00},
        ]
    )
    products_df = pd.DataFrame(
        [
            {"product_id": 1, "category": "moda", "price": 100.00},
            {"product_id": 2, "category": "eletronicos", "price": 500.00},
        ]
    )

    events_df.to_parquet(entrada_dir / "events.parquet", index=False)
    products_df.to_parquet(entrada_dir / "products.parquet", index=False)

    run_sql(entrada_dir, saida)

    raw_bytes = saida.read_bytes()
    assert b"\r\n" not in raw_bytes
    assert raw_bytes.decode("utf-8") == (
        "category,revenue\n"
        "eletronicos,30.00\n"
        "moda,20.00\n"
    )


def test_sql_falta_arquivo_obrigatorio(tmp_path):
    entrada_dir = tmp_path / "vazia"
    entrada_dir.mkdir()
    saida = tmp_path / "revenue_by_category.csv"

    with pytest.raises(FileNotFoundError):
        run_sql(entrada_dir, saida)