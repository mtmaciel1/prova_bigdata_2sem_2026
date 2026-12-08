import csv
import json
from pathlib import Path

POSITIVE_WORDS = {
    "excelente",
    "adorei",
    "recomendo",
    "otima",
    "rapida",
    "satisfeito",
    "perfeito",
    "funcionou",
    "bem",
    "gostei",
    "muito",
    "bastante",
    "super",
    "qualidade",
}

NEGATIVE_WORDS = {
    "pessimo",
    "quebrou",
    "nao",
    "ruim",
    "defeito",
    "horrivel",
    "decepcionado",
    "fraco",
    "perda",
}


def classify_sentiment(tokens):
    pos_count = sum(1 for token in tokens if token in POSITIVE_WORDS)
    neg_count = sum(1 for token in tokens if token in NEGATIVE_WORDS)
    if pos_count > neg_count:
        return "pos"
    if neg_count > pos_count:
        return "neg"
    return "neu"


def run_nlp(input_path, output_path):
    rows = []
    with Path(input_path).open("r", encoding="utf-8") as f:
        for line in f:
            stripped = line.strip()
            if not stripped:
                continue
            record = json.loads(stripped)
            text = record.get("text", "")
            tokens = text.split()
            sentiment = classify_sentiment(tokens)
            rows.append((str(record["review_id"]), len(tokens), sentiment))

    rows.sort(key=lambda item: item[0])

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with out_file.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter=",", lineterminator="\n")
        writer.writerow(["review_id", "tokens", "sentiment"])
        for review_id, token_count, sentiment in rows:
            writer.writerow([review_id, token_count, sentiment])