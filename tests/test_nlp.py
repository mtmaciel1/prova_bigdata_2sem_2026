import json
from src.nlp import run_nlp


def test_nlp_sentimentos_e_empate_zero(tmp_path):
    entrada = tmp_path / "reviews.jsonl"
    saida = tmp_path / "sentiment.csv"

    linhas = [
        {"review_id": "rev-000000000002", "text": "sem palavras da lista aqui"},
        {"review_id": "rev-000000000000", "text": "otima qualidade rapida"},
        {"review_id": "rev-000000000003", "text": "otima mas quebrou"},
        {"review_id": "rev-000000000001", "text": "ruim com defeito"},
    ]
    entrada.write_text(
        "\n".join(json.dumps(item) for item in linhas) + "\n",
        encoding="utf-8",
    )

    run_nlp(entrada, saida)

    conteudo = saida.read_bytes()
    assert b"\r\n" not in conteudo
    assert conteudo.decode("utf-8") == (
        "review_id,tokens,sentiment\n"
        "rev-000000000000,3,pos\n"
        "rev-000000000001,3,neg\n"
        "rev-000000000002,5,neu\n"
        "rev-000000000003,3,neu\n"
    )