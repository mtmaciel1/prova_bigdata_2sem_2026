import csv
from pathlib import Path

import pandas as pd


def run_dw(input_path: str | Path, output_path: str | Path) -> None:
    """Executa o estágio dw: seleciona até 5 categorias por receita e gera top_categories.csv."""
    in_file = Path(input_path)
    df = pd.read_csv(in_file, encoding="utf-8", dtype={"category": str, "revenue": str})

    expected_cols = ["category", "revenue"]
    if list(df.columns) != expected_cols:
        raise ValueError(
            f"Cabecalho invalido em {in_file}: esperado {expected_cols}, obtido {list(df.columns)}"
        )

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    if df.empty:
        with out_file.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter=",", lineterminator="\n")
            writer.writerow(["category", "revenue", "rank"])
        return

    df = df.dropna(subset=["category"]).copy()
    df["category"] = df["category"].astype(str).str.strip()
    df = df[df["category"] != ""].copy()

    if df.empty:
        with out_file.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter=",", lineterminator="\n")
            writer.writerow(["category", "revenue", "rank"])
        return

    df["revenue_num"] = df["revenue"].astype(str).str.strip().astype(float)

    ordered = (
        df.sort_values(
            by=["revenue_num", "category"],
            ascending=[False, True],
            kind="mergesort",
        )
        .head(5)
        .reset_index(drop=True)
    )

    with out_file.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter=",", lineterminator="\n")
        writer.writerow(["category", "revenue", "rank"])
        for idx, row in ordered.iterrows():
            rank_pos = idx + 1
            category = row["category"]
            revenue_fmt = f"{float(row['revenue_num']):.2f}"
            writer.writerow([category, revenue_fmt, rank_pos])