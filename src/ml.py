import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

FEATURE_COLUMNS = ["price", "price_ratio", "user_bucket"]
TARGET_COLUMN = "converteu"


def create_model():
    return DecisionTreeClassifier(random_state=42)


def run_ml(input_path, output_path):
    df = pd.read_parquet(Path(input_path))

    X = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.3,
        random_state=42,
        shuffle=True,
    )

    model = create_model()
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    acc = round(float(accuracy_score(y_test, y_pred)), 4)

    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    payload = {"accuracy": acc}

    with out_file.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, ensure_ascii=False, sort_keys=True, indent=2)
        f.write("\n")