import json
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import pytest

from src.api import create_server


@pytest.fixture
def api_server(tmp_path):
    data_dir = tmp_path / "api_in"
    data_dir.mkdir()

    (data_dir / "pipeline_summary.json").write_text(
        json.dumps(
            {
                "categorias_ranqueadas": ["eletrônicos", "livros"],
                "event_counts": {"view": 10, "purchase": 2},
                "ml_accuracy": 0.9,
                "products_por_categoria": {"eletrônicos": 3, "livros": 2},
                "sentiment_counts": {"neg": 0, "neu": 1, "pos": 1},
                "top_category": "eletrônicos",
                "usuarios_com_receita": 2,
            }
        ),
        encoding="utf-8",
    )
    # Deliberadamente fora de ordem alfabética para testar ordenação por category
    (data_dir / "revenue_by_category.csv").write_text(
        "category,revenue\nlivros,80.50\neletrônicos,150.00\n",
        encoding="utf-8",
    )
    (data_dir / "top_categories.csv").write_text(
        "category,revenue,rank\neletrônicos,150.00,1\nlivros,80.50,2\n",
        encoding="utf-8",
    )
    # Deliberadamente fora de ordem de rank para testar ordenação por rank
    (data_dir / "dashboard_dataset.csv").write_text(
        "category,revenue,rank,pct_share\nlivros,80.50,2,34.92\neletrônicos,150.00,1,65.08\n",
        encoding="utf-8",
    )

    server = create_server(data_dir, host="127.0.0.1", port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_port}"

    try:
        yield base_url
    finally:
        server.shutdown()
        server.server_close()


def _http_get(url: str) -> tuple[int, dict[str, str], bytes]:
    with urllib.request.urlopen(url, timeout=5) as resp:
        return resp.status, dict(resp.headers), resp.read()


def _http_method(url: str, method: str) -> tuple[int, bytes]:
    req = urllib.request.Request(url, method=method, data=b"")
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def test_api_endpoints_formato_tipos_e_ordenacao(api_server):
    status, headers, body = _http_get(f"{api_server}/health?x=1")
    assert status == 200
    assert "application/json" in headers.get("Content-Type", "")
    assert int(headers.get("Content-Length", "0")) == len(body)
    assert json.loads(body.decode("utf-8")) == {"status": "ok"}

    status, _, body = _http_get(f"{api_server}/resumo/")
    assert status == 200
    resumo = json.loads(body.decode("utf-8"))
    assert resumo["top_category"] == "eletrônicos"

    status, _, body = _http_get(f"{api_server}/receita-por-categoria")
    assert status == 200
    rev_list = json.loads(body.decode("utf-8"))
    assert isinstance(rev_list, list)
    assert [item["category"] for item in rev_list] == ["eletrônicos", "livros"]
    assert all(isinstance(item["revenue"], str) for item in rev_list)
    assert rev_list[0]["revenue"] == "150.00"

    status, _, body = _http_get(f"{api_server}/receita-por-categoria/eletr%C3%B4nicos")
    assert status == 200
    item = json.loads(body.decode("utf-8"))
    assert item == {"category": "eletrônicos", "revenue": "150.00"}
    assert isinstance(item["revenue"], str)

    status, _, body = _http_get(f"{api_server}/top-categorias")
    assert status == 200
    top_list = json.loads(body.decode("utf-8"))
    assert isinstance(top_list, list)
    assert [row["rank"] for row in top_list] == [1, 2]
    assert all(isinstance(row["rank"], int) for row in top_list)
    assert all(
        isinstance(row["revenue"], str) and isinstance(row["pct_share"], str)
        for row in top_list
    )
    assert top_list[0]["category"] == "eletrônicos"
    assert top_list[0]["pct_share"] == "65.08"


def test_api_404_e_405(api_server):
    code_cat_404, _ = _http_method(
        f"{api_server}/receita-por-categoria/inexistente", "GET"
    )
    assert code_cat_404 == 404

    code_path_404, _ = _http_method(f"{api_server}/nao-existe", "GET")
    assert code_path_404 == 404

    code_post_404, _ = _http_method(f"{api_server}/nao-existe", "POST")
    assert code_post_404 == 404

    code_post_405, raw_405 = _http_method(f"{api_server}/health", "POST")
    assert code_post_405 == 405
    assert "erro" in json.loads(raw_405.decode("utf-8"))


def test_api_requisicoes_concorrentes(api_server):
    urls = [
        f"{api_server}/health",
        f"{api_server}/resumo",
        f"{api_server}/receita-por-categoria",
        f"{api_server}/receita-por-categoria/livros",
        f"{api_server}/top-categorias",
    ] * 4

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(_http_get, urls))

    assert len(results) == len(urls)
    assert all(status == 200 for status, _, _ in results)