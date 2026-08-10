"""Painel analítico de obesidade - visão para a equipe médica."""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Painel Analítico - Obesidade",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent

CAMINHO_DADOS = (
    BASE_DIR / "Obesity.csv"
)

# Paleta validada para superfície clara
AZUL = "#2a78d6"
LARANJA = "#eb6834"
VERMELHO = "#e34948"
CINZA_EIXO = "#898781"
TINTA = "#0b0b0b"

FONTE = 'system-ui, -apple-system, "Segoe UI", sans-serif'

ORDEM_NIVEIS = [
    "Abaixo do peso",
    "Peso normal",
    "Sobrepeso I",
    "Sobrepeso II",
    "Obesidade I",
    "Obesidade II",
    "Obesidade III",
]


@st.cache_data
def carregar_dados():
    dados = pd.read_csv(
        CAMINHO_DADOS
    ).drop_duplicates().reset_index(drop=True)

    # Mesmo arredondamento aplicado na análise exploratória
    for coluna in ["FCVC", "NCP", "CH2O", "FAF", "TUE"]:
        dados[coluna] = dados[coluna].round().astype(int)

    # Obesidade = níveis I, II e III (mesma regra usada no modelo)
    dados["obeso"] = (
        dados["Obesity"]
        .str.startswith("Obesity_Type")
        .astype(int)
    )

    dados["IMC"] = (
        dados["Weight"] / dados["Height"] ** 2
    )

    dados["nivel"] = dados["Obesity"].map({
        "Insufficient_Weight": "Abaixo do peso",
        "Normal_Weight": "Peso normal",
        "Overweight_Level_I": "Sobrepeso I",
        "Overweight_Level_II": "Sobrepeso II",
        "Obesity_Type_I": "Obesidade I",
        "Obesity_Type_II": "Obesidade II",
        "Obesity_Type_III": "Obesidade III",
    })

    dados["faixa_etaria"] = pd.cut(
        dados["Age"],
        [13, 20, 25, 30, 40, 70],
        labels=["14-20", "21-25", "26-30", "31-40", "41+"]
    )

    dados["genero"] = dados["Gender"].map(
        {"Female": "Feminino", "Male": "Masculino"}
    )

    dados["diagnostico"] = dados["obeso"].map(
        {1: "Com obesidade", 0: "Sem obesidade"}
    )

    dados["atividade"] = dados["FAF"].map({
        0: "Não pratica",
        1: "1x na semana",
        2: "2x na semana",
        3: "3x ou mais"
    })

    # Quantos hábitos de risco a pessoa acumula, de 0 a 4
    dados["habitos_risco"] = (
        (dados["FAVC"] == "yes").astype(int)
        + (dados["FAF"] == 0).astype(int)
        + (dados["SCC"] == "no").astype(int)
        + dados["MTRANS"].isin(
            ["Automobile", "Public_Transportation"]
        ).astype(int)
    )

    dados["faixa_habitos"] = pd.cut(
        dados["habitos_risco"],
        [-1, 2, 3, 4],
        labels=["0 a 2 hábitos", "3 hábitos", "4 hábitos"]
    )

    return dados


def estiliza(grafico):
    """Aplica o mesmo enxoval visual em todos os gráficos."""
    return (
        grafico
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelFont=FONTE,
            titleFont=FONTE,
            labelColor=CINZA_EIXO,
            titleColor=CINZA_EIXO,
            labelFontSize=12,
            titleFontSize=11,
            grid=False,
            domainColor="#c3c2b7",
            tickColor="#c3c2b7"
        )
        .configure_legend(
            labelFont=FONTE,
            titleFont=FONTE,
            labelColor=TINTA,
            titleColor=CINZA_EIXO,
            labelFontSize=12,
            titleFontSize=11,
            orient="top",
            direction="horizontal",
            offset=8
        )
        .configure_text(font=FONTE)
    )


def taxa_por(dataframe, coluna, nome):
    """Taxa de obesidade por categoria, já formatada para o gráfico."""
    resumo = (
        dataframe
        .groupby(coluna, observed=True)["obeso"]
        .agg(Pacientes="size", taxa="mean")
        .reset_index()
    )

    resumo["Taxa de obesidade"] = (resumo["taxa"] * 100).round(1)
    resumo = resumo.rename(columns={coluna: nome})

    return resumo[[nome, "Taxa de obesidade", "Pacientes"]]


def barras_verticais(dados_grafico, campo, ordem, teto=100, titulo_y="% com obesidade"):
    """Colunas com rótulo direto — usado nos recortes de uma dimensão só."""
    base = alt.Chart(dados_grafico).encode(
        x=alt.X(
            f"{campo}:N",
            title=None,
            sort=ordem,
            axis=alt.Axis(labelAngle=0, labelFontSize=11)
        ),
        y=alt.Y(
            "Taxa de obesidade:Q",
            title=titulo_y,
            scale=alt.Scale(domain=[0, teto])
        )
    )

    colunas = base.mark_bar(
        cornerRadiusTopLeft=4,
        cornerRadiusTopRight=4,
        size=46,
        color=AZUL
    ).encode(
        tooltip=[
            alt.Tooltip(f"{campo}:N"),
            alt.Tooltip("Taxa de obesidade:Q", format=".1f", title="Taxa (%)"),
            alt.Tooltip("Pacientes:Q", format=",d")
        ]
    )

    valores = base.mark_text(
        dy=-8, font=FONTE, fontSize=13, color=TINTA
    ).encode(text=alt.Text("Taxa de obesidade:Q", format=".1f"))

    return (colunas + valores).properties(width="container", height=300)


def tabela(dataframe, titulo="Ver os números"):
    with st.expander(titulo):
        st.dataframe(dataframe, hide_index=True, width="stretch")


dados = carregar_dados()

st.title("Painel Analítico de Obesidade")
st.caption(
    "Perfil de hábitos, medidas corporais e fatores associados à obesidade — "
    "2.087 pacientes."
)

# ---------------------------------------------------------------- filtros
coluna_genero, coluna_faixa, _ = st.columns([1, 2, 2])

with coluna_genero:
    filtro_genero = st.selectbox(
        "Gênero",
        ["Todos", "Feminino", "Masculino"]
    )

with coluna_faixa:
    filtro_faixa = st.multiselect(
        "Faixa etária",
        ["14-20", "21-25", "26-30", "31-40", "41+"],
        default=["14-20", "21-25", "26-30", "31-40", "41+"]
    )

recorte = dados.copy()

if filtro_genero != "Todos":
    recorte = recorte[recorte["genero"] == filtro_genero]

if filtro_faixa:
    recorte = recorte[recorte["faixa_etaria"].isin(filtro_faixa)]

if recorte.empty:
    st.warning("Nenhum paciente neste recorte. Amplie os filtros.")
    st.stop()

taxa_base = recorte["obeso"].mean() * 100

# ------------------------------------------------------------------ KPIs
st.divider()

kpi1, kpi2, kpi3, kpi4 = st.columns(4)

kpi1.metric("Pacientes no recorte", f"{len(recorte):,}".replace(",", "."))
kpi2.metric("Taxa de obesidade", f"{taxa_base:.1f}%")
kpi3.metric("IMC médio", f"{recorte['IMC'].mean():.1f}")

com_historico = recorte[recorte["family_history"] == "yes"]["obeso"].mean() * 100
sem_historico = recorte[recorte["family_history"] == "no"]["obeso"].mean() * 100

kpi4.metric(
    "Com histórico familiar",
    f"{com_historico:.1f}%",
    f"{com_historico - sem_historico:+.1f} p.p. vs sem histórico"
)

# ------------------------------------------------- 1. fatores ranqueados
st.divider()
st.subheader("O que mais separa quem tem obesidade de quem não tem")
st.caption(
    "Percentual de pacientes com obesidade dentro de cada grupo. "
    "A linha tracejada é a média do recorte; em vermelho, os grupos acima dela."
)

fatores = [
    ("Tem histórico familiar", recorte["family_history"] == "yes"),
    ("Sem histórico familiar", recorte["family_history"] == "no"),
    ("Consome alimento calórico com frequência", recorte["FAVC"] == "yes"),
    ("Não consome alimento calórico", recorte["FAVC"] == "no"),
    ("Não monitora calorias", recorte["SCC"] == "no"),
    ("Monitora calorias", recorte["SCC"] == "yes"),
    ("Não pratica atividade física", recorte["FAF"] == 0),
    ("Pratica 3x ou mais na semana", recorte["FAF"] == 3),
    ("Vai a pé ou de bicicleta", recorte["MTRANS"].isin(["Walking", "Bike"])),
    ("Usa carro ou transporte público",
     recorte["MTRANS"].isin(["Automobile", "Public_Transportation"])),
]

linhas = []

for rotulo, mascara in fatores:
    grupo = recorte[mascara]

    if len(grupo) < 20:
        continue

    taxa = grupo["obeso"].mean() * 100

    linhas.append({
        "Fator": rotulo,
        "Pacientes": len(grupo),
        "Taxa de obesidade": round(taxa, 1),
        "Diferença": round(taxa - taxa_base, 1)
    })

ranking = pd.DataFrame(linhas).sort_values("Diferença", ascending=False)

regua = alt.Chart(
    pd.DataFrame({"media": [taxa_base]})
).mark_rule(
    color=CINZA_EIXO,
    strokeDash=[4, 3],
    strokeWidth=1
).encode(x="media:Q")

texto_regua = alt.Chart(
    pd.DataFrame({"media": [taxa_base], "rotulo": [f"média {taxa_base:.1f}%"]})
).mark_text(
    align="left", dx=5, font=FONTE, fontSize=11, color=CINZA_EIXO
).encode(x="media:Q", y=alt.value(306), text="rotulo:N")

barras = alt.Chart(ranking).mark_bar(
    cornerRadiusTopRight=4,
    cornerRadiusBottomRight=4,
    height=18
).encode(
    x=alt.X(
        "Taxa de obesidade:Q",
        title="% do grupo com obesidade",
        scale=alt.Scale(domain=[0, 100]),
        axis=alt.Axis(tickCount=5)
    ),
    y=alt.Y("Fator:N", sort="-x", title=None),
    color=alt.condition(
        alt.datum["Taxa de obesidade"] > taxa_base,
        alt.value(VERMELHO),
        alt.value(AZUL)
    ),
    tooltip=[
        alt.Tooltip("Fator:N"),
        alt.Tooltip("Taxa de obesidade:Q", format=".1f", title="Taxa (%)"),
        alt.Tooltip("Diferença:Q", format="+.1f", title="Vs. média (p.p.)"),
        alt.Tooltip("Pacientes:Q", format=",d", title="Pacientes")
    ]
)

rotulos = barras.mark_text(
    align="left", dx=6, font=FONTE, fontSize=12
).encode(
    text=alt.Text("Taxa de obesidade:Q", format=".1f"),
    color=alt.value(TINTA)
)

st.altair_chart(
    estiliza(
        (regua + texto_regua + barras + rotulos)
        .properties(width="container", height=320)
    ),
    width="stretch"
)

st.info(
    "**Histórico familiar é o divisor de águas.** Nenhum outro fator chega perto: "
    "56% de obesidade entre quem tem parentes com excesso de peso, contra 2% entre "
    "quem não tem."
)

tabela(ranking)

# ------------------------------------------------- 2. peso, altura e IMC
st.divider()
st.subheader("Peso, altura e IMC")
st.caption(
    "Onde cada paciente cai no plano peso × altura, e como o IMC se distribui "
    "entre os sete níveis de classificação."
)

coluna_dispersao, coluna_caixa = st.columns([3, 2])

with coluna_dispersao:
    # Curva de IMC 30: peso = 30 x altura ao quadrado
    alturas = pd.DataFrame({"Height": [1.40 + i * 0.01 for i in range(60)]})
    alturas["Weight"] = 30 * alturas["Height"] ** 2

    limiar = alt.Chart(alturas).mark_line(
        color=CINZA_EIXO,
        strokeDash=[4, 3],
        strokeWidth=1.5
    ).encode(
        x=alt.X("Height:Q", scale=alt.Scale(domain=[1.4, 2.0])),
        y=alt.Y("Weight:Q", scale=alt.Scale(domain=[30, 180]))
    )

    pontos = alt.Chart(recorte).mark_circle(
        size=36,
        opacity=0.55,
        stroke="#ffffff",
        strokeWidth=0.3
    ).encode(
        x=alt.X(
            "Height:Q",
            title="altura (m)",
            scale=alt.Scale(domain=[1.4, 2.0])
        ),
        y=alt.Y(
            "Weight:Q",
            title="peso (kg)",
            scale=alt.Scale(domain=[30, 180])
        ),
        color=alt.Color(
            "diagnostico:N",
            sort=["Sem obesidade", "Com obesidade"],
            scale=alt.Scale(
                domain=["Sem obesidade", "Com obesidade"],
                range=[AZUL, LARANJA]
            ),
            legend=alt.Legend(title=None)
        ),
        tooltip=[
            alt.Tooltip("nivel:N", title="Classificação"),
            alt.Tooltip("IMC:Q", format=".1f"),
            alt.Tooltip("Weight:Q", format=".1f", title="Peso (kg)"),
            alt.Tooltip("Height:Q", format=".2f", title="Altura (m)"),
            alt.Tooltip("Age:Q", format=".0f", title="Idade")
        ]
    )

    st.altair_chart(
        estiliza(
            (limiar + pontos).properties(width="container", height=380)
        ),
        width="stretch"
    )
    st.caption("A linha tracejada marca o IMC de 30.")

with coluna_caixa:
    st.altair_chart(
        estiliza(
            alt.Chart(recorte).mark_boxplot(
                size=22,
                color=AZUL,
                median={"color": "#ffffff"}
            ).encode(
                x=alt.X(
                    "nivel:N",
                    title=None,
                    sort=ORDEM_NIVEIS,
                    axis=alt.Axis(labelAngle=-30, labelFontSize=10)
                ),
                y=alt.Y("IMC:Q", title="IMC", scale=alt.Scale(zero=False))
            ).properties(width="container", height=380)
        ),
        width="stretch"
    )
    st.caption("IMC por nível de classificação.")

st.info(
    "**O peso separa, a altura não.** A correlação com obesidade é de 0,84 para o "
    "IMC e 0,79 para o peso, mas apenas 0,13 para a altura — a altura média varia "
    "só de 1,68 m a 1,77 m entre os sete níveis. Na dispersão, os grupos se "
    "separam quase perfeitamente pela curva do IMC 30, o que é esperado: é a "
    "própria definição clínica. O valor do modelo preditivo não está em recalcular "
    "isso, e sim em estimar risco a partir de hábitos."
)

medidas = (
    recorte
    .groupby("nivel", observed=True)
    .agg(
        Pacientes=("IMC", "size"),
        IMC_medio=("IMC", "mean"),
        Peso_medio=("Weight", "mean"),
        Altura_media=("Height", "mean")
    )
    .round(2)
    .reindex([n for n in ORDEM_NIVEIS if n in recorte["nivel"].values])
    .reset_index()
    .rename(columns={
        "nivel": "Classificação",
        "IMC_medio": "IMC médio",
        "Peso_medio": "Peso médio (kg)",
        "Altura_media": "Altura média (m)"
    })
)

tabela(medidas, "Ver medidas por classificação")

# --------------------------------------------- 3. comportamento acumulado
st.divider()
st.subheader("O comportamento pesa — e pesa muito mais em quem tem histórico")
st.caption(
    "Índice de hábitos de risco: soma de consumo de alimento calórico com frequência, "
    "não pratica atividade física, não monitora calorias e usa transporte "
    "motorizado. Vai de 0 a 4."
)

coluna_indice, coluna_interacao = st.columns(2)

with coluna_indice:
    indice = taxa_por(recorte, "faixa_habitos", "Hábitos de risco")

    st.altair_chart(
        estiliza(barras_verticais(
            indice,
            "Hábitos de risco",
            list(indice["Hábitos de risco"]),
            teto=80
        )),
        width="stretch"
    )
    st.caption("Todos os pacientes do recorte.")

    tabela(indice, "Ver os números do índice")

with coluna_interacao:
    interacao = (
        recorte
        .groupby(["family_history", "faixa_habitos"], observed=True)["obeso"]
        .agg(Pacientes="size", taxa="mean")
        .reset_index()
    )

    interacao["Histórico familiar"] = interacao["family_history"].map(
        {"yes": "Com histórico", "no": "Sem histórico"}
    )

    interacao = interacao.rename(columns={"faixa_habitos": "Hábitos de risco"})
    interacao["Taxa de obesidade"] = (interacao["taxa"] * 100).round(1)
    interacao = interacao[[
        "Hábitos de risco", "Histórico familiar", "Taxa de obesidade", "Pacientes"
    ]]

    base_interacao = alt.Chart(interacao).encode(
        x=alt.X(
            "Hábitos de risco:N",
            title=None,
            sort=["0 a 2 hábitos", "3 hábitos", "4 hábitos"],
            axis=alt.Axis(labelAngle=0, labelFontSize=11)
        ),
        y=alt.Y(
            "Taxa de obesidade:Q",
            title="% com obesidade",
            scale=alt.Scale(domain=[0, 80])
        ),
        xOffset=alt.XOffset(
            "Histórico familiar:N",
            sort=["Sem histórico", "Com histórico"]
        )
    )

    colunas_interacao = base_interacao.mark_bar(
        cornerRadiusTopLeft=4,
        cornerRadiusTopRight=4,
        size=30
    ).encode(
        color=alt.Color(
            "Histórico familiar:N",
            sort=["Sem histórico", "Com histórico"],
            scale=alt.Scale(
                domain=["Sem histórico", "Com histórico"],
                range=[AZUL, LARANJA]
            ),
            legend=alt.Legend(title=None)
        ),
        tooltip=[
            alt.Tooltip("Hábitos de risco:N"),
            alt.Tooltip("Histórico familiar:N"),
            alt.Tooltip("Taxa de obesidade:Q", format=".1f", title="Taxa (%)"),
            alt.Tooltip("Pacientes:Q", format=",d")
        ]
    )

    valores_interacao = base_interacao.mark_text(
        dy=-8, font=FONTE, fontSize=12, color=TINTA
    ).encode(text=alt.Text("Taxa de obesidade:Q", format=".1f"))

    st.altair_chart(
        estiliza(
            (colunas_interacao + valores_interacao)
            .properties(width="container", height=300)
        ),
        width="stretch"
    )
    st.caption("O mesmo índice, separado por histórico familiar.")

    tabela(interacao, "Ver os números da interação")

st.success(
    "**O achado mais acionável do estudo.** Quem acumula 4 hábitos de risco tem "
    "60,6% de obesidade, contra 6,5% de quem acumula até 2 — um salto de quase "
    "10 vezes. Mas o gráfico à direita mostra o essencial: **sem histórico "
    "familiar, os hábitos praticamente não alteram o resultado** (fica em torno de "
    "2% independentemente do índice). Com histórico, saltam de 9,7% para 69,7%.\n\n"
    "Na prática: a mudança de hábito é o que muda o desfecho, e ela rende quase "
    "todo o seu efeito no grupo com predisposição familiar. É onde vale concentrar "
    "orientação nutricional e prescrição de exercício."
)

# ------------------------------------- 4. atividade física e faixa etária
st.divider()

coluna_esquerda, coluna_direita = st.columns(2)

with coluna_esquerda:
    st.subheader("Atividade física também tem efeito — e também depende do histórico")
    st.caption("Quanto mais frequente, menor a taxa — sem degrau brusco.")

    exercicio = taxa_por(recorte, "atividade", "Frequência")
    ordem_exercicio = [
        f for f in ["Não pratica", "1x na semana", "2x na semana", "3x ou mais"]
        if f in list(exercicio["Frequência"])
    ]

    st.altair_chart(
        estiliza(barras_verticais(exercicio, "Frequência", ordem_exercicio, teto=70)),
        width="stretch"
    )

    tabela(exercicio)

with coluna_direita:
    st.subheader("O risco se concentra dos 26 aos 30")
    st.caption("Taxa por faixa etária no recorte selecionado.")

    idade = taxa_por(recorte, "faixa_etaria", "Faixa etária")

    st.altair_chart(
        estiliza(barras_verticais(
            idade, "Faixa etária", list(idade["Faixa etária"])
        )),
        width="stretch"
    )

    tabela(idade)

st.info(
    "**Janela de intervenção.** A faixa de 26 a 30 anos concentra 78,5% de "
    "obesidade, contra 20,6% entre 14 e 20 anos. O salto acontece entre os 25 e os "
    "30 — é onde a triagem preventiva tem mais a ganhar."
)

# ------------------------------------------------------ 5. perfil clínico
st.divider()
st.subheader("Como os pacientes se distribuem entre os níveis")
st.caption(
    "A taxa geral de obesidade é praticamente igual entre homens e mulheres, mas "
    "o grau de obesidade se separa por gênero."
)

perfil = (
    recorte
    .groupby(["nivel", "genero"], observed=True)
    .size()
    .reset_index(name="Pacientes")
    .rename(columns={"nivel": "Classificação", "genero": "Gênero"})
)

st.altair_chart(
    estiliza(
        alt.Chart(perfil).mark_bar(
            cornerRadiusTopLeft=4,
            cornerRadiusTopRight=4,
            size=26
        ).encode(
            x=alt.X(
                "Classificação:N",
                title=None,
                sort=ORDEM_NIVEIS,
                axis=alt.Axis(labelAngle=-20, labelFontSize=11)
            ),
            y=alt.Y("Pacientes:Q", title="pacientes"),
            xOffset=alt.XOffset("Gênero:N"),
            color=alt.Color(
                "Gênero:N",
                scale=alt.Scale(
                    domain=["Feminino", "Masculino"],
                    range=[AZUL, LARANJA]
                ),
                legend=alt.Legend(title=None)
            ),
            tooltip=[
                alt.Tooltip("Classificação:N"),
                alt.Tooltip("Gênero:N"),
                alt.Tooltip("Pacientes:Q", format=",d")
            ]
        ).properties(width="container", height=320)
    ),
    width="stretch"
)

st.info(
    "**Mesma taxa, graus diferentes.** Homens e mulheres têm praticamente a mesma "
    "prevalência de obesidade (46,7% e 46,5%), mas se concentram em níveis "
    "distintos: a Obesidade II é quase toda masculina e a Obesidade III, quase "
    "toda feminina. Protocolos de acompanhamento podem se beneficiar dessa "
    "separação."
)

tabela(perfil, "Ver os números por classificação")

st.divider()
st.caption(
    "Fonte: base Obesity.csv do Tech Challenge Fase 4, 2.087 pacientes após "
    "remoção de duplicatas. Obesidade definida como níveis I, II e III — mesma "
    "regra usada no modelo preditivo."
)
