import pytest

from src.viz import run_viz


def test_viz_tres_categorias_iguais_e_soma_99_99(tmp_path):
    entrada = tmp_path / "top_categories.csv"
    saida = tmp_path / "dashboard_dataset.csv"

    entrada.write_text(
        "category,revenue,rank\n"
        "cat_c,10.00,3\n"
        "cat_a,10.00,1\n"
        "cat_b,10.00,2\n",
        encoding="utf-8",
    )

    run_viz(entrada, saida)

    raw_bytes = saida.read_bytes()
    assert b"\r\n" not in raw_bytes
    assert raw_bytes.decode("utf-8") == (
        "category,revenue,rank,pct_share\n"
        "cat_a,10.00,1,33.33\n"
        "cat_b,10.00,2,33.33\n"
        "cat_c,10.00,3,33.33\n"
    )


def test_viz_soma_zero_sem_divisao_por_zero(tmp_path):
    entrada = tmp_path / "top_categories.csv"
    saida = tmp_path / "dashboard_dataset.csv"

    entrada.write_text(
        "category,revenue,rank\n"
        "sem_venda_1,0.00,1\n"
        "sem_venda_2,0.00,2\n",
        encoding="utf-8",
    )

    run_viz(entrada, saida)

    raw_bytes = saida.read_bytes()
    assert b"\r\n" not in raw_bytes
    assert raw_bytes.decode("utf-8") == (
        "category,revenue,rank,pct_share\n"
        "sem_venda_1,0.00,1,0.00\n"
        "sem_venda_2,0.00,2,0.00\n"
    )


def test_viz_cabecalho_invalido(tmp_path):
    entrada = tmp_path / "invalido.csv"
    saida = tmp_path / "dashboard_dataset.csv"

    entrada.write_text("categoria,receita,posicao\nlivros,10.00,1\n", encoding="utf-8")

    with pytest.raises(ValueError):
        run_viz(entrada, saida)