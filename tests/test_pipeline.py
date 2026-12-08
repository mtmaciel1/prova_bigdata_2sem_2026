import json
import subprocess
import sys
from pathlib import Path

from src.pipeline import run_pipeline


def test_pipeline_integracao_real_chaves_tipos_e_ranking(tmp_path):
    repo_root = Path(__file__).resolve().parent.parent
    generator_script = repo_root / "gerar_dados.py"
    entrada_dir = tmp_path / "mini_amostra"
    saida_json = tmp_path / "saida" / "pipeline_summary.json"

    subprocess.run(
        [
            sys.executable,
            str(generator_script),
            "--modo",
            "amostra",
            "--seed",
            "123",
            "--saida",
            str(entrada_dir),
            "--volume",
            "30",
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    run_pipeline(entrada_dir, saida_json)

    raw_bytes = saida_json.read_bytes()
    assert b"\r\n" not in raw_bytes
    data = json.loads(raw_bytes.decode("utf-8"))

    expected_keys = {
        "event_counts",
        "products_por_categoria",
        "usuarios_com_receita",
        "categorias_ranqueadas",
        "top_category",
        "ml_accuracy",
        "sentiment_counts",
    }
    assert set(data.keys()) == expected_keys

    assert isinstance(data["event_counts"], dict)
    assert all(isinstance(k, str) and isinstance(v, int) for k, v in data["event_counts"].items())

    assert isinstance(data["products_por_categoria"], dict)
    assert all(
        isinstance(k, str) and isinstance(v, int)
        for k, v in data["products_por_categoria"].items()
    )

    assert isinstance(data["usuarios_com_receita"], int)
    assert isinstance(data["categorias_ranqueadas"], list)
    assert all(isinstance(item, str) for item in data["categorias_ranqueadas"])

    if data["categorias_ranqueadas"]:
        assert isinstance(data["top_category"], str)
        assert data["categorias_ranqueadas"][0] == data["top_category"]
    else:
        assert data["top_category"] is None

    assert isinstance(data["ml_accuracy"], float)

    assert isinstance(data["sentiment_counts"], dict)
    assert set(data["sentiment_counts"].keys()) == {"neg", "neu", "pos"}
    assert all(isinstance(v, int) for v in data["sentiment_counts"].values())


def test_pipeline_top_category_none_sem_categorias(tmp_path, monkeypatch):
    entrada_dir = tmp_path / "amostra_sem_cat"
    entrada_dir.mkdir()
    saida_json = tmp_path / "saida_vazia" / "pipeline_summary.json"

    for nome in (
        "events.jsonl",
        "events.parquet",
        "products.json",
        "products.parquet",
        "features.parquet",
        "reviews.jsonl",
    ):
        (entrada_dir / nome).write_text("", encoding="utf-8")

    monkeypatch.setattr(
        "src.pipeline.run_stream",
        lambda _i, out: Path(out).write_text("event_type,count\n", encoding="utf-8"),
    )
    monkeypatch.setattr(
        "src.pipeline.run_nosql",
        lambda _i, out: Path(out).write_text("{}", encoding="utf-8"),
    )
    monkeypatch.setattr(
        "src.pipeline.run_rdd",
        lambda _i, out: Path(out).write_text("user_id,revenue\n", encoding="utf-8"),
    )
    monkeypatch.setattr(
        "src.pipeline.run_sql",
        lambda _i, out: Path(out).write_text("category,revenue\n", encoding="utf-8"),
    )
    monkeypatch.setattr(
        "src.pipeline.run_dw",
        lambda _i, out: Path(out).write_text("category,revenue,rank\n", encoding="utf-8"),
    )
    monkeypatch.setattr(
        "src.pipeline.run_ml",
        lambda _i, out: Path(out).write_text('{"accuracy": 0.5}', encoding="utf-8"),
    )
    monkeypatch.setattr(
        "src.pipeline.run_nlp",
        lambda _i, out: Path(out).write_text("review_id,tokens,sentiment\n", encoding="utf-8"),
    )

    run_pipeline(entrada_dir, saida_json)
    data = json.loads(saida_json.read_text(encoding="utf-8"))

    assert data["categorias_ranqueadas"] == []
    assert data["top_category"] is None