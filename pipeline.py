from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder, OrdinalEncoder


numericas = [
    "Age",
    "Height",
    "Weight",
    "freq_veg_consumption",
    "number_meals",
    "water_consumption",
    "physical_activities",
    "electronic_use"
]


var_binarias = [
    "Gender",
    "family_history",
    "freq_high_cal_food",
    "SMOKE",
    "cal_monitoring",
    "obesidade"
]

var_ordinais_categoricas = [
    "food_btw_meals",
    "alcohol_consumption"
]

var_nominais = [
    "transport"
]

ordem_frequencia = [
    "no",
    "Sometimes",
    "Frequently",
    "Always"
]



preprocessador = ColumnTransformer(
    transformers=[
        # Coloca as variáveis numéricas entre 0 e 1
        (
            "numericas",
            MinMaxScaler(),
            numericas
        ),

        # Mantém as variáveis que já estão em 0 e 1
        (
            "binarias",
            "passthrough",
            var_binarias
        ),

        # Converte frequência em 0, 1, 2 e 3
        (
            "ordinais",
            OrdinalEncoder(
                categories=[
                    ordem_frequencia,
                    ordem_frequencia
                ],
                handle_unknown="use_encoded_value",
                unknown_value=-1
            ),
            var_ordinais_categoricas
        ),

        # Cria uma coluna para cada meio de transporte
        (
            "nominais",
            OneHotEncoder(
                handle_unknown="ignore",
                sparse_output=False
            ),
            var_nominais
        )
    ],
    remainder="drop",
    verbose_feature_names_out=False
)

from sklearn.pipeline import Pipeline

preprocessador.set_output(
    transform="pandas"
)

pipeline_preprocessamento = Pipeline([("preprocessamento",preprocessador)
    ])


import joblib
import pandas as pd
from sklearn.model_selection import train_test_split

# Mesmo recorte de treino do notebook: sem isso o arquivo sai sem ajuste
SEED = 42

df = pd.read_csv("df_final.csv")
df_train, df_test = train_test_split(df, test_size=0.2, random_state=SEED)

pipeline_preprocessamento.fit(df_train)

joblib.dump(
    pipeline_preprocessamento,
    "preprocessador.joblib"
)
