
from pathlib import Path
import joblib
import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Avaliação de Obesidade",
    page_icon="🏥",
    layout="centered"
)

BASE_DIR = Path(__file__).resolve().parent

CAMINHO_PIPELINE = (
    BASE_DIR / "preprocessador.joblib"
)

CAMINHO_MODELO = (
    BASE_DIR / "forest1.joblib"
)

def classifica_imc(valor):
    if valor < 18.5:
        return "abaixo do peso"
    if valor < 25:
        return "peso normal"
    if valor < 30:
        return "sobrepeso"
    if valor < 35:
        return "obesidade grau I"
    if valor < 40:
        return "obesidade grau II"
    return "obesidade grau III"


@st.cache_resource
def carregar_artefatos():
    pipeline = joblib.load(
        CAMINHO_PIPELINE
    )

    modelo = joblib.load(
        CAMINHO_MODELO
    )

    return pipeline, modelo


pipeline_preprocessamento, modelo = (
    carregar_artefatos()
)

st.title("Avaliação de Obesidade")

st.write('## Sobre você')
st.write('Gênero')
input_Gender = st.selectbox('Selecione seu gênero:', ['Feminino', 'Masculino'], index=0)
input_Gender_dict = {'Feminino': 1, 'Masculino':0}
input_Gender = input_Gender_dict.get(input_Gender)

st.write('Idade')
input_Age = float(st.slider('Selecione sua idade:', 14, 61))

st.write('Altura')
input_Height = float(st.number_input('Qual sua altura (em metros)?', min_value=1.30, max_value=2.20, step=0.01))

st.write('Peso')
input_Weight = float(st.number_input('Qual seu peso (em quilogramas)?', min_value=30.0, max_value=250.0, step=0.5))

st.write('## Histórico familiar')
input_family_history = st.radio('Algum membro da família sofreu ou sofre de excesso de peso?', ['Sim', 'Não'], index = 0)
input_family_history_dict = {'Sim': 1, 'Não':0}
input_family_history = input_family_history_dict.get(input_family_history)

st.write('## Comportamento alimentar')
input_freq_high_cal_food = st.radio('Você come alimentos altamente calóricos com frequência?', ['Sim', 'Não'], index = 0)
input_freq_high_cal_food_dict = {'Sim': 1, 'Não':0}
input_freq_high_cal_food = input_freq_high_cal_food_dict.get(input_freq_high_cal_food)


input_freq_veg_consumption = st.selectbox('Você costuma comer vegetais nas suas refeições?', ['Raramente', 'As vezes', 'Sempre'], index=0)
input_freq_veg_consumption_dict = {'Raramente': 1, 'As vezes':2, 'Sempre': 3}
input_freq_veg_consumption = input_freq_veg_consumption_dict.get(input_freq_veg_consumption)


input_number_meals = st.radio('Quantas refeições principais você faz diariamente?', ['Uma refeição', 'Duas refeições', 'Três refeições', 'Quatro ou mais refeições'], index = 0)
input_number_meals_dict = {'Uma refeição': 1, 'Duas refeições':2, 'Três refeições': 3, 'Quatro ou mais refeições': 4}
input_number_meals = input_number_meals_dict.get(input_number_meals)


input_food_btw_meals = st.radio('Você come alguma coisa entre as refeições?', ['Não', 'As vezes', 'Frequentemente', 'Sempre'], index=0)
input_food_btw_meals_dict = {'Não': 'no', 'As vezes': 'Sometimes', 'Frequentemente': 'Frequently','Sempre': 'Always'}
input_food_btw_meals = input_food_btw_meals_dict.get(input_food_btw_meals)


st.write('## Comportamento')
input_SMOKE = st.radio('Você fuma?', ['Sim', 'Não'], index = 0)
input_SMOKE_dict = {'Sim': 1, 'Não':0}
input_SMOKE = input_SMOKE_dict.get(input_SMOKE)


input_water_consumption = st.selectbox('Quantos litros de água você ingere diariamente?', ['Menos de 1L/dia', '1–2 L/dia', 'Mais de 2L/dia'], index = 0)
input_water_consumption_dict = {'Menos de 1L/dia': 1, '1–2 L/dia':2, 'Mais de 2L/dia': 3}
input_water_consumption = input_water_consumption_dict.get(input_water_consumption)


input_cal_monitoring = st.radio('Você monitora as calorias que ingere diariamente?', ['Sim', 'Não'], index = 0)
input_cal_monitoring_dict = {'Sim': 1, 'Não':0}
input_cal_monitoring = input_cal_monitoring_dict.get(input_cal_monitoring)


input_physical_activities = st.selectbox('Com que frequência você pratica atividade física?', ['Não pratico', '1 a 2 vezes na semana', '3 a 4 vezes na semana', '5 ou mais vezes por semana'], index = 0)
input_physical_activities_dict = {'Não pratico': 0, '1 a 2 vezes na semana': 1, '3 a 4 vezes na semana':2, '5 ou mais vezes por semana': 3}
input_physical_activities = input_physical_activities_dict.get(input_physical_activities)


input_electronic_use = st.selectbox('Quanto tempo você usa dispositivos eletronicos como celular, videogame, televisão, computador e outros?',
                                    ['0 a 2 horas por dia', 'de 3 a 5 horas por dia', 'mais de 5 horas por dia'], index = 0)
input_electronic_use_dict = {'0 a 2 horas por dia': 0, 'de 3 a 5 horas por dia': 1, 'mais de 5 horas por dia':2}
input_electronic_use = input_electronic_use_dict.get(input_electronic_use)


input_alcohol_consumption = st.selectbox('Com que frequência você bebe álcool?', ['Não consumo', 'As vezes', 'Frequentemente', 'Sempre'], index=0)
input_alcohol_consumption_dict = {'Não consumo': 'no', 'As vezes': 'Sometimes', 'Frequentemente': 'Frequently','Sempre': 'Always'}
input_alcohol_consumption = input_alcohol_consumption_dict.get(input_alcohol_consumption)


input_transport = st.selectbox('Qual meio de transporte você costuma usar?', ['Carro', 'Moto', 'Bicicleta', 'Transporte público', 'A pé'], index=0)
input_transport_dict = {'Carro': 'Automobile', 'Moto': 'Motorbike', 'Bicicleta': 'Bike', 'Transporte público': 'Public_Transportation', 'A pé': 'Walking'}
input_transport = input_transport_dict.get(input_transport)

novo_paciente = {
    "Gender": input_Gender,
    "Age": input_Age,
    "Height": input_Height,
    "Weight": input_Weight,
    "family_history": input_family_history,
    "freq_high_cal_food": input_freq_high_cal_food,
    "freq_veg_consumption": input_freq_veg_consumption,
    "number_meals": input_number_meals,
    "food_btw_meals": input_food_btw_meals,
    "SMOKE": input_SMOKE,
    "water_consumption": input_water_consumption,
    "cal_monitoring": input_cal_monitoring,
    "physical_activities": input_physical_activities,
    "electronic_use": input_electronic_use,
    "alcohol_consumption": input_alcohol_consumption,
    "transport": input_transport,
    # placeholder exigido pelo preprocessador ajustado; removido antes da previsão
    "obesidade": 0
}

paciente_predict_df = pd.DataFrame([
    novo_paciente
])


if st.button("Enviar dados do paciente"):

    # Aplica a pipeline já ajustada no notebook
    paciente_transformado = (
        pipeline_preprocessamento
        .transform(paciente_predict_df)
    )

    # Obtém os nomes das colunas transformadas
    column_transformer = (
        pipeline_preprocessamento
        .named_steps["preprocessamento"]
    )

    nomes_colunas = (
        column_transformer
        .get_feature_names_out()
    )

    # O resultado pode ser um array ou matriz
    if not isinstance(
        paciente_transformado,
        pd.DataFrame
    ):
        paciente_transformado = (
            pd.DataFrame(
                paciente_transformado.toarray()
                if hasattr(
                    paciente_transformado,
                    "toarray"
                )
                else paciente_transformado,
                columns=nomes_colunas,
                index=paciente_predict_df.index
            )
        )

    # Localiza o target temporário
    colunas_target = [
        coluna
        for coluna
        in paciente_transformado.columns
        if coluna.endswith("obesidade")
    ]

    # Remove o target antes da previsão
    paciente_transformado = (
        paciente_transformado.drop(
            columns=colunas_target,
            errors="ignore"
        )
    )

    # Faz a previsão somente para esse paciente
    resultado = modelo.predict(
        paciente_transformado
    )[0]

    if resultado == 0:
        st.success(
            "Paciente sem indicação de obesidade."
        )
    else:
        st.error(
            "Paciente com indicação de obesidade."
        )

    # IMC entra como âncora objetiva junto da avaliação do modelo
    imc = input_Weight / input_Height ** 2

    st.metric(
        "IMC calculado",
        f"{imc:.1f}",
        classifica_imc(imc),
        delta_color="off"
    )

    # Sinaliza quando a medida objetiva e o modelo apontam para lados diferentes
    if imc >= 30 and resultado == 0:
        st.warning(
            f"**Divergência entre o IMC e o modelo.** O IMC de {imc:.1f} já "
            f"caracteriza {classifica_imc(imc)}, mas o modelo não indicou "
            "obesidade. O perfil de hábitos informado é raro na base de "
            "treinamento para esse peso, o que reduz a confiança da estimativa. "
            "Prevaleça a avaliação clínica."
        )
    elif imc < 30 and resultado == 1:
        st.warning(
            f"**Divergência entre o IMC e o modelo.** O IMC de {imc:.1f} "
            f"corresponde a {classifica_imc(imc)}, mas o perfil de hábitos "
            "informado é o de pacientes com obesidade na base. Trate como "
            "sinal de risco para acompanhamento, não como diagnóstico."
        )