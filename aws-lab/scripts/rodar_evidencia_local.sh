#!/usr/bin/env bash
set -euo pipefail

mkdir -p aws-lab/data/sujo_completo

python3 - <<'PY'
import json

events = [
    # Valido as 23:59:59 UTC (2024-01-01) -> particao dt=2024-01-01
    '{"event_id": "evt-000000000001", "user_id": 1001, "product_id": 2001, "event_type": "View", "price": 100.0, "ts": 1704153599}',
    # Duplicado mesmo event_id, ts menor (perde por ts)
    '{"event_id": "evt-000000000001", "user_id": 1001, "product_id": 2001, "event_type": "view", "price": 120.0, "ts": 1704153540}',
    # Duplicado mesmo event_id e mesmo ts, desempate por price maior e product_id menor
    '{"event_id": "evt-000000000002", "user_id": 1002, "product_id": 2002, "event_type": "purchase", "price": 95.0, "ts": 1704067260}',
    '{"event_id": "evt-000000000002", "user_id": 1002, "product_id": 2003, "event_type": "purchase", "price": 80.0, "ts": 1704067260}',
    # Combinacao de motivos (;)
    '{"event_id": "BAD_ID", "user_id": "abc", "product_id": -5, "event_type": "INVALID", "price": "-10.0", "ts": 0}',
    # Linha em branco (ignorada antes da conservacao)
    '',
    # JSON malformado
    '{json quebrado sem aspas',
]
with open("aws-lab/data/sujo_completo/events.jsonl", "w", encoding="utf-8") as f:
    f.write("\n".join(events) + "\n")

products = [
    {"product_id": 2001, "category": "eletronicos", "brand": "acme", "price": 100.0, "title": "item a"},
    {"product_id": 2002, "category": "livros", "brand": "globex", "price": 95.0, "title": "livro 1"},
    {"product_id": 2003, "category": "livros", "brand": "globex", "price": 80.0, "title": "livro 2"},
    # Duplicado product_id (menor price vai pra quarentena)
    {"product_id": 2002, "category": "livros", "brand": "globex", "price": 50.0, "title": "livro 1 oferta"},
    # Combinacao de motivos em products (;)
    {"product_id": 0, "category": "invalida", "brand": "x", "price": 0, "title": "ruim"},
]
with open("aws-lab/data/sujo_completo/products.json", "w", encoding="utf-8") as f:
    json.dump(products, f)
PY

set +e
spark-submit --master "local[*]" aws-lab/job/etl_silver_gold.py \
  --input-events aws-lab/data/sujo_completo/events.jsonl \
  --input-products aws-lab/data/sujo_completo/products.json \
  --output-silver aws-lab/data/saida_sujo_completo/silver \
  --output-quarantine aws-lab/data/saida_sujo_completo/quarentena \
  --output-gold aws-lab/data/saida_sujo_completo/gold \
  2>&1 | grep -E "EVENTS|PRODUCTS|Error|Exception|Traceback"
spark_rc=${PIPESTATUS[0]}
set -e
exit "$spark_rc"