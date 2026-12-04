import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from retention_model import load_data, simular_retencao

# ============================================================
# 1. CONSTANTES - Dark Theme
# ============================================================
C = {
  "bg": "#0d1117",
  "card": "#161b22",
  "accent": "#00A8FF",
  "text": "#c9d1d9",
  "border": "#30363d",
  "danger": "#ff5555",
  "success": "#22c55e",
  "warning": "#fbbf24",
}

KPI_OPTIONS = {
  "💰 Impacto Financeiro - Total Gasto": "total_gasto",
  "⏱ Engajamento - Frequência de Uso": "frequencia_uso",
  "⚠ Risco Operacional - Dias em Atraso": "dias_atraso",
  "📞 Volume de Suporte - Ligações Call Center": "ligacoes_callcenter",
  "📅 Tempo como Cliente": "tempo_como_cliente",
}

SEGMENT_COLOR = { "Todos": "#00A8FF", "Cancelados": "#ff5555", "Ativos": "#22c55e" }

PLOTLY_THEME = dict(
  paper_bgcolor="rgba(0,0,0,0)",
  plot_bgcolor="rgba(0,0,0,0)",
  font=dict(family="Inter, system-ui, sans-serif", color="#c9d1d9", size=12),
  margin=dict(l=20, r=20, t=60, b=20),
  hoverlabel=dict(bgcolor="#161b22", bordercolor="#00A8FF", font_color="#fff")
)

st.set_page_config(
  page_title="Command Center",
  page_icon="🛡️",
  layout="wide",
  initial_sidebar_state="collapsed"
)

# ============================================================
# 2. CSS E ESTILIZAÇÃO
# ============================================================
def render_css():
  st.html("""
    <style>
      html, body {
        margin: 0 !important;
        padding: 0 !important;
        overflow-x: hidden !important;
        max-width: 100vw !important;
      }
      .stApp {
        margin-top: 0 !important;
        background: linear-gradient(135deg, #0d1117 50%, #1e293b 100%);
        overflow-x: hidden !important;
        max-width: 100vw !important;
      }
      .block-container {
        padding-top: 0 !important;
        padding-bottom: 0 !important;
        margin-top: 0 !important;
      }
      header[data-testid="stHeader"],
      [data-testid="stDecoration"],
      [data-testid="stToolbar"],
      [data-testid="stStatusWidget"] { display: none !important; height: 0 !important; }
      .stApp > header { display: none !important; }
      .custom-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        position: relative;
        width: 100vw;
        height: 88px;
        padding: 0 40px;
        margin-left: calc(-50vw + 50%);
        margin-top: 0;
        margin-bottom: 28px;
        background: rgba(10, 15, 30, 0.95);
        border-bottom: 3px solid rgba(0, 168, 255, 0.5);
        box-sizing: border-box;
        backdrop-filter: blur(8px);
        z-index: 999;
      }
      .custom-header-left { display: flex; align-items: center; gap: 18px; }
      .epic-logo {
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;
        width: 56px;
        height: 56px;
        border-radius: 16px;
        background: linear-gradient(135deg, rgba(0,168,255,0.2), rgba(34,197,94,0.2));
        border: 3px solid rgba(0, 168, 255, 0.8);
        box-shadow: 0 0 24px rgba(0, 168, 255, 0.4);
        animation: pulse 2.6s infinite;
        flex-shrink: 0;
      }
      .epic-logo::before {
        content: "🛡️";
        font-size: 32px;
        filter: drop-shadow(0 0 5px rgba(255,255,255,0.5));
      }
      .custom-header-title {
        font-size: 22px;
        font-weight: 900;
        background: linear-gradient(90deg, #ffffff 0%, #00A8FF 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: 0.5px;
      }
      .custom-header-sub {
        font-size: 11px;
        color: #94a3b8;
        letter-spacing: 1.5px;
        text-transform: capitalize;
        margin-top: 2px;
      }
      .custom-header-right { display: flex; align-items: center; gap: 14px; padding-right: 20px; }
      .pill {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.5px;
        padding: 8px 16px;
        border-radius: 999px;
        border: 3px solid rgba(255, 255, 255, 0.3);
        background: rgba(255, 255, 255, 0.06);
        color: #cbd5e1;
        white-space: nowrap;
        transition: all .2s ease;
      }
      .pill:hover { background: rgba(255, 255, 255, 0.12); }
      .pill-gold  { color: #fbbf24; border-color: rgba(245,158,11,0.35); background: rgba(245,158,11,0.18); }
      .pill-green { 
        color: #4ade80; 
        border-color: rgba(34,197,94,0.35);  
        background: rgba(34,197,94,0.18); 
      }
      .hero {
        padding: 22px 24px;
        border-radius: 18px;
        background: linear-gradient(90deg, rgba(0,168,255,0.18), rgba(34,197,94,0.12));
        border: 3px solid rgba(0,168,255,0.5);
        margin-bottom: 1.5rem;
        animation: fadeIn .5s ease-out;
      }
      .hero h2 { margin: 0; font-size: 26px; color: #fff; }
      .hero p  { margin: 6px 0 0 0; color: #cbd5e1; font-size: 14px; }
      .kpi-card {
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 18px 20px;
        border-radius: 14px;
        background: #161b22;
        border: 3px solid #30363d;
        border-left: 4px solid var(--kpi-accent, #00A8FF);
        transition: transform .2s ease, box-shadow .2s ease;
        animation: fadeIn .5s ease-out;
      }
      .kpi-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 28px rgba(0,168,255,0.20);
      }
      .kpi-icon {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 46px;
        height: 46px;
        border-radius: 12px;
        background: rgba(255,255,255,0.05);
        font-size: 22px;
      }
      .kpi-label {
        font-size: 11px;
        letter-spacing: 1.1px;
        text-transform: uppercase;
        color: #94a3b8;
        font-weight: 700;
      }
      .kpi-value { font-size: 24px; font-weight: 900; color: #ffffff; line-height: 1.1; }
      .kpi-delta { font-size: 12px; font-weight: 600; }
      .kpi-delta.up   { color: #4ade80; }
      .kpi-delta.down { color: #ff5555; }
      div[class*="st-key-card_bi_"] {
        padding: 22px 24px !important;
        border-radius: 18px !important;
        background: linear-gradient(90deg, rgba(0,168,255,0.18), rgba(34,197,94,0.12)) !important;
        border: 3px solid rgba(0,168,255,0.5) !important;
        box-shadow: none !important;
        overflow: hidden !important;
      }
      div[class*="st-key-card_bi_"] div[data-testid="stVerticalBlockBorderWrapper"],
      div[class*="st-key-card_bi_"] div[data-testid="stVerticalBlock"] {
        background: transparent !important;
        border: none !important;
      }
      .analise-info {
        background: transparent !important;
        padding: 0 0 12px 0;
        margin: 0 0 4px 0;
        border-bottom: 3px solid rgba(255,255,255,0.5);
      }
      .analise-info h3 { margin: 0 0 5px 0; color: #fff; font-size: 20px; }
      .analise-info h3 span { color: #00A8FF; }
      .analise-info-danger h3 span { color: #ff5555; }
      .analise-info-green  h3 span { color: #22c55e; }
      .analise-info p { color: #cbd5e1; font-size: 13px; margin: 0; }
      .insight-box {
        display: flex;
        align-items: flex-start;
        gap: 12px;
        padding: 14px 18px;
        margin-top: 12px;
        border-radius: 12px;
        background: rgba(0, 168, 255, 0.08);
        border: 3px solid rgba(0, 168, 255, 0.5);
        color: #cbd5e1;
        font-size: 13px;
      }
      .insight-box strong { color: #00A8FF; }
      div.stButton > button {
        width: 100%;
        height: 45px;
        font-weight: bold;
        background: linear-gradient(90deg, #00A8FF, #22c55e);
        color: white;
        border: none;
        border-radius: 10px;
        transition: filter .2s ease, transform .2s ease;
      }
      div.stButton > button:hover { filter: brightness(1.15); transform: translateY(-1px); }
      .custom-footer {
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;
        width: 100vw;
        height: 88px;
        padding: 0 40px;
        margin-left: calc(-50vw + 50%);
        margin-top: 40px;
        background: rgba(10, 15, 30, 0.95);
        border-top: 3px solid rgba(0, 168, 255, 0.5);
        box-sizing: border-box;
        backdrop-filter: blur(8px);
      }
      .custom-footer-left { display: flex; align-items: center; gap: 18px; }
      .footer-epic-logo {
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;
        width: 56px;
        height: 56px;
        background: transparent;
        box-shadow: none;
        flex-shrink: 0;
      }
      .footer-epic-logo::before {
        content: "🛡️";
        font-size: 32px;
        animation: pulse-icon 2.6s infinite;
        filter: drop-shadow(0 0 8px rgba(0, 168, 255, 0.8));
      }
      .custom-footer-title {
        font-size: 22px;
        font-weight: 900;
        background: linear-gradient(90deg, #ffffff 0%, #00A8FF 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: 0.5px;
      }
      .custom-footer-sub {
        font-size: 15px;
        color: #94a3b8;
        letter-spacing: 1.5px;
        text-transform: capitalize;
        margin-top: 2px;
      }
      @keyframes pulse {
        0%   { box-shadow: 0 0 12px rgba(0,168,255,0.4); }
        50%  { box-shadow: 0 0 28px rgba(0,168,255,0.8); }
        100% { box-shadow: 0 0 12px rgba(0,168,255,0.4); }
      }
      @keyframes pulse-icon {
        0%   { filter: drop-shadow(0 0 4px rgba(0,168,255,0.4)); }
        50%  { filter: drop-shadow(0 0 18px rgba(0,168,255,1)); }
        100% { filter: drop-shadow(0 0 4px rgba(0,168,255,0.4)); }
      }
      @keyframes fadeIn {
        from { opacity: 0; transform: translateY(6px); }
        to   { opacity: 1; transform: translateY(0); }
      }
      /* Tablets e Telas Médias */
      @media (max-width: 768px) {
        .custom-header {  flex-direction: column;  height: auto;  padding: 16px;  gap: 12px; }
        .custom-header-left {  gap: 12px;  justify-content: center;  width: 100%; }
        .custom-header-right { margin-top: 0;  justify-content: center;  width: 100%; padding-right: 0; }
        .custom-footer { height: auto; padding: 16px; justify-content: center; }
        .custom-footer-left { flex-direction: column; text-align: center; gap: 8px; }
      }
      /* Celulares (menos de 480px) */
      @media (max-width: 480px) {
        .custom-header-title, 
        .custom-footer-title {  font-size: 12px; }
        .custom-header-sub, 
        .custom-footer-sub {  font-size: 10px; }
        .pill { display: none; }
        .epic-logo, .footer-epic-logo { width: 44px; height: 44px; }
        .epic-logo::before, .footer-epic-logo::before { font-size: 24px; }
      }
    </style>"""
  )
  
def render_main_card_color(segmento):
  cor = SEGMENT_COLOR.get(segmento, SEGMENT_COLOR["Todos"])
  st.html(f"""
    <style>div[class*="st-key-card_bi_main"] {{ border: 3px solid {cor}4D !important; }}</style>"""
  )

# ============================================================
# 3. COMPONENTES VISUAIS
# ============================================================
def render_header():
  st.html(f"""
    <div class="custom-header">
      <div class="custom-header-left">
        <div class="epic-logo"></div>
        <div>
          <div class="custom-header-title">Customer Retention Insights</div>
          <div class="custom-header-sub">Command Center</div>
        </div>
      </div>
      <div class="custom-header-right">
        <div class="pill pill-gold">Streamlit</div>
        <div class="pill">Plotly</div>
        <div class="pill pill-green">Python 3</div>
      </div>
    </div>"""
  )

def render_hero():
  st.html(f"""
    <div class="hero">
      <h2>O Comando do Churn 📊</h2>
      <p>
        Distribuição Interativa + Simulação de Retenção — Veja onde o Churn mora e quanto você recupera com cada ação.
      </p>
    </div>"""
  )

def render_footer():
  st.html("""
    <div class="custom-footer">
      <div class="custom-footer-left">
        <div class="footer-epic-logo"></div>
        <div>
          <div class="custom-footer-title">Customer Retention Insights</div>
          <div class="custom-footer-sub">© 2026 — Todos os Direitos Reservados</div>
        </div>
      </div>
    </div>"""
  )

# ============================================================
# 4. HELPERS E GRÁFICOS
# ============================================================
def load_table():
  try: return load_data()
  except FileNotFoundError as e:
    st.error(f"❌ CSV não encontrado. Erro: {e}")
    st.stop()

def filter_by_segment(tabela, segmento):
  if segmento == "Cancelados": return tabela[tabela["cancelou"] == True]
  if segmento == "Ativos": return tabela[tabela["cancelou"] == False]
  return tabela.copy()

def get_kpi_title(kpi_label): return kpi_label.split(" - ")[-1].strip()

def get_analise_class(segmento):
  if segmento == "Cancelados": return "analise-info analise-info-danger"
  if segmento == "Ativos": return "analise-info analise-info-green"
  return "analise-info"

def render_analise_info(titulo_kpi, total_registros, segmento):
  st.html(f"""
    <div class="{get_analise_class(segmento)}">
      <h3>📊 Análise Dinâmica: <span>{titulo_kpi}</span></h3>
      <p>Base: <strong>{total_registros} registros</strong> | Segmento: {segmento} | Arraste / Zoom / Hover no gráfico</p>
    </div>"""
  )

def build_histogram(df_view, kpi, titulo_kpi, segmento):
  cor_barra = (
    C["danger"] if segmento == "Cancelados"
    else C["success"] if segmento == "Ativos"
    else C["accent"]
  )
  fig = px.histogram(df_view, x=kpi, nbins=30, color_discrete_sequence=[cor_barra])
  fig.update_traces(
    marker_line_color="rgba(255,255,255,0.15)", marker_line_width=0.5,
    hovertemplate=f"<b>{titulo_kpi}: %{{x}}</b><br>Clientes: %{{y}}<extra></extra>",
  )
  fig.update_layout(**PLOTLY_THEME)
  fig.update_layout(
    title=dict(
      text=f"Distribuição de {titulo_kpi}", font=dict(size=15, color="#ffffff"), x=0.0,xanchor="left"),
    height=380, bargap=0.05, showlegend=False,
  )
  if len(df_view) > 0:
    media = df_view[kpi].mean()
    fig.add_vline(
      x=media, line_dash="dash", line_color="white", annotation_text=f"Média: {media:.1f}", annotation_font_color="white",annotation_position="top"
    )
  fig.update_xaxes(gridcolor="rgba(255,255,255,0.10)", zeroline=False)
  fig.update_yaxes(gridcolor="rgba(255,255,255,0.10)", zeroline=False)
  return fig

def build_gauge(churn):
  pct = churn * 100
  if pct < 30: cor, label = C["success"], "SAUDÁVEL"
  elif pct < 50: cor, label = C["warning"], "ATENÇÃO"
  else: cor, label = C["danger"], "CRÍTICO"
  fig = go.Figure(go.Indicator(
    mode="gauge+number", value=pct,
    number={"suffix": "%", "font": {"size": 40, "color": "#ffffff", "family": "Inter"}},
    title={"text": f"Taxa de Churn<br><span style='font-size:11px;color:{cor};letter-spacing:2px;{label}</span>", "font": {"size": 13, "color": "#c9d1d9"}},
    gauge={
      "axis": {
        "range": [0, 100], "tickcolor": "#475569", "tickfont": {"color": "#94a3b8", "size": 9}, "tickvals": [0, 25, 50, 75, 100]
      },
      "bar": {"color": cor, "thickness": 0.32},
      "bgcolor": "rgba(255,255,255,0.04)", "borderwidth": 0,
      "steps": [
        {"range": [0, 30],   "color": "rgba(34,197,94,0.14)"},
        {"range": [30, 50],  "color": "rgba(245,158,11,0.14)"},
        {"range": [50, 100], "color": "rgba(255,85,85,0.14)"}
      ],
      "threshold": {"line": {"color": "#ffffff", "width": 3}, "thickness": 0.85, "value": pct}
    }
  ))
  fig.update_layout(**PLOTLY_THEME)
  fig.update_layout(height=320, margin=dict(t=50, b=10, l=20, r=20)) # Ajuste fino no Gauge
  return fig

def gerar_insight(df_view, kpi, titulo_kpi, segmento):
  if df_view.empty: return "Sem dados para gerar insight neste segmento."
  media = df_view[kpi].mean()
  mediana = df_view[kpi].median()
  p90 = df_view[kpi].quantile(0.90)
  return (
    f"Entre os clientes <strong>{segmento.lower()}</strong>, a média de <strong>{titulo_kpi}</strong> é <strong>{media:.1f}</strong> "
    f"(mediana {mediana:.1f}). O top 10% concentra valores acima de <strong>{p90:.1f}</strong> — considere priorizar ações nessa faixa."
  )

# ============================================================
# 5. UI - KPIs E FILTROS
# ============================================================
def render_kpi_cards(tabela, churn):
  total = len(tabela)
  cancelados = int(tabela["cancelou"].sum())
  gasto_medio = tabela["total_gasto"].mean()
  kpis = [
    ("👥","Clientes:", f"{total:,}".replace(",", "."), "Base total analisada", C["accent"], "up"),
    ("📉","Taxa de Churn:", f"{churn:.2%}", "Cancelamentos / base", C["danger"], "down"),
    ("🚪","Cancelados:", f"{cancelados:,}".replace(",", "."), "Clientes perdidos", C["warning"], "down"),
    ("💰","Gasto Médio:", f"R$ {gasto_medio:,.1f}", "Por cliente", C["success"], "up")
  ]
  cols = st.columns(4)
  for col, (icon, label, value, delta, accent, direction) in zip(cols, kpis):
    with col:
      arrow = "▲" if direction == "up" else "▼"
      st.html(f"""
        <div class="kpi-card" style="--kpi-accent:{accent};">
          <div class="kpi-icon">{icon}</div>
          <div class="kpi-body">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-delta {direction}">{arrow} {delta}</div>
          </div>
        </div>"""
      ) 

def render_filtros():
  st.markdown('<div class="ribbon-label">🔍 Filtros do Painel</div>', unsafe_allow_html=True)
  col_kpi, col_seg, col_btn = st.columns([1.4, 1.1, 0.6])
  kpi_label = col_kpi.selectbox("KPI Alvo", list(KPI_OPTIONS.keys()), index=0)
  segmento = col_seg.radio("Segmento", ["Todos", "Cancelados", "Ativos"], horizontal=True)
  with col_btn:
    st.markdown('<div style="height: 26px;"></div>', unsafe_allow_html=True)
    atualizar = st.button("🔥 ATUALIZAR")
  return kpi_label, segmento, atualizar

# ============================================================
# 6. ABAS
# ============================================================
def render_command_center(tabela, churn_global):
  st.markdown("""
    <div class="dashboard-epic-top" style="
      display:flex;
      justify-content:space-between; 
      align-items:flex-start;
      padding-bottom:12px;
      margin-bottom:8px; 
      border-bottom:3px solid rgba(255,255,255,0.3);"
    >
    <div>
      <h3 style="margin:0;font-size:18px;color:#fff;">🎮 Customer Retention</h3>
      <span style="
        font-size:11px;
        letter-spacing:1.2px;
        color:#cbd5e1;
        text-transform:capitalize;"
      >Dashboard • Distribuição + Churn</span>
      </div>
      <div class="pill pill-gold">LIVE</div>
    </div>"""
  , unsafe_allow_html=True)

  kpi_label, segmento, _ = render_filtros()
  kpi = KPI_OPTIONS[kpi_label]
  titulo_kpi = get_kpi_title(kpi_label)
  render_main_card_color(segmento)
  df_view = filter_by_segment(tabela, segmento)
  churn_view = df_view["cancelou"].mean() if len(df_view) > 0 else 0.0
  fig_hist = build_histogram(df_view, kpi, titulo_kpi, segmento)
  fig_gauge = build_gauge(churn_view)
  with st.container(border=True, key="card_bi_main"):
    render_analise_info(titulo_kpi, len(df_view), segmento)
    col_hist, col_gauge = st.columns([2, 1])
    with col_hist: st.plotly_chart(fig_hist, use_container_width=True)
    with col_gauge: st.plotly_chart(fig_gauge, use_container_width=True)

  st.html(f"""
    <div class="insight-box">
      <div style="font-size:20px;">💡</div>
      <div>
        <strong>Insight automático:</strong> {gerar_insight(df_view, kpi, titulo_kpi, segmento)}
      </div>
    </div>"""
  )

def render_simulation(tabela):
  st.subheader("🧪 Simulação de Cenários de Retenção")
  st.caption("Regras: Monthly cancela / >4 ligações cancela / >20 dias atraso cancela")
  remover_monthly = st.checkbox("Migrar contratos Monthly para Annual", value=True)
  max_ligacoes = st.slider("Resolver em até N ligações", 1, 10, 4)
  max_atraso = st.slider("Ação financeira para atraso até N dias", 5, 60, 20)
  if st.button("🔥 ATUALIZAR SIMULAÇÃO"):
    resultado = simular_retencao(tabela, remover_monthly, max_ligacoes, max_atraso)
    st.success(
      f"Base Original: {resultado['antes_total']} clientes | Taxa de Churn: {resultado['churn_antes']:.2%}"
    )
    for nome_passo, qtd in resultado["passos"]: st.write(f"➖ {nome_passo}: -{qtd} clientes")
    st.success(f"✅ RESULTADO: Nova Taxa de Churn: {resultado['churn_depois']:.2%} | Redução Relativa: {resultado['reducao']:.1f}% | Base final: {resultado['depois_total']} clientes")

# ============================================================
# 7. FLUXO PRINCIPAL
# ============================================================
render_css()
render_header()
render_hero()
tabela = load_table()
churn = tabela["cancelou"].mean()
render_kpi_cards(tabela, churn)
tab_cmd, tab_sim = st.tabs(["🕹️ Centro de Comando", "🧪 Simulação de Retenção"])
with tab_cmd: render_command_center(tabela, churn)
with tab_sim: render_simulation(tabela)
render_footer()
