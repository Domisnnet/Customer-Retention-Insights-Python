import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from retention_model import load_data, simular_retencao


# --- 1. Constantes ---
C = {
  "bg": "#0d1117",
  "card": "#161b22",
  "accent": "#00A8FF",
  "text": "#c9d1d9",
  "border": "#30363d",
  "danger": "#ff5555",
}

KPI_OPTIONS = {
  "💰 Impacto Financeiro - Total Gasto": "total_gasto",
  "⏱ Engajamento - Frequência de Uso": "frequencia_uso",
  "⚠ Risco Operacional - Dias em Atraso": "dias_atraso",
  "📞 Volume de Suporte - Ligações Call Center": "ligacoes_callcenter",
  "📅 Tempo como Cliente": "tempo_como_cliente",
}

SEGMENT_COLOR = {
  "Todos": "#00A8FF",
  "Cancelados": "#ff5555",
  "Ativos": "#22c55e",
}

st.set_page_config(
  page_title="BI-Python Command Center",
  page_icon="🎛",
  layout="wide",
)


# --- 2. CSS ---
def render_css():
  st.markdown(
    """
    <style>
      .stApp {
        background: linear-gradient(135deg, #0d1117 0%, #1e293b 100%);
        margin: 0;
        padding: 0;
        overflow-x: hidden;
      }
      header[data-testid="stHeader"] {
        display: none !important;
        height: 0 !important;
        min-height: 0 !important;
      }
      [data-testid="stDecoration"] { display: none !important; }
      [data-testid="stToolbar"] { display: none !important; }
      [data-testid="stStatusWidget"] { display: none !important; }
      section[data-testid="stMain"] > div { padding-top: 0 !important; }
      .block-container {
        max-width: 100% !important;
        padding-top: 0 !important;
        padding-bottom: 0 !important;
        padding-left: 3rem !important;
        padding-right: 3rem !important;
        margin: 0 !important;
      }
      .block-container > div[data-testid="stVerticalBlock"] {
        gap: 1.5rem !important;
        padding-top: 0 !important;
      }
      div[data-testid="stTabPanel"] {
        padding-top: 16px !important;
      }
      .element-container:has(style) {
        display: none !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
      }
      .header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        width: calc(100% + 6rem);
        height: 75px;
        padding: 0 28px;
        margin-top: 0;
        margin-bottom: 0;
        margin-left: -3rem;
        margin-right: -3rem;
        background: rgba(10, 15, 30, 0.95);
        border-bottom: 2px solid rgba(0, 168, 255, 0.5);
        box-sizing: border-box;
      }
      .header-left {
        display: flex;
        align-items: center;
        gap: 14px;
      }
      .logo-wrap {
        width: 50px;
        height: 50px;
        border-radius: 14px;
        background: linear-gradient(135deg, #00A8FF, #22c55e);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 26px;
        box-shadow: 0 0 22px rgba(0, 168, 255, 0.5);
        animation: pulse 2.5s infinite;
      }
      .header-title {
        font-size: 21px;
        font-weight: 900;
        background: linear-gradient(90deg, #fff, #00A8FF);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
      }
      .header-sub {
        font-size: 11px;
        color: #94a3b8;
        letter-spacing: 1.2px;
        text-transform: uppercase;
      }
      .header-right {
        display: flex;
        align-items: center;
        gap: 8px;
      }
      .pill {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.4px;
        padding: 6px 10px;
        border-radius: 999px;
        border: 1px solid rgba(255, 255, 255, 0.12);
        background: rgba(255, 255, 255, 0.06);
        color: #cbd5e1;
        white-space: nowrap;
      }
      .pill-gold {
        color: #fbbf24;
        border-color: rgba(245, 158, 11, 0.3);
        background: rgba(245, 158, 11, 0.2);
      }
      .pill-green {
        color: #4ade80;
        border-color: rgba(34, 197, 94, 0.3);
        background: rgba(34, 197, 94, 0.2);
      }
      /* HERO - O CARD DO CHURN QUE ESTA BONITO, NAO MEXER */
      .hero {
        padding: 22px 24px;
        border-radius: 18px;
        background: linear-gradient(90deg, rgba(0, 168, 255, 0.18), rgba(34, 197, 94, 0.12));
        border: 1px solid rgba(0, 168, 255, 0.30);
        margin-top: 0;
        margin-bottom: 1.5rem;
      }
      .hero h2 {
        margin: 0;
        font-size: 26px;
        color: #fff;
      }
      .hero p {
        margin: 6px 0 0 0;
        color: #cbd5e1;
        font-size: 14px;
      }
      /* CARD DO GRAFICO = COPIA EXATA DO HERO, MESMO padding, MESMO radius, MESMO fundo, MESMA borda */
      div[data-testid="stVerticalBlockBorderWrapper"] {
        padding: 22px 24px !important;
        border-radius: 18px !important;
        background: linear-gradient(90deg, rgba(0, 168, 255, 0.18), rgba(34, 197, 94, 0.12)) !important;
        background-color: transparent !important;
        border: 1px solid rgba(0, 168, 255, 0.30) !important;
        box-shadow: none !important;
        margin: 20px 0 !important;
        overflow: hidden !important;
      }
      div[data-testid="stVerticalBlockBorderWrapper"] > div {
        background: transparent !important;
        background-color: transparent !important;
        gap: 1rem !important;
      }
      div[data-testid="stVerticalBlockBorderWrapper"] div[data-testid="stVerticalBlock"] {
        background: transparent !important;
        background-color: transparent !important;
      }
      div[data-testid="stVerticalBlockBorderWrapper"] div[data-testid="stElementContainer"] {
        background: transparent !important;
        background-color: transparent !important;
      }
      .dashboard-epic-top {
        display: flex;
        align-items: flex-start;
        justify-content: space-between;
        gap: 12px;
        padding-bottom: 12px;
        margin-bottom: 12px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.18);
      }
      .dashboard-epic-top-left {
        display: flex;
        flex-direction: column;
        gap: 4px;
      }
      .dashboard-epic-top-left h3 {
        margin: 0;
        font-size: 18px;
        line-height: 1.2;
        color: #fff;
      }
      .dashboard-epic-top-left span {
        display: block;
        margin: 0;
        font-size: 11px;
        line-height: 1.2;
        color: #cbd5e1;
        letter-spacing: 1.2px;
        text-transform: uppercase;
      }
      /* Header Analise - TRANSPARENTE, igual texto do Hero, sem fundo proprio */
      .analise-info {
        background: transparent !important;
        background-color: transparent !important;
        padding: 0 0 12px 0;
        margin: 0 0 4px 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.18);
      }
      .analise-info h3 {
        margin: 0 0 5px 0;
        font-family: sans-serif;
        color: #fff;
        font-size: 20px;
      }
      .analise-info h3 span {
        color: #00A8FF;
      }
      .analise-info-danger h3 span {
        color: #ff5555;
      }
      .analise-info-green h3 span {
        color: #22c55e;
      }
      .analise-info p {
        color: #cbd5e1;
        font-size: 13px;
        margin: 0;
        font-family: sans-serif;
      }
      /* Graficos - TRANSPARENTES, sem retangulo solido */
      div[data-testid="stPlotlyChart"] {
        background: transparent !important;
        background-color: transparent !important;
        padding: 0 !important;
        margin: 0 !important;
      }
      div.stButton > button {
        width: 100%;
        height: 45px;
        font-weight: bold;
        background: #28a745;
        color: white;
        border: none;
        border-radius: 6px;
      }
      .footer {
        display: flex;
        align-items: center;
        justify-content: space-between;
        width: calc(100% + 6rem);
        padding: 14px 28px;
        margin-top: 28px;
        margin-bottom: 0;
        margin-left: -3rem;
        margin-right: -3rem;
        background: rgba(10, 15, 30, 0.9);
        border-top: 2px solid rgba(0, 168, 255, 0.5);
        box-sizing: border-box;
        font-size: 12px;
        color: #94a3b8;
      }
      .footer h4 {
        font-size: 14px;
        font-weight: 700;
        color: #94a3b8;
        margin: 0;
      }
      @keyframes pulse {
        0% { box-shadow: 0 0 12px rgba(0, 168, 255, 0.4); }
        50% { box-shadow: 0 0 28px rgba(0, 168, 255, 0.8); }
        100% { box-shadow: 0 0 12px rgba(0, 168, 255, 0.4); }
      }
    </style>
    """,
    unsafe_allow_html=True,
  )


def render_main_card_color(segmento):
  # Borda segue o segmento, igual Hero mas com a cor do segmento
  cor_hex = SEGMENT_COLOR.get(segmento, SEGMENT_COLOR["Todos"])
  cor_css = ""
  cor_css += "<style>"
  cor_css += "div[data-testid=\"stVerticalBlockBorderWrapper\"] {"
  cor_css += f"border: 1px solid {cor_hex}4D !important; "
  cor_css += "}"
  cor_css += "</style>"
  st.markdown(cor_css, unsafe_allow_html=True)


# --- 3. Header, Hero e Footer ---
def render_header():
  header_html = ""
  header_html += '<div class="header">'
  header_html += '<div class="header-left">'
  header_html += '<div class="logo-wrap">🎛</div>'
  header_html += '<div>'
  header_html += '<div class="header-title">Customer Retention Insights</div>'
  header_html += '<div class="header-sub">Command Center • Churn Analytics</div>'
  header_html += '</div>'
  header_html += '</div>'
  header_html += '<div class="header-right">'
  header_html += '<div class="pill pill-gold">Streamlit</div>'
  header_html += '<div class="pill">Plotly</div>'
  header_html += '<div class="pill pill-green">Python 3</div>'
  header_html += '</div>'
  header_html += '</div>'
  st.markdown(header_html, unsafe_allow_html=True)
  st.markdown('<div style="height: 28px;"></div>', unsafe_allow_html=True)


def render_hero():
  hero_html = ""
  hero_html += '<div class="hero">'
  hero_html += '<h2>O Comando do Churn 📊</h2>'
  hero_html += '<p>Distribuição interativa + Simulação de Retenção: Veja onde o Churn mora e quanto você recupera com cada ação.</p>'
  hero_html += '</div>'
  st.markdown(hero_html, unsafe_allow_html=True)


def render_footer():
  footer_html = ""
  footer_html += '<div class="footer">'
  footer_html += '<div class="footer-left">'
  footer_html += '<h4>© Customer Retention Insights 2026 - Todos os Direitos Reservados</h4>'
  footer_html += '</div>'
  footer_html += '<div class="footer-right">'
  footer_html += '<h4>Python • Streamlit • Plotly</h4>'
  footer_html += '</div>'
  footer_html += '</div>'
  st.markdown(footer_html, unsafe_allow_html=True)


# --- 4. Helpers ---
def load_table():
  try:
    return load_data()
  except FileNotFoundError as e:
    st.error(f"❌ CSV não encontrado. Erro: {e}")
    st.stop()


def filter_by_segment(tabela, segmento):
  if segmento == "Cancelados":
    return tabela[tabela["cancelou"] == True]
  if segmento == "Ativos":
    return tabela[tabela["cancelou"] == False]
  return tabela.copy()


def get_kpi_title(kpi_label):
  return kpi_label.split(" - ")[0].strip()


def get_analise_class(segmento):
  if segmento == "Cancelados":
    return "analise-info analise-info-danger"
  if segmento == "Ativos":
    return "analise-info analise-info-green"
  return "analise-info"


def render_analise_info(titulo_kpi, total_registros, segmento):
  info_html = ""
  info_html += f'<div class="{get_analise_class(segmento)}">'
  info_html += f'<h3>📊 Análise Dinâmica: <span>{titulo_kpi}</span></h3>'
  info_html += f'<p>Base: <strong>{total_registros} registros</strong> | Segmento: {segmento} | Arraste / Zoom / Hover no gráfico</p>'
  info_html += '</div>'
  st.markdown(info_html, unsafe_allow_html=True)


def build_histogram(df_view, kpi, titulo_kpi, segmento):
  cor_barra = C["danger"] if segmento == "Cancelados" else C["accent"]
  if segmento == "Ativos":
    cor_barra = "#22c55e"
  fig_hist = px.histogram(
    df_view,
    x=kpi,
    nbins=30,
    title=f"Distribuição de {titulo_kpi}",
    color_discrete_sequence=[cor_barra],
  )
  fig_hist.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font_color=C["text"],
    title_font_size=15,
    height=380,
    margin=dict(l=40, r=20, t=50, b=40),
  )
  media = df_view[kpi].mean()
  fig_hist.add_vline(
    x=media,
    line_dash="dash",
    line_color="white",
    annotation_text=f"Média: {media:.1f}",
    annotation_font_color="white",
  )
  fig_hist.update_xaxes(gridcolor="rgba(255,255,255,0.18)")
  fig_hist.update_yaxes(gridcolor="rgba(255,255,255,0.18)")
  return fig_hist


def build_donut(churn):
  fig_donut = go.Figure(
    data=[
      go.Pie(
        labels=["Ativos", "Cancelados"],
        values=[(1 - churn) * 100, churn * 100],
        hole=0.62,
        marker_colors=[C["accent"], C["danger"]],
        textinfo="none",
        hoverinfo="label+percent",
        sort=False,
      )
    ]
  )
  fig_donut.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font_color="white",
    showlegend=False,
    title=dict(text="Churn vs Retidos", font=dict(size=14, color="#c9d1d9"), x=0.0, xanchor="left"),
    height=320,
    margin=dict(l=10, r=10, t=40, b=10),
    annotations=[
      dict(
        text=f"{churn:.1%}<br>Churn",
        x=0.5,
        y=0.48,
        font=dict(size=20, color="white"),
        showarrow=False,
      )
    ],
  )
  return fig_donut


# --- 5. Abas ---
def render_command_center(tabela, churn):
  # FORA DO CARD: titulo + controles + botao
  epic_top_html = ""
  epic_top_html += '<div class="dashboard-epic-top">'
  epic_top_html += '<div class="dashboard-epic-top-left">'
  epic_top_html += '<h3>🎛 BI-Python Command Center</h3>'
  epic_top_html += '<span>Dashboard • Distribuição + Churn</span>'
  epic_top_html += '</div>'
  epic_top_html += '<div class="pill pill-gold">LIVE</div>'
  epic_top_html += '</div>'
  st.markdown(epic_top_html, unsafe_allow_html=True)

  col_kpi, col_segmento = st.columns([1.2, 1])
  kpi_label = col_kpi.selectbox("KPI Alvo:", list(KPI_OPTIONS.keys()), index=0)
  segmento = col_segmento.radio("Segmento:", ["Todos", "Cancelados", "Ativos"], horizontal=True)
  kpi = KPI_OPTIONS[kpi_label]
  titulo_kpi = get_kpi_title(kpi_label)
  st.button("🔥 ATUALIZAR PAINEL")

  render_main_card_color(segmento)

  df_view = filter_by_segment(tabela, segmento)
  fig_hist = build_histogram(df_view, kpi, titulo_kpi, segmento)
  fig_donut = build_donut(churn)

  # UNICO CARD: comeca embaixo do botao, de Analise Dinamica ate o fim do grafico
  with st.container(border=True):
    render_analise_info(titulo_kpi, len(df_view), segmento)
    col_hist, col_donut = st.columns([2, 1])
    with col_hist:
      st.plotly_chart(fig_hist, use_container_width=True)
    with col_donut:
      st.plotly_chart(fig_donut, use_container_width=True)


def render_simulation(tabela):
  st.subheader("🧪 Simulação de Cenários de Retenção")
  st.caption("Mesmas 3 regras do gabarito: Monthly cancela / >4 ligações cancela / >20 dias atraso cancela")
  remover_monthly = st.checkbox("Migrar contratos Monthly para Annual", value=True)
  max_ligacoes = st.slider("Resolver em até N ligações", 1, 10, 4)
  max_atraso = st.slider("Ação financeira para atraso até N dias", 5, 60, 20)
  if st.button("🔥 ATUALIZAR SIMULAÇÃO"):
    resultado = simular_retencao(tabela, remover_monthly, max_ligacoes, max_atraso)
    st.success(
      f"Base Original: {resultado['antes_total']} clientes | "
      f"Taxa de Churn: {resultado['churn_antes']:.2%}"
    )
    for nome_passo, qtd in resultado["passos"]:
      st.write(f"➖ {nome_passo}: -{qtd} clientes")
    st.success(
      f"✅ RESULTADO: Nova Taxa de Churn: {resultado['churn_depois']:.2%} | "
      f"Redução Relativa: {resultado['reducao']:.1f}% | "
      f"Base final: {resultado['depois_total']} clientes"
    )


# --- 6. Fluxo principal ---
render_css()
render_header()
render_hero()

tabela = load_table()
churn = tabela["cancelou"].mean()

col_clientes, col_churn, col_cancelados, col_gasto = st.columns(4)
col_clientes.metric("Clientes:", f"{len(tabela):,}".replace(",", "."))
col_churn.metric("Taxa de Churn:", f"{churn:.2%}")
col_cancelados.metric("Cancelados:", f"{int(tabela['cancelou'].sum()):,}".replace(",", "."))
col_gasto.metric("Total Gasto em Média:", f"R$ {tabela['total_gasto'].mean():,.1f}")

tab_cmd, tab_sim = st.tabs(["🎛 Centro de Comando", "🧪 Simulação de Retenção"])

with tab_cmd:
  render_command_center(tabela, churn)

with tab_sim:
  render_simulation(tabela)

render_footer()
