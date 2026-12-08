import csv
import json
import os
from pathlib import Path

from pyspark import SparkConf, SparkContext


def create_spark_context(app_name: str = "mercadofacil-rdd") -> SparkContext:
    """Cria o SparkContext em modo local sem depender de rede externa."""
    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
    conf = (
        SparkConf()
        .setAppName(app_name)
        .setMaster("local[*]")
        .set("spark.ui.enabled", "false")
    )
    sc = SparkContext.getOrCreate(conf=conf)
    sc.setLogLevel("ERROR")
    return sc


def run_rdd(input_path: str | Path, output_path: str | Path) -> None:
    """Executa o estágio rdd: lê events.jsonl, soma compras por usuário e grava CSV."""
    sc = create_spark_context()
    try:
        sorted_totals = (
            sc.textFile(str(input_path))
            .map(lambda line: line.strip())
            .filter(lambda line: bool(line))
            .map(json.loads)
            .filter(lambda rec: rec.get("event_type") == "purchase")
            .map(lambda rec: (int(rec["user_id"]), float(rec["price"])))
            .reduceByKey(lambda a, b: a + b)
            .sortBy(lambda item: item[0], ascending=True)
            .collect()
        )

        out_file = Path(output_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)
        with out_file.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter=",", lineterminator="\n")
            writer.writerow(["user_id", "revenue"])
            for user_id, total in sorted_totals:
                writer.writerow([user_id, f"{total:.2f}"])
    finally:
        sc.stop()