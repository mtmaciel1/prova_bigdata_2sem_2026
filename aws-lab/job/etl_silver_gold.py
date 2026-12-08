import argparse
from datetime import datetime, timezone
from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F
from pyspark.sql import types as T

VALID_EVENT_TYPES = ("view", "add_to_cart", "purchase")
VALID_CATEGORIES = ("eletronicos", "livros", "casa", "esporte", "moda")
EVENT_ID_REGEX = r"^evt-\d{12}$"
REQUIRED_EVENT_COLS = ["event_id", "user_id", "product_id", "event_type", "price", "ts"]
REQUIRED_PRODUCT_COLS = ["product_id", "category", "brand", "price", "title"]

EVENT_RAW_SCHEMA = T.StructType([
    T.StructField("event_id", T.StringType(), True),
    T.StructField("user_id", T.StringType(), True),
    T.StructField("product_id", T.StringType(), True),
    T.StructField("event_type", T.StringType(), True),
    T.StructField("price", T.StringType(), True),
    T.StructField("ts", T.StringType(), True),
])

PRODUCT_RAW_SCHEMA = T.StructType([
    T.StructField("product_id", T.StringType(), True),
    T.StructField("category", T.StringType(), True),
    T.StructField("brand", T.StringType(), True),
    T.StructField("price", T.StringType(), True),
    T.StructField("title", T.StringType(), True),
])


def parse_args():
    parser = argparse.ArgumentParser(description="Job ETL Silver e Gold - aws-lab")
    parser.add_argument("--input-events", required=True, help="Caminho de entrada de events.jsonl")
    parser.add_argument("--input-products", required=True, help="Caminho de entrada de products.json")
    parser.add_argument("--output-silver", required=True, help="Diretorio base de saida da camada silver")
    parser.add_argument("--output-quarantine", required=True, help="Diretorio base de saida da quarentena")
    parser.add_argument("--output-gold", required=True, help="Diretorio base de saida da camada gold")
    args, _ = parser.parse_known_args()
    return args


def build_spark():
    spark = SparkSession.builder.appName("mercadofacil-silver-gold").getOrCreate()
    spark.conf.set("spark.sql.session.timeZone", "UTC")
    return spark


def validate_schema_from_fields(field_names, required_cols, dataset_name):
    missing = [c for c in required_cols if c not in field_names]
    if missing:
        raise ValueError(f"Schema invalido em {dataset_name}: colunas ausentes em todo o arquivo {missing}")


def check_event_schema(spark, input_path):
    inferred_df = spark.read.json(input_path)
    if inferred_df.rdd.isEmpty():
        return
    validate_schema_from_fields(set(inferred_df.schema.fieldNames()), REQUIRED_EVENT_COLS, "events")


def check_product_schema(spark, input_path):
    inferred_df = spark.read.option("multiLine", "true").json(input_path)
    if inferred_df.rdd.isEmpty():
        return
    validate_schema_from_fields(set(inferred_df.schema.fieldNames()), REQUIRED_PRODUCT_COLS, "products")


def process_events(spark, input_path, output_silver, output_quarantine, dt_processamento):
    check_event_schema(spark, input_path)

    non_empty_raw_df = spark.read.text(input_path).filter(F.trim(F.col("value")) != "").cache()
    raw_count = non_empty_raw_df.count()

    parsed_df = non_empty_raw_df.select(
        F.col("value").alias("raw_line"),
        F.from_json(F.col("value"), EVENT_RAW_SCHEMA).alias("data"),
    )

    malformed_df = parsed_df.filter(F.col("data").isNull()).select(
        F.lit(None).cast("string").alias("event_id"),
        F.lit(None).cast("string").alias("user_id"),
        F.lit(None).cast("string").alias("product_id"),
        F.lit(None).cast("string").alias("event_type"),
        F.lit(None).cast("string").alias("price"),
        F.lit(None).cast("string").alias("ts"),
        F.col("raw_line"),
        F.lit("schema_ou_tipo_invalido").alias("motivo_rejeicao"),
        F.lit(dt_processamento).alias("dt_processamento"),
    )

    typed_df = parsed_df.filter(F.col("data").isNotNull()).select(
        F.col("raw_line"),
        F.trim(F.col("data.event_id")).alias("event_id_raw"),
        F.trim(F.col("data.user_id")).alias("user_id_raw"),
        F.trim(F.col("data.product_id")).alias("product_id_raw"),
        F.lower(F.trim(F.col("data.event_type"))).alias("event_type_norm"),
        F.trim(F.col("data.price")).alias("price_raw"),
        F.trim(F.col("data.ts")).alias("ts_raw"),
    ).withColumn(
        "user_id_num",
        F.when(F.col("user_id_raw").rlike(r"^-?\d+$"), F.col("user_id_raw").cast("bigint")),
    ).withColumn(
        "product_id_num",
        F.when(F.col("product_id_raw").rlike(r"^-?\d+$"), F.col("product_id_raw").cast("bigint")),
    ).withColumn(
        "price_num",
        F.col("price_raw").cast("double"),
    ).withColumn(
        "ts_num",
        F.when(F.col("ts_raw").rlike(r"^-?\d+$"), F.col("ts_raw").cast("bigint")),
    )

    r1 = F.when(
        F.col("event_id_raw").isNull() | (F.col("event_id_raw") == "") | (~F.col("event_id_raw").rlike(EVENT_ID_REGEX)),
        F.lit("event_id_invalido"),
    )
    r2 = F.when(
        F.col("event_type_norm").isNull() | (F.col("event_type_norm") == "") | (~F.col("event_type_norm").isin(*VALID_EVENT_TYPES)),
        F.lit("event_type_invalido"),
    )
    r3 = F.when(
        F.col("ts_num").isNull() | (F.col("ts_num") <= 0),
        F.lit("ts_invalido"),
    )
    r4 = F.when(
        F.col("user_id_num").isNull() | (F.col("user_id_num") <= 0),
        F.lit("user_id_invalido"),
    )
    r5 = F.when(
        F.col("product_id_num").isNull() | (F.col("product_id_num") <= 0),
        F.lit("product_id_invalido"),
    )
    r6 = F.when(
        F.col("price_num").isNull() | F.isnan(F.col("price_num")) | (F.col("price_num") <= 0.0),
        F.lit("preco_invalido"),
    )

    checked_df = typed_df.withColumn(
        "motivo_row",
        F.concat_ws(";", r1, r2, r3, r4, r5, r6),
    )

    row_invalid_df = checked_df.filter(F.col("motivo_row") != "").select(
        F.col("event_id_raw").alias("event_id"),
        F.col("user_id_raw").alias("user_id"),
        F.col("product_id_raw").alias("product_id"),
        F.col("event_type_norm").alias("event_type"),
        F.col("price_raw").alias("price"),
        F.col("ts_raw").alias("ts"),
        F.col("raw_line"),
        F.col("motivo_row").alias("motivo_rejeicao"),
        F.lit(dt_processamento).alias("dt_processamento"),
    )

    row_valid_df = checked_df.filter(F.col("motivo_row") == "").select(
        F.col("event_id_raw").alias("event_id"),
        F.col("user_id_num").cast("bigint").alias("user_id"),
        F.col("product_id_num").cast("bigint").alias("product_id"),
        F.col("event_type_norm").alias("event_type"),
        F.col("price_num").cast("double").alias("price"),
        F.col("ts_num").cast("bigint").alias("ts"),
    )

    dedup_win = Window.partitionBy("event_id").orderBy(
        F.col("ts").desc(),
        F.col("price").desc(),
        F.col("product_id").asc(),
    )
    ranked_df = row_valid_df.withColumn("_rn", F.row_number().over(dedup_win))

    silver_events_df = (
        ranked_df.filter(F.col("_rn") == 1)
        .drop("_rn")
        .withColumn("dt", F.date_format(F.from_unixtime(F.col("ts"), "yyyy-MM-dd HH:mm:ss"), "yyyy-MM-dd"))
        .cache()
    )

    dup_quarantine_df = ranked_df.filter(F.col("_rn") > 1).drop("_rn").select(
        F.col("event_id"),
        F.col("user_id").cast("string").alias("user_id"),
        F.col("product_id").cast("string").alias("product_id"),
        F.col("event_type"),
        F.col("price").cast("string").alias("price"),
        F.col("ts").cast("string").alias("ts"),
        F.lit(None).cast("string").alias("raw_line"),
        F.lit("event_id_duplicado").alias("motivo_rejeicao"),
        F.lit(dt_processamento).alias("dt_processamento"),
    )

    quarantine_events_df = malformed_df.unionByName(row_invalid_df).unionByName(dup_quarantine_df).cache()

    silver_events_df.write.mode("overwrite").partitionBy("dt").parquet(f"{output_silver}/events")
    quarantine_events_df.write.mode("overwrite").parquet(f"{output_quarantine}/events")

    non_empty_raw_df.unpersist()
    return raw_count, silver_events_df, quarantine_events_df


def process_products(spark, input_path, output_silver, output_quarantine, dt_processamento):
    check_product_schema(spark, input_path)

    exploded_df = (
        spark.read.option("multiLine", "true")
        .schema(PRODUCT_RAW_SCHEMA)
        .json(input_path)
        .select(F.struct("*").alias("p"))
        .cache()
    )
    raw_count = exploded_df.count()

    malformed_df = exploded_df.filter(F.col("p").isNull()).select(
        F.lit(None).cast("string").alias("product_id"),
        F.lit(None).cast("string").alias("category"),
        F.lit(None).cast("string").alias("brand"),
        F.lit(None).cast("string").alias("price"),
        F.lit(None).cast("string").alias("title"),
        F.lit("elemento_json_nulo_ou_invalido").alias("raw_line"),
        F.lit("schema_ou_tipo_invalido").alias("motivo_rejeicao"),
        F.lit(dt_processamento).alias("dt_processamento"),
    )

    typed_df = exploded_df.filter(F.col("p").isNotNull()).select(
        F.trim(F.col("p.product_id")).alias("product_id_raw"),
        F.lower(F.trim(F.col("p.category"))).alias("category_norm"),
        F.trim(F.col("p.brand")).alias("brand_raw"),
        F.trim(F.col("p.price")).alias("price_raw"),
        F.trim(F.col("p.title")).alias("title_raw"),
    ).withColumn(
        "product_id_num",
        F.when(F.col("product_id_raw").rlike(r"^-?\d+$"), F.col("product_id_raw").cast("bigint")),
    ).withColumn(
        "price_num",
        F.col("price_raw").cast("double"),
    )

    r8 = F.when(
        F.col("product_id_num").isNull() | (F.col("product_id_num") <= 0),
        F.lit("product_id_invalido"),
    )
    r9 = F.when(
        F.col("category_norm").isNull() | (F.col("category_norm") == "") | (~F.col("category_norm").isin(*VALID_CATEGORIES)),
        F.lit("categoria_invalida"),
    )
    r10 = F.when(
        F.col("price_num").isNull() | F.isnan(F.col("price_num")) | (F.col("price_num") <= 0.0),
        F.lit("preco_invalido"),
    )

    checked_df = typed_df.withColumn("motivo_row", F.concat_ws(";", r8, r9, r10))

    row_invalid_df = checked_df.filter(F.col("motivo_row") != "").select(
        F.col("product_id_raw").alias("product_id"),
        F.col("category_norm").alias("category"),
        F.col("brand_raw").alias("brand"),
        F.col("price_raw").alias("price"),
        F.col("title_raw").alias("title"),
        F.lit(None).cast("string").alias("raw_line"),
        F.col("motivo_row").alias("motivo_rejeicao"),
        F.lit(dt_processamento).alias("dt_processamento"),
    )

    row_valid_df = checked_df.filter(F.col("motivo_row") == "").select(
        F.col("product_id_num").cast("bigint").alias("product_id"),
        F.col("category_norm").alias("category"),
        F.col("brand_raw").alias("brand"),
        F.col("price_num").cast("double").alias("price"),
        F.col("title_raw").alias("title"),
    )

    prod_win = Window.partitionBy("product_id").orderBy(
        F.col("price").desc(),
        F.col("title").asc(),
    )
    ranked_df = row_valid_df.withColumn("_rn", F.row_number().over(prod_win))

    silver_products_df = ranked_df.filter(F.col("_rn") == 1).drop("_rn").cache()

    dup_quarantine_df = ranked_df.filter(F.col("_rn") > 1).drop("_rn").select(
        F.col("product_id").cast("string").alias("product_id"),
        F.col("category"),
        F.col("brand"),
        F.col("price").cast("string").alias("price"),
        F.col("title"),
        F.lit(None).cast("string").alias("raw_line"),
        F.lit("product_id_duplicado").alias("motivo_rejeicao"),
        F.lit(dt_processamento).alias("dt_processamento"),
    )

    quarantine_products_df = malformed_df.unionByName(row_invalid_df).unionByName(dup_quarantine_df).cache()

    silver_products_df.write.mode("overwrite").parquet(f"{output_silver}/products")
    quarantine_products_df.write.mode("overwrite").parquet(f"{output_quarantine}/products")

    exploded_df.unpersist()
    return raw_count, silver_products_df, quarantine_products_df


def build_gold(silver_events_df, silver_products_df, output_gold):
    enriched_df = silver_events_df.join(
        silver_products_df.select("product_id", "category", "title"),
        on="product_id",
        how="inner",
    )

    receita_categoria_df = (
        enriched_df.filter(F.col("event_type") == "purchase")
        .groupBy("category")
        .agg(
            F.round(F.sum("price"), 2).alias("receita_total"),
            F.count("*").alias("total_compras"),
        )
        .orderBy(F.col("receita_total").desc(), F.col("category").asc())
    )

    conversao_df = (
        enriched_df.groupBy("product_id", "category", "title")
        .agg(
            F.sum(F.when(F.col("event_type") == "view", 1).otherwise(0)).alias("views"),
            F.sum(F.when(F.col("event_type") == "add_to_cart", 1).otherwise(0)).alias("add_to_carts"),
            F.sum(F.when(F.col("event_type") == "purchase", 1).otherwise(0)).alias("purchases"),
        )
        .withColumn(
            "taxa_view_carrinho",
            F.when(F.col("views") > 0, F.round(F.col("add_to_carts") / F.col("views"), 4)).otherwise(F.lit(0.0)),
        )
        .withColumn(
            "taxa_carrinho_compra",
            F.when(F.col("add_to_carts") > 0, F.round(F.col("purchases") / F.col("add_to_carts"), 4)).otherwise(F.lit(0.0)),
        )
        .withColumn(
            "taxa_view_compra",
            F.when(F.col("views") > 0, F.round(F.col("purchases") / F.col("views"), 4)).otherwise(F.lit(0.0)),
        )
        .orderBy(F.col("purchases").desc(), F.col("views").desc(), F.col("product_id").asc())
    )

    receita_categoria_df.write.mode("overwrite").parquet(f"{output_gold}/receita_por_categoria")
    conversao_df.write.mode("overwrite").parquet(f"{output_gold}/conversao_produto_categoria")


def main():
    args = parse_args()
    spark = build_spark()
    dt_processamento = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    raw_events_cnt, silver_events_df, q_events_df = process_events(
        spark,
        args.input_events,
        args.output_silver,
        args.output_quarantine,
        dt_processamento,
    )
    raw_products_cnt, silver_products_df, q_products_df = process_products(
        spark,
        args.input_products,
        args.output_silver,
        args.output_quarantine,
        dt_processamento,
    )
    build_gold(silver_events_df, silver_products_df, args.output_gold)

    silver_events_cnt = silver_events_df.count()
    q_events_cnt = q_events_df.count()
    if raw_events_cnt != silver_events_cnt + q_events_cnt:
        raise RuntimeError(
            f"Conservacao violada em events: raw={raw_events_cnt}, silver={silver_events_cnt}, quarentena={q_events_cnt}"
        )

    silver_products_cnt = silver_products_df.count()
    q_products_cnt = q_products_df.count()
    if raw_products_cnt != silver_products_cnt + q_products_cnt:
        raise RuntimeError(
            f"Conservacao violada em products: raw={raw_products_cnt}, silver={silver_products_cnt}, quarentena={q_products_cnt}"
        )

    print(f"EVENTS -> raw={raw_events_cnt}, silver={silver_events_cnt}, quarentena={q_events_cnt}")
    print(f"PRODUCTS -> raw={raw_products_cnt}, silver={silver_products_cnt}, quarentena={q_products_cnt}")

    spark.stop()


if __name__ == "__main__":
    main()