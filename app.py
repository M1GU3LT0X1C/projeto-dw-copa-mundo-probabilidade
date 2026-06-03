import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

st.set_page_config(page_title="Brasil na Copa 2026", layout="wide", page_icon="⚽")

st.title("⚽ Qual a chance do Brasil na Copa de 2026?")
st.markdown("Análise estatística baseada no histórico em Copas do Mundo")

@st.cache_data
def carregar_dados():
    df = pd.read_csv("WorldCupMatches.csv")
    df['Data'] = pd.to_datetime(df['Datetime'], errors='coerce')
    df['Ano'] = df['Year'].fillna(df['Data'].dt.year)
    return df

df = carregar_dados()
df_brasil = df[(df['Home Team Name']=='Brazil') | (df['Away Team Name']=='Brazil')].copy()

def definir_resultado(linha):
    if linha['Home Team Name'] == 'Brazil':
        if linha['Home Team Goals'] > linha['Away Team Goals']: return 'Vitória'
        elif linha['Home Team Goals'] < linha['Away Team Goals']: return 'Derrota'
        else: return 'Empate'
    else:
        if linha['Away Team Goals'] > linha['Home Team Goals']: return 'Vitória'
        elif linha['Away Team Goals'] < linha['Home Team Goals']: return 'Derrota'
        else: return 'Empate'

df_brasil['Resultado'] = df_brasil.apply(definir_resultado, axis=1)

# CÁLCULO DA CHANCE 2026
vitorias_total = (df_brasil['Resultado']=='Vitória').sum()
jogos_total = len(df_brasil)
aprov_geral = vitorias_total / jogos_total

# Aproveitamento nas últimas 5 copas
copas_recentes = df_brasil[df_brasil['Ano'] >= 2002]
aprov_recente = (copas_recentes['Resultado']=='Vitória').sum() / len(copas_recentes)

# Média ponderada: 70% peso pro recente, 30% pro histórico
chance_estimada = (aprov_recente * 0.7 + aprov_geral * 0.3) * 100

# Simulação de chegar em cada fase
# Assumindo que precisa ~60% de aproveitamento pra passar de fase
chance_oitavas = min(chance_estimada * 1.3, 99)
chance_quartas = min(chance_estimada * 1.1, 95)
chance_semi = min(chance_estimada * 0.8, 85)
chance_final = min(chance_estimada * 0.5, 70)
chance_titulo = min(chance_estimada * 0.25, 35)

st.divider()

st.subheader("🇧🇷 Projeção Estatística para Copa 2026")

col1, col2 = st.columns(2)
col1.metric("Chance Estimada por Jogo", f"{chance_estimada:.1f}%", 
            help="Baseado no aproveitamento histórico + desempenho recente")
col2.metric("Aproveitamento Últimas 5 Copas", f"{aprov_recente*100:.1f}%")

st.markdown("### Probabilidade de Chegar em Cada Fase")
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Oitavas", f"{chance_oitavas:.0f}%")
col2.metric("Quartas", f"{chance_quartas:.0f}%")
col3.metric("Semi", f"{chance_semi:.0f}%")
col4.metric("Final", f"{chance_final:.0f}%")
col5.metric("Título", f"{chance_titulo:.0f}%")

st.info("⚠️ Modelo estatístico simples baseado apenas em resultados passados. Não considera elenco atual, técnico, adversários, etc.")

st.divider()

# Dados históricos
col1, col2, col3, col4 = st.columns(4)
col1.metric("Jogos em Copas", jogos_total)
col2.metric("Vitórias", vitorias_total)
col3.metric("Empates", (df_brasil['Resultado']=='Empate').sum())
col4.metric("Derrotas", (df_brasil['Resultado']=='Derrota').sum())

st.subheader("📊 Desempenho Histórico do Brasil")
fig1 = px.histogram(df_brasil, x='Resultado', color='Resultado', 
                    color_discrete_map={'Vitória':'#00C853','Empate':'#757575','Derrota':'#D50000'})
fig1.update_layout(showlegend=False)
st.plotly_chart(fig1, use_container_width=True)

st.subheader("📈 Aproveitamento nas Últimas Copas")
aprov_por_copa = df_brasil.groupby('Ano')['Resultado'].apply(
    lambda x: (x=='Vitória').sum() / len(x) * 100
).reset_index(name='Aproveitamento %')

fig2 = px.line(aprov_por_copa, x='Ano', y='Aproveitamento %', markers=True,
               labels={'Ano':'Ano da Copa'})
fig2.add_hline(y=chance_estimada, line_dash="dash", line_color="red", 
               annotation_text="Média Projetada 2026")
st.plotly_chart(fig2, use_container_width=True)

st.subheader("📋 Últimos 10 Jogos em Copas")
df_tabela = df_brasil[['Ano', 'Home Team Name', 'Home Team Goals', 
                       'Away Team Goals', 'Away Team Name', 'Resultado']].tail(10)
df_tabela = df_tabela.rename(columns={
    'Home Team Name': 'Time da Casa',
    'Home Team Goals': 'Gols Casa',
    'Away Team Goals': 'Gols Visitante', 
    'Away Team Name': 'Time Visitante'
})
st.dataframe(df_tabela, use_container_width=True, hide_index=True)

st.divider()
st.caption("Fonte: FIFA World Cup Dataset - Kaggle | Modelo estatístico para fins educacionais")