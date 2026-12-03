from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
CSV_PATH = BASE / "data" / "cancelamentos_sample.csv"

COLUNAS = [
  "idade", "sexo", "tempo_como_cliente", "frequencia_uso", "ligacoes_callcenter", "dias_atraso", "assinatura", "duracao_contrato", "total_gasto", "meses_ultima_interacao", "cancelou"
]

def _normalizar_cancelou(s):
  return (
    s.astype(str).str.strip().str.lower()
    .map(
      {
        "1": True, "1.0": True, "sim": True, "true": True, 
        "0": False, "0.0": False, "nao": False, "não": False, "false": False
      }
    )
    .fillna(pd.to_numeric(s, errors="coerce").fillna(0).astype(bool))
  )

def load_data():
  tabela = pd.read_csv(CSV_PATH)
  if "CustomerID" in tabela.columns: tabela = tabela.drop(columns=["CustomerID"])
  if "cancelou" in tabela.columns: tabela["cancelou"] = _normalizar_cancelou(tabela["cancelou"])
  
  return tabela

def filtrar(tabela, segmento="Todos"):
  if segmento == "Cancelados":
    return tabela[tabela["cancelou"] == True].copy()
  if segmento == "Ativos":
    return tabela[tabela["cancelou"] == False].copy()
  
  return tabela.copy()

def simular_retencao(tabela, remover_monthly=True, max_ligacoes=4, max_atraso=20):
  sim = tabela.copy()
  antes_total = len(sim)
  churn_antes = sim["cancelou"].mean() if len(sim) else 0.0
  passos = []
  if remover_monthly:
    antes = len(sim)
    sim = sim[sim["duracao_contrato"] != "Monthly"]
    passos.append(("Migrar Monthly p/ Annual", antes - len(sim)))
  antes = len(sim)
  sim = sim[sim["ligacoes_callcenter"] <= max_ligacoes]
  passos.append((f"Resolver em ate {max_ligacoes} ligacoes", antes - len(sim)))
  antes = len(sim)
  sim = sim[sim["dias_atraso"] <= max_atraso]
  passos.append((f"Acao p/ atraso ate {max_atraso} dias", antes - len(sim)))
  churn_depois = sim["cancelou"].mean() if len(sim) else 0.0
  reducao = ((churn_antes - churn_depois) / churn_antes * 100) if churn_antes else 0.0
  return {
    "antes_total": antes_total, "depois_total": len(sim),
    "churn_antes": churn_antes, "churn_depois": churn_depois,
    "reducao": reducao, "passos": passos, "tabela_simulada": sim
  }
  