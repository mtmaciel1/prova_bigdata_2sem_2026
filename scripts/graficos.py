from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

SAIDA_DIR = Path("saida")
IMG_DIR = Path("docs/img")
IMG_DIR.mkdir(parents=True, exist_ok=True)


def plot_receita_por_categoria() -> None:
    df = pd.read_csv(SAIDA_DIR / "revenue_by_category.csv")
    df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce").fillna(0.0)
    df = df.sort_values("revenue", ascending=True)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.barh(df["category"].astype(str), df["revenue"], color="#2b6cb0")
    ax.set_title("Qual categoria gerou maior receita absoluta na amostra (R$)?")
    ax.set_xlabel("Receita total (R$)")
    ax.set_ylabel("Categoria")
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    max_val = df["revenue"].max()
    ax.set_xlim(0, max_val * 1.18)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + max_val * 0.02, bar.get_y() + bar.get_height() / 2, f"R$ {w:,.2f}", va="center", fontsize=9)

    fig.savefig(IMG_DIR / "receita_por_categoria.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_concentracao_receita() -> None:
    df = pd.read_csv(SAIDA_DIR / "dashboard_dataset.csv")
    df["pct_share"] = pd.to_numeric(df["pct_share"], errors="coerce").fillna(0.0)
    df = df.sort_values("pct_share", ascending=True)
    top2 = df.sort_values("pct_share", ascending=False).head(2)["pct_share"].sum()

    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.barh(df["category"].astype(str), df["pct_share"], color="#2f855a")
    ax.set_title(f"Qual o grau de concentração da receita? (Top 2 = {top2:.2f}% na amostra)")
    ax.set_xlabel("Participação na receita (%)")
    ax.set_ylabel("Categoria")
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    max_val = df["pct_share"].max()
    ax.set_xlim(0, max_val * 1.2)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + max_val * 0.02, bar.get_y() + bar.get_height() / 2, f"{w:.2f}%", va="center", fontsize=9)

    fig.savefig(IMG_DIR / "participacao_receita.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    plot_receita_por_categoria()
    plot_concentracao_receita()
