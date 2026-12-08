import csv
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse


def _load_api_state(input_dir: str | Path) -> dict[str, Any]:
    src_dir = Path(input_dir)
    if not src_dir.exists() or not src_dir.is_dir():
        raise FileNotFoundError(f"Diretorio de entrada ausente: {src_dir}")

    summary_path = src_dir / "pipeline_summary.json"
    rev_cat_path = src_dir / "revenue_by_category.csv"
    top_cat_path = src_dir / "top_categories.csv"
    dash_path = src_dir / "dashboard_dataset.csv"

    for p in (summary_path, rev_cat_path, top_cat_path, dash_path):
        if not p.exists():
            raise FileNotFoundError(f"Arquivo obrigatorio ausente: {p}")

    summary_data = json.loads(summary_path.read_text(encoding="utf-8"))
    if not isinstance(summary_data, dict):
        raise ValueError("pipeline_summary.json invalido: esperado objeto JSON")

    revenue_by_category: list[dict[str, str]] = []
    with rev_cat_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if (
            not reader.fieldnames
            or "category" not in reader.fieldnames
            or "revenue" not in reader.fieldnames
        ):
            raise ValueError(
                "revenue_by_category.csv invalido: colunas obrigatorias ausentes"
            )
        for row in reader:
            cat = (row.get("category") or "").strip()
            rev = (row.get("revenue") or "").strip()
            if cat:
                revenue_by_category.append({"category": cat, "revenue": rev})

    revenue_by_category.sort(key=lambda r: r["category"])

    with top_cat_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if (
            not reader.fieldnames
            or "category" not in reader.fieldnames
            or "rank" not in reader.fieldnames
        ):
            raise ValueError("top_categories.csv invalido: colunas obrigatorias ausentes")
        for row in reader:
            cat = (row.get("category") or "").strip()
            rank_raw = (row.get("rank") or "").strip()
            if cat:
                int(rank_raw)

    top_categories: list[dict[str, Any]] = []
    with dash_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError("dashboard_dataset.csv invalido: cabecalho ausente")
        for row in reader:
            parsed: dict[str, Any] = {}
            for k, v in row.items():
                if k is None:
                    continue
                key = k.strip()
                val = (v or "").strip()
                if key == "rank" and val:
                    parsed[key] = int(val)
                else:
                    parsed[key] = val
            top_categories.append(parsed)

    top_categories.sort(key=lambda r: int(r.get("rank", 0)))

    return {
        "summary": summary_data,
        "revenue_by_category": revenue_by_category,
        "top_categories": top_categories,
    }


def _normalize_path(raw_path: str) -> str:
    parsed = urlparse(raw_path)
    path = unquote(parsed.path or "/")
    if len(path) > 1 and path.endswith("/"):
        path = path.rstrip("/")
    return path


KNOWN_PATHS = {
    "/health",
    "/resumo",
    "/receita-por-categoria",
    "/top-categorias",
}


def _is_known_route(path: str) -> bool:
    if path in KNOWN_PATHS:
        return True
    if path.startswith("/receita-por-categoria/"):
        remainder = path[len("/receita-por-categoria/") :]
        return len(remainder) > 0 and "/" not in remainder
    return False


class _ApiHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, server_address: tuple[str, int], state: dict[str, Any]) -> None:
        self.state = state
        super().__init__(server_address, _ApiRequestHandler)


class _ApiRequestHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _send_json(self, status_code: int, payload: Any) -> None:
        body = (
            json.dumps(payload, sort_keys=True, ensure_ascii=False) + "\n"
        ).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _handle_not_allowed(self) -> None:
        self._send_json(405, {"erro": "Metodo nao permitido"})

    def _handle_not_found(self, msg: str = "Recurso nao encontrado") -> None:
        self._send_json(404, {"erro": msg})

    def do_GET(self) -> None:
        path = _normalize_path(self.path)
        state: dict[str, Any] = self.server.state  # type: ignore[attr-defined]

        if path == "/health":
            self._send_json(200, {"status": "ok"})
            return

        if path == "/resumo":
            self._send_json(200, state["summary"])
            return

        if path == "/receita-por-categoria":
            self._send_json(200, state["revenue_by_category"])
            return

        if path.startswith("/receita-por-categoria/"):
            category_name = path[len("/receita-por-categoria/") :]
            if not category_name or "/" in category_name:
                self._handle_not_found("Categoria nao encontrada")
                return
            for item in state["revenue_by_category"]:
                if item["category"] == category_name:
                    self._send_json(200, item)
                    return
            self._handle_not_found("Categoria nao encontrada")
            return

        if path == "/top-categorias":
            self._send_json(200, state["top_categories"])
            return

        self._handle_not_found()

    def do_POST(self) -> None:
        path = _normalize_path(self.path)
        if _is_known_route(path):
            self._handle_not_allowed()
        else:
            self._handle_not_found()

    def do_PUT(self) -> None:
        path = _normalize_path(self.path)
        if _is_known_route(path):
            self._handle_not_allowed()
        else:
            self._handle_not_found()

    def do_DELETE(self) -> None:
        path = _normalize_path(self.path)
        if _is_known_route(path):
            self._handle_not_allowed()
        else:
            self._handle_not_found()


def create_server(
    input_dir: str | Path, host: str = "0.0.0.0", port: int = 8000
) -> _ApiHTTPServer:
    state = _load_api_state(input_dir)
    return _ApiHTTPServer((host, port), state)


def run_api(input_dir: str | Path, host: str = "0.0.0.0", port: int = 8000) -> None:
    """Carrega os artefatos na inicialização e inicia o servidor HTTP concorrente."""
    server = create_server(input_dir, host=host, port=port)
    try:
        server.serve_forever()
    finally:
        server.server_close()