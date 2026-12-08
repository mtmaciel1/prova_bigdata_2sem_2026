import json
import re
import pandas as pd

from src.ml import create_model, run_ml


def test_ml_formato_e_reprodutibilidade(tmp_path):
    entrada = tmp_path / "features.parquet"
    saida_1 = tmp_path / "out1" / "ml_metrics.json"
    saida_2 = tmp_path / "out2" / "ml_metrics.json"

    df = pd.DataFrame(
        {
            "price": [10.0, 25.0, 40.0, 15.0, 80.0, 60.0, 30.0, 90.0, 20.0, 50.0],
            "price_ratio": [0.5, 1.2, 0.8, 0.4, 1.5, 1.1, 0.7, 1.8, 0.6, 1.0],
            "user_bucket": [0, 1, 2, 0, 3, 2, 1, 4, 0, 2],
            "converteu": [0, 1, 1, 0, 1, 0, 1, 1, 0, 1],
        }
    )
    df.to_parquet(entrada, index=False)

    run_ml(entrada, saida_1)
    run_ml(entrada, saida_2)

    data_1 = json.loads(saida_1.read_text(encoding="utf-8"))
    data_2 = json.loads(saida_2.read_text(encoding="utf-8"))

    assert list(data_1.keys()) == ["accuracy"]
    assert isinstance(data_1["accuracy"], float)
    assert 0.0 <= data_1["accuracy"] <= 1.0
    assert data_1 == data_2

    raw_text = saida_1.read_text(encoding="utf-8")
    match = re.search(r'"accuracy"\s*:\s*([0-9.]+)', raw_text)
    assert match is not None
    num_str = match.group(1)
    if "." in num_str:
        assert len(num_str.split(".")[1]) <= 4


def test_ml_parametros_modelo():
    modelo = create_model()
    assert modelo.random_state == 42