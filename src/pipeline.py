import csv
import json
import tempfile
from pathlib import Path

from src.dw import run_dw
from src.ml import run_ml
from src.nlp import run_nlp
from src.nosql import run_nosql
from src.rdd import run_rdd
from src.sql import run_sql
from src.stream import run_stream


def _read_event_counts(csv_path: Path) -> dict[str, int]:
    counts: dict[str, int] = {}
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            event_type = (row.get("event_type") or "").strip()
            if event_type:
                counts[event_type] = int(row["count"])
    return counts


def _read_products_por_categoria(json_path: Path) -> dict[str, int]:
    data = json.loads(json_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Formato inesperado em {json_path}: esperado objeto JSON")
    return {str(k): int(v) for k, v in data.items()}


def _count_data_rows(csv_path: Path) -> int:
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header is None:
            return 0
        return sum(1 for row in reader if any(cell.strip() for cell in row))


def _read_top_categories(csv_path: Path) -> list[str]:
    ranked_rows: list[tuple[int, str]] = []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            category = (row.get("category") or "").strip()
            if category:
                ranked_rows.append((int(row["rank"]), category))
    ranked_rows.sort(key=lambda item: item[0])
    return [category for _, category in ranked_rows]


def _read_ml_accuracy(json_path: Path) -> float:
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or "accuracy" not in payload:
        raise ValueError(f"Formato inesperado em {json_path}: chave 'accuracy' ausente")
    return float(payload["accuracy"])


def _read_sentiment_counts(csv_path: Path) -> dict[str, int]:
    counts = {"neg": 0, "neu": 0, "pos": 0}
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or "sentiment" not in reader.fieldnames:
            raise ValueError(f"Coluna 'sentiment' ausente em {csv_path}")
        for row in reader:
            label = (row.get("sentiment") or "").strip().lower()
            if label in counts:
                counts[label] += 1
    return counts


def run_pipeline(input_dir: str | Path, output_path: str | Path) -> None:
    """Executa os estágios do pipeline e gera pipeline_summary.json."""
    src_dir = Path(input_dir)
    if not src_dir.exists() or not src_dir.is_dir():
        raise FileNotFoundError(f"Diretorio de entrada ausente: {src_dir}")

    required_files = [
        src_dir / "events.jsonl",
        src_dir / "events.parquet",
        src_dir / "products.json",
        src_dir / "products.parquet",
        src_dir / "features.parquet",
        src_dir / "reviews.jsonl",
    ]
    for required in required_files:
        if not required.exists():
            raise FileNotFoundError(f"Arquivo obrigatorio ausente: {required}")

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="pipeline_tmp_") as tmp_root:
        tmp_path = Path(tmp_root)

        event_counts_csv = tmp_path / "event_counts.csv"
        products_json = tmp_path / "products_por_categoria.json"
        revenue_by_user_csv = tmp_path / "revenue_by_user.csv"
        revenue_by_category_csv = tmp_path / "revenue_by_category.csv"
        top_categories_csv = tmp_path / "top_categories.csv"
        ml_metrics_json = tmp_path / "ml_metrics.json"
        sentiment_csv = tmp_path / "sentiment.csv"

        run_stream(src_dir / "events.jsonl", event_counts_csv)
        run_nosql(src_dir / "products.json", products_json)
        run_rdd(src_dir / "events.jsonl", revenue_by_user_csv)
        run_sql(src_dir, revenue_by_category_csv)
        run_dw(revenue_by_category_csv, top_categories_csv)
        run_ml(src_dir / "features.parquet", ml_metrics_json)
        run_nlp(src_dir / "reviews.jsonl", sentiment_csv)

        categorias_ranqueadas = _read_top_categories(top_categories_csv)
        summary = {
            "event_counts": _read_event_counts(event_counts_csv),
            "products_por_categoria": _read_products_por_categoria(products_json),
            "usuarios_com_receita": _count_data_rows(revenue_by_user_csv),
            "categorias_ranqueadas": categorias_ranqueadas,
            "top_category": categorias_ranqueadas[0] if categorias_ranqueadas else None,
            "ml_accuracy": _read_ml_accuracy(ml_metrics_json),
            "sentiment_counts": _read_sentiment_counts(sentiment_csv),
        }

    out_file.write_text(
        json.dumps(summary, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )