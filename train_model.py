"""Treina e salva a pipeline completa usada pelo Streamlit."""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import train_test_split

from pipeline import MODEL_FEATURES, build_model


BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "df_final.csv"
MODEL_PATH = BASE_DIR / "modelo_obesidade_completo.joblib"
SEED = 42


def main():
    data = pd.read_csv(DATA_PATH)

    X = data[MODEL_FEATURES].copy()
    y = data["obesidade"].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=SEED,
        stratify=y,
    )

    model = build_model(random_state=SEED)
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]

    print(f"Acurácia: {accuracy_score(y_test, predictions):.4f}")
    print(f"ROC AUC: {roc_auc_score(y_test, probabilities):.4f}")

    joblib.dump(model, MODEL_PATH)
    print(f"Modelo salvo em: {MODEL_PATH}")


if __name__ == "__main__":
    main()
