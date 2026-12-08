import json
from pathlib import Path
from typing import Any

FIELD_ORDER = ["product_id", "category", "brand", "price", "title"]


class DocumentCollection:
    """Representa uma coleção de documentos JSON em memória."""

    def __init__(self, documents: list[dict[str, Any]] | None = None) -> None:
        self.documents: list[dict[str, Any]] = list(documents) if documents else []

    def aggregate(self, group_field: str) -> dict[str, int]:
        """Executa uma agregação estilo pipeline ($group por campo + contagem)."""
        counts: dict[str, int] = {}
        for doc in self.documents:
            key = str(doc[group_field])
            counts[key] = counts.get(key, 0) + 1
        return dict(sorted(counts.items(), key=lambda item: item[0]))


def parse_catalog(raw_json: str) -> list[dict[str, Any]]:
    """Converte o JSON do catálogo em documentos normalizados na ordem oficial."""
    items = json.loads(raw_json)
    normalized: list[dict[str, Any]] = []
    for item in items:
        doc: dict[str, Any] = {}
        for key in FIELD_ORDER:
            if key in item:
                val = item[key]
                if key == "product_id":
                    doc["product_id"] = int(val)
                elif key == "price":
                    doc["price"] = float(val)
                else:
                    doc[key] = val
        for key, val in item.items():
            if key not in FIELD_ORDER:
                doc[key] = val
        normalized.append(doc)
    return normalized


def format_catalog(documents: list[dict[str, Any]]) -> str:
    """Serializa a coleção de documentos preservando a ordem das chaves."""
    ordered_docs = [
        {key: doc[key] for key in FIELD_ORDER if key in doc}
        | {k: v for k, v in doc.items() if k not in FIELD_ORDER}
        for doc in documents
    ]
    return json.dumps(ordered_docs, ensure_ascii=False, indent=2)


def run_nosql(input_path: str | Path, output_path: str | Path) -> None:
    """Executa o estágio nosql lendo products.json e gravando catalog_query.json."""
    raw_text = Path(input_path).read_text(encoding="utf-8")
    docs = parse_catalog(raw_text)
    collection = DocumentCollection(docs)
    result = collection.aggregate("category")

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with out_file.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, sort_keys=True, indent=2)
        f.write("\n")