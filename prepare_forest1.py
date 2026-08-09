"""Reconstrói e salva o preprocessador usado pelo modelo forest1.joblib."""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.model_selection import train_test_split

from pipeline import MODEL_FEATURES, build_preprocessor


BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "df_final.csv"
MODEL_PATH = BASE_DIR / "forest1.joblib"
PREPROCESSOR_PATH = BASE_DIR / "preprocessador_forest1.joblib"
SEED = 42


def main():
    data = pd.read_csv(DATA_PATH)

    # Reproduz a divisão usada no notebook que gerou forest1.joblib.
    train_data, test_data = train_test_split(
        data,
        test_size=0.20,
        random_state=SEED,
    )

    preprocessor = build_preprocessor()
    preprocessor.fit(train_data[MODEL_FEATURES])
    joblib.dump(preprocessor, PREPROCESSOR_PATH)

    # Valida a integração sem alterar ou retreinar o modelo original.
    model = joblib.load(MODEL_PATH)
    sample = test_data.iloc[[0]][MODEL_FEATURES]
    sample_processed = preprocessor.transform(sample)
    prediction = model.predict(sample_processed)[0]
    probability = model.predict_proba(sample_processed)[0, 1]

    print(f"Preprocessador salvo em: {PREPROCESSOR_PATH}")
    print(f"Validação do forest1: classe={prediction}, probabilidade={probability:.4f}")


if __name__ == "__main__":
    main()
