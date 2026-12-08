from src.wordcount import run_wordcount


def test_wordcount_empate_e_caixa(tmp_path):
    entrada = tmp_path / "titles.txt"
    saida = tmp_path / "wordcount.csv"

    entrada.write_text(
        "Bola bola casa\ncasa sol bola\nBola sol\nlua\n",
        encoding="utf-8",
    )

    run_wordcount(entrada, saida)

    assert saida.exists()
    conteudo = saida.read_bytes()
    assert b"\r\n" not in conteudo
    assert conteudo.decode("utf-8") == (
        "word,count\n"
        "Bola,2\n"
        "bola,2\n"
        "casa,2\n"
        "sol,2\n"
        "lua,1\n"
    )