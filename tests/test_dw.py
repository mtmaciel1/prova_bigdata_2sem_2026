import pytest

from src.dw import run_dw


def test_dw_sete_categorias_empate_numerico_e_casas_decimais(tmp_path):
    entrada = tmp_path / "revenue_by_category.csv"
    saida = tmp_path / "top_categories.csv"

    entrada.write_text(
        "category,revenue\n"
        "z_empate_b,50.00\n"
        "a_empate_a,50.00\n"
        "dez_int,10.10\n"
        "dez_exato,10.00\n"
        "nove_meio,9.50\n"
        "baixa_1,4.00\n"
        "baixa_2,1.25\n",
        encoding="utf-8",
    )

    run_dw(entrada, saida)

    raw_bytes = saida.read_bytes()
    assert b"\r\n" not in raw_bytes
    assert raw_bytes.decode("utf-8") == (
        "category,revenue,rank\n"
        "a_empate_a,50.00,1\n"
        "z_empate_b,50.00,2\n"
        "dez_int,10.10,3\n"
        "dez_exato,10.00,4\n"
        "nove_meio,9.50,5\n"
    )


def test_dw_menos_de_cinco_categorias(tmp_path):
    entrada = tmp_path / "revenue_by_category.csv"
    saida = tmp_path / "top_categories.csv"

    entrada.write_text(
        "category,revenue\n"
        "games,120.40\n"
        "casa,310.00\n"
        "esportes,75.50\n",
        encoding="utf-8",
    )

    run_dw(entrada, saida)

    raw_bytes = saida.read_bytes()
    assert b"\r\n" not in raw_bytes
    assert raw_bytes.decode("utf-8") == (
        "category,revenue,rank\n"
        "casa,310.00,1\n"
        "games,120.40,2\n"
        "esportes,75.50,3\n"
    )


def test_dw_apenas_cabecalho_e_cabecalho_invalido(tmp_path):
    vazio = tmp_path / "vazio.csv"
    saida_vazia = tmp_path / "top_vazio.csv"
    vazio.write_text("category,revenue\n", encoding="utf-8")

    run_dw(vazio, saida_vazia)
    assert saida_vazia.read_bytes().decode("utf-8") == "category,revenue,rank\n"

    invalido = tmp_path / "invalido.csv"
    saida_invalida = tmp_path / "top_invalido.csv"
    invalido.write_text("cat,receita\nlivros,10.00\n", encoding="utf-8")

    with pytest.raises(ValueError):
        run_dw(invalido, saida_invalida)