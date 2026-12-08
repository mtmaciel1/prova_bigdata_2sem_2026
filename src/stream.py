import csv
import shutil
import tempfile
from pathlib import Path

from pyspark.sql import functions as F
from pyspark.sql.types import StringType, StructField, StructType

from src.sql import get_spark_session


def run_stream(input_path: str | Path, output_path: str | Path) -> None:
    """Executa o estágio stream com Spark Structured Streaming e gera event_counts.csv."""
    in_file = Path(input_path)
    if not in_file.exists():
        raise FileNotFoundError(f"Arquivo obrigatorio ausente: {in_file}")

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    schema = StructType(
        [
            StructField("event_type", StringType(), nullable=True),
        ]
    )

    spark = get_spark_session("mercadofacil-stream")

    with tempfile.TemporaryDirectory(prefix="stream_src_") as src_tmp, tempfile.TemporaryDirectory(
        prefix="stream_chk_"
    ) as chk_tmp:
        shutil.copy2(in_file, Path(src_tmp) / in_file.name)

        stream_df = (
            spark.readStream.schema(schema)
            .option("maxFilesPerTrigger", 1)
            .json(src_tmp)
        )

        counts_df = (
            stream_df.filter(F.col("event_type").isNotNull() & (F.trim(F.col("event_type")) != ""))
            .withColumn("event_type", F.trim(F.col("event_type")))
            .groupBy("event_type")
            .count()
            .orderBy(F.col("event_type").asc())
        )

        query = (
            counts_df.writeStream.format("memory")
            .queryName("event_counts_view")
            .outputMode("complete")
            .option("checkpointLocation", chk_tmp)
            .trigger(availableNow=True)
            .start()
        )
        query.awaitTermination()

        result_df = spark.sql("SELECT event_type, count FROM event_counts_view ORDER BY event_type ASC")
        rows = result_df.collect()

    with out_file.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter=",", lineterminator="\n")
        writer.writerow(["event_type", "count"])
        for row in rows:
            writer.writerow([str(row["event_type"]), int(row["count"])])