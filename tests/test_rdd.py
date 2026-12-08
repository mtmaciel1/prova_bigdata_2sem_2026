import json

from src.rdd import run_rdd


def test_rdd_compras_filtro_e_arredondamento(tmp_path):
    entrada = tmp_path / "events.jsonl"
    saida = tmp_path / "revenue_by_user.csv"

    eventos = [
        {"user_id": 2, "event_type": "purchase", "price": 10.005},
        {"user_id": 10, "event_type": "purchase", "price": 5.20},
        {"user_id": 10, "event_type": "purchase", "price": 3.10},
        {"user_id": 5, "event_type": "view", "price": 99.00},
    ]
    entrada.write_text(
        "\n".join(json.dumps(ev) for ev in eventos) + "\n",
        encoding="utf-8",
    )

    run_rdd(entrada, saida)

    conteudo = saida.read_bytes()
    assert b"\r\n" not in conteudo
    assert conteudo.decode("utf-8") == (
        "user_id,revenue\n"
        "2,10.01\n"
        "10,8.30\n"
    )