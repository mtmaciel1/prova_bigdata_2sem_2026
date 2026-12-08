import csv
from pathlib import Path

import pandas as pd


def run_viz(input_path: str | Path, output_path: str | Path) -> None:
    """Executa o estágio viz: calcula participação percentual e gera dashboard_dataset.csv."""
    in_file = Path(input_path)
    df = pd.read_csv(
        in_file,
        encoding="utf-8",
        dtype={"category": str, "revenue": str, "rank": str},
    )

    expected_cols = ["category", "revenue", "rank"]
    if list(df.columns) != expected_cols:
        raise ValueError(
            f"Cabecalho invalido em {in_file}: esperado {expected_cols}, obtido {list(df.columns)}"
        )

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    if df.empty:
        with out_file.open("w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter=",", lineterminator="\n")
            writer.writerow(["category", "revenue", "rank", "pct_share"])
        return

    df = df.copy()
    df["category"] = df["category"].astype(str).str.strip()
    df["revenue_num"] = df["revenue"].astype(str).str.strip().astype(float)
    df["rank_int"] = df["rank"].astype(str).str.strip().astype(int)

    ordered = df.sort_values(by=["rank_int"], ascending=[True], kind="mergesort").reset_index(
        drop=True
    )
    total_revenue = float(ordered["revenue_num"].sum())

    with out_file.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter=",", lineterminator="\n")
        writer.writerow(["category", "revenue", "rank", "pct_share"])
        for _, row in ordered.iterrows():
            category = row["category"]
            revenue_fmt = f"{float(row['revenue_num']):.2f}"
            rank_val = int(row["rank_int"])
            if total_revenue == 0.0:
                pct_share_fmt = "0.00"
            else:
                pct_share = (float(row["revenue_num"]) / total_revenue) * 100.0
                pct_share_fmt = f"{pct_share:.2f}"
            writer.writerow([category, revenue_fmt, rank_val, pct_share_fmt])