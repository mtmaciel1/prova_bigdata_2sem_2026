from src.stream import run_stream


def test_stream_tres_eventos_linha_vazia_e_idempotencia(tmp_path):
    entrada = tmp_path / "events.jsonl"
    saida_1 = tmp_path / "out1" / "event_counts.csv"
    saida_2 = tmp_path / "out2" / "event_counts.csv"

    
    entrada.write_text(
        '{"event_type": "view"}\n'
        '{"event_type": "click"}\n'
        '{"event_type": "view"}\n'
        '{"event_type": "purchase"}\n'
        '{"event_type": "click"}\n'
        '{"event_type": "view"}\n'
        "\n",
        encoding="utf-8",
    )

    run_stream(entrada, saida_1)
    run_stream(entrada, saida_2)

    esperado = (
        "event_type,count\n"
        "click,2\n"
        "purchase,1\n"
        "view,3\n"
    )

    for saida in (saida_1, saida_2):
        raw = saida.read_bytes()
        assert b"\r\n" not in raw
        assert raw.decode("utf-8") == esperado