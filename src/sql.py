import csv
from pathlib import Path

from pyspark.sql import SparkSession

from src.rdd import create_spark_context


def get_spark_session(app_name: str = "mercadofacil-sql") -> SparkSession:
    """Cria a SparkSession reaproveitando a configuração local do SparkContext."""
    sc = create_spark_context(app_name=app_name)
    return SparkSession(sc)


def run_sql(input_dir: str | Path, output_path: str | Path) -> None:
    """Executa o estágio sql: junta events.parquet e products.parquet e gera CSV por categoria."""
    in_path = Path(input_dir)
    events_file = in_path / "events.parquet"
    products_file = in_path / "products.parquet"

    if not events_file.exists():
        raise FileNotFoundError(f"Arquivo obrigatorio ausente: {events_file}")
    if not products_file.exists():
        raise FileNotFoundError(f"Arquivo obrigatorio ausente: {products_file}")

    spark = get_spark_session()
    try:
        events_df = spark.read.parquet(str(events_file))
        products_df = spark.read.parquet(str(products_file))

        events_df.createOrReplaceTempView("events")
        products_df.createOrReplaceTempView("products")

        query = """
            SELECT
                p.category AS category,
                SUM(CAST(e.price AS DOUBLE)) AS total_revenue
            FROM events e
            INNER JOIN products p
                ON CAST(e.product_id AS BIGINT) = CAST(p.product_id AS BIGINT)
            WHERE e.event_type = 'purchase'
              AND p.category IS NOT NULL
            GROUP BY p.category
            ORDER BY p.category ASC
        """

        rows = spark.sql(query).collect()

        out_file = Path(output_path)
        out_file.parent.mkdir(parents=True, exist_ok=True)
        with out_file.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter=",", lineterminator="\n")
            writer.writerow(["category", "revenue"])
            for row in rows:
                category = str(row["category"])
                revenue = float(row["total_revenue"]) if row["total_revenue"] is not None else 0.0
                writer.writerow([category, f"{revenue:.2f}"])
    finally:
        spark.stop()