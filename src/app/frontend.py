import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pandas as pd
import streamlit as st
from retention_model import load_data, filtrar, simular_retencao

st.set_page_config(page_title="Customer Retention Insights", page_icon="📊", layout="wide")

# CSS Power BI + Glasmorphism
st.markdown("""<style>
  .block-container { padding-top: 1.5rem; }
  header[data-testid="stHeader"] { position: relative; }
</style>""", unsafe_allow_html=True)

st.title("📊 Customer Retention Insights - Python")
st.caption("Aplicação de IA para aprendizagem de padrões e Melhoria de Insights — Case: Cancelamento de Clientes - Churn")

@st.cache_data
def _load(): return load_data()

try:
  tabela = _load()
except FileNotFoundError:
  st.error("❌ CSV não encontrado em src/data/cancelamentos_sample.csv. Mova o arquivo para lá.")
  st.stop()

# --- KPIs ---
c1, c2, c3, c4 = st.columns(4)
churn = tabela["cancelou"].mean()
c1.metric("Clientes", f"{len(tabela):,}".replace(",", "."))
c2.metric("Taxa de Churn", f"{churn:.2%}")
c3.metric("Cancelados", f"{int(tabela['cancelou'].sum()):,}".replace(",", "."))
c4.metric("Total Gasto (média)", f"R$ {tabela['total_gasto'].mean():,.2f}")

tab1, tab2, tab3 = st.tabs(["📊 Diagnóstico", "🎛️ Análise Dinâmica", "🧪 Simulação de Retenção"])

with tab1:
  st.subheader("Primeiras 5 observações")
  st.dataframe(tabela.head(), use_container_width=True)
  st.subheader("Informações do Dataset")
  st.text(f"{len(tabela)} linhas x {len(tabela.columns)} colunas")
  st.dataframe(tabela.dtypes.rename("Tipo").to_frame().assign(Nulos=tabela.isna().sum()), use_container_width=True)
  st.text("Colunas: " + ", ".join(tabela.columns))

with tab2:
  segmento = st.radio("Segmento", ["Todos", "Cancelados", "Ativos"], horizontal=True)
  kpi = st.selectbox("KPI Alvo", ["total_gasto", "frequencia_uso", "dias_atraso", "ligacoes_callcenter", "tempo_como_cliente"])
  df_view = filtrar(tabela, segmento)
  st.markdown(f"**Base: {len(df_view)} registros | Segmento: {segmento}**")
  st.bar_chart(df_view[kpi].dropna(), use_container_width=True)
  st.caption(f"Média de {kpi}: {df_view[kpi].mean():.1f}")

with tab3:
  st.subheader("Simulação de Cenários de Retenção")
  remover_monthly = st.checkbox("Migrar contratos Monthly para Annual", value=True)
  max_lig = st.slider("Resolver problema em até N ligações", 1, 10, 4)
  max_atraso = st.slider("Ação financeira para atraso até N dias", 5, 60, 20)
  if st.button("🔥 ATUALIZAR SIMULAÇÃO", type="primary"):
    r = simular_retencao(tabela, remover_monthly, max_lig, max_atraso)
    st.success(f"Base Original: {r['antes_total']} clientes | Taxa de Churn: {r['churn_antes']:.2%}")
    for nome, qtd in r["passos"]:
      st.write(f"➖ {nome}: -{qtd} clientes")
    st.success(f"✅ RESULTADO: Nova Taxa de Churn: {r['churn_depois']:.2%} | Redução Relativa: {r['reducao']:.1f}% | Base final: {r['depois_total']} clientes")
    st.dataframe(r["tabela_simulada"]["cancelou"].value_counts(normalize=True), use_container_width=True)
    