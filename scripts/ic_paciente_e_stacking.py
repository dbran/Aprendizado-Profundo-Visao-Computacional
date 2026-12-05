"""Intervalos de confiança por paciente e auditoria do stacking 3f + BI-RADS.

Roda só com numpy + pandas (+ openpyxl para ler a planilha do Breast-Lesions-USG).
Não retreina nada: usa as previsões já salvas em resultados/.

Saídas:
  resultados/ic_paciente.csv          IC 95% (bootstrap por paciente) no BUS-BRA e no teste externo
  resultados/stacking_auditoria.csv   stacking refeito, fold a fold, e aplicado ao teste externo
  resultados/diferencas_pareadas.csv  diferenças de AUC pareadas (bootstrap por paciente)
"""
import pickle
import numpy as np
import pandas as pd

B = 2000            # reamostragens
SEED = 42
rng = np.random.default_rng(SEED)


# ---------------------------------------------------------------- utilidades
def rankdata(x):
    """Postos médios (equivalente ao scipy.stats.rankdata)."""
    x = np.asarray(x, dtype=float)
    ordem = np.argsort(x, kind="mergesort")
    inv = np.empty(len(x), dtype=int); inv[ordem] = np.arange(len(x))
    xs = x[ordem]
    novo = np.r_[True, xs[1:] != xs[:-1]]
    denso = novo.cumsum()[inv]
    limites = np.r_[np.nonzero(novo)[0], len(novo)]
    return 0.5 * (limites[denso] + limites[denso - 1] + 1)


def auc(y, p):
    y = np.asarray(y); p = np.asarray(p, dtype=float)
    n1 = (y == 1).sum(); n0 = (y == 0).sum()
    if n1 == 0 or n0 == 0:
        return np.nan
    r = rankdata(p)
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def sens_esp(y, p, limiar=0.5):
    y = np.asarray(y); pred = (np.asarray(p) >= limiar).astype(int)
    sens = ((pred == 1) & (y == 1)).sum() / (y == 1).sum()
    esp = ((pred == 0) & (y == 0)).sum() / (y == 0).sum()
    return sens, esp


def regressao_logistica(X, y, l2=1e-6, iters=50):
    """Regressão logística por Newton-Raphson (IRLS). Retorna os coeficientes (com intercepto)."""
    X = np.column_stack([np.ones(len(X)), X])
    w = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ w))
        g = X.T @ (p - y) + l2 * w
        H = (X * (p * (1 - p))[:, None]).T @ X + l2 * np.eye(len(w))
        passo = np.linalg.solve(H, g)
        w -= passo
        if np.abs(passo).max() < 1e-10:
            break
    return w


def prever_rl(w, X):
    X = np.column_stack([np.ones(len(X)), X])
    return 1 / (1 + np.exp(-X @ w))


def logit(p):
    p = np.clip(np.asarray(p, dtype=float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def ic(valores):
    v = np.asarray(valores); v = v[~np.isnan(v)]
    return np.percentile(v, 2.5), np.percentile(v, 97.5)


def bootstrap_cluster(grupos, func, B=B):
    """Reamostra GRUPOS (pacientes) com reposição; func recebe os índices das linhas."""
    ordem = np.argsort(grupos, kind="mergesort")
    _, inicio, tamanho = np.unique(grupos[ordem], return_index=True, return_counts=True)
    G = len(inicio)
    saida = []
    for _ in range(B):
        s = rng.integers(0, G, size=G)
        n = tamanho[s]
        desloc = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
        idx = ordem[np.repeat(inicio[s], n) + desloc]
        saida.append(func(idx))
    return np.array(saida)


# ---------------------------------------------------------------- BUS-BRA
dados = pd.read_csv("resultados/dados.csv")
y = dados["target_malignant"].values
k = dados["kFold"].values
paciente = dados["Case"].values
birads = dados["BIRADS"].astype(int).values

arquivos = {"3a": "3a_previsoes.pkl", "3b": "3b_previsoes.pkl", "3c": "3c_previsoes_10.pkl",
            "3d": "3d_previsoes_10.pkl", "3e": "3e_previsoes_10.pkl", "3f": "3f_previsoes_10.pkl",
            "3g": "3g_previsoes_10.pkl"}

# probabilidade fora do fold (cada imagem prevista pelo modelo que não a viu)
oof = {}
for nome, arq in arquivos.items():
    prev = pickle.load(open(f"resultados/{arq}", "rb"))
    p = np.full(len(dados), np.nan)
    for fold, (yt, pr) in enumerate(prev, start=1):
        sel = k == fold
        assert (np.asarray(yt).ravel() == y[sel]).all(), f"{nome}: rótulos não batem no fold {fold}"
        p[sel] = np.asarray(pr).ravel()
    oof[nome] = p
oof["BI-RADS"] = birads.astype(float)        # escore ordinal do especialista

# ---------------- stacking refeito: 3f + BI-RADS, fora do fold
def features(p3f, bir):
    return np.column_stack([logit(p3f), bir])

stack = np.full(len(dados), np.nan)
linhas_stack = []
for fold in range(1, 6):
    tr, te = k != fold, k == fold
    w = regressao_logistica(features(oof["3f"][tr], birads[tr]), y[tr])
    stack[te] = prever_rl(w, features(oof["3f"][te], birads[te]))
    linhas_stack.append({"fold": fold, "AUC_3f": auc(y[te], oof["3f"][te]),
                         "AUC_BI-RADS": auc(y[te], birads[te]),
                         "AUC_stacking": auc(y[te], stack[te]),
                         "coef_logit_3f": w[1], "coef_BI-RADS": w[2]})
oof["3f + BI-RADS (stacking)"] = stack
df_stack = pd.DataFrame(linhas_stack)

# ---------------- IC por paciente (BUS-BRA, previsões fora do fold agrupadas)
linhas_ic = []
for nome, p in oof.items():
    a = auc(y, p)
    media_folds = np.mean([auc(y[k == f], p[k == f]) for f in range(1, 6)])
    boot = bootstrap_cluster(paciente, lambda idx: auc(y[idx], p[idx]))
    lo, hi = ic(boot)
    linha = {"banco": "BUS-BRA (validação cruzada)", "modelo": nome,
             "AUC_agrupada": a, "AUC_media_folds": media_folds, "IC95_inf": lo, "IC95_sup": hi}
    if nome != "BI-RADS":
        s, e = sens_esp(y, p)
        bs = bootstrap_cluster(paciente, lambda idx: sens_esp(y[idx], p[idx]))
        linha.update({"sens": s, "sens_IC": "%.3f–%.3f" % ic(bs[:, 0]),
                      "esp": e, "esp_IC": "%.3f–%.3f" % ic(bs[:, 1])})
    linhas_ic.append(linha)

# AUC por paciente (uma nota por paciente: média das vistas)
por_pac = pd.DataFrame({"pac": paciente, "y": y, "p3f": oof["3f"], "p3g": oof["3g"]})
rot_ok = por_pac.groupby("pac")["y"].nunique().max() == 1
agg = por_pac.groupby("pac").agg(y=("y", "first"), p3f=("p3f", "mean"), p3g=("p3g", "mean"))

# ---------------- diferenças pareadas (bootstrap por paciente)
comparacoes = [("3f", "3g"), ("3f", "3e"), ("3f", "3a"), ("3f", "BI-RADS"),
               ("3f + BI-RADS (stacking)", "3f"), ("3f + BI-RADS (stacking)", "BI-RADS"),
               ("3g", "BI-RADS")]
linhas_dif = []
for a_, b_ in comparacoes:
    pa, pb = oof[a_], oof[b_]
    boot = bootstrap_cluster(paciente, lambda idx: auc(y[idx], pa[idx]) - auc(y[idx], pb[idx]))
    lo, hi = ic(boot)
    linhas_dif.append({"banco": "BUS-BRA", "comparacao": f"{a_} − {b_}",
                       "dif_AUC": auc(y, pa) - auc(y, pb), "IC95_inf": lo, "IC95_sup": hi,
                       "p_bilateral_aprox": min(1.0, 2 * min((boot <= 0).mean(), (boot >= 0).mean()))})

# ---------------------------------------------------------------- teste externo
breast = pd.read_excel("data/Breast-Lesion/BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx")
breast = breast[breast["BIRADS"].astype(str).str.strip() != "1"].reset_index(drop=True)
yb = (breast["Classification"].astype(str).str.lower() == "malignant").astype(int).values
bir_b = breast["BIRADS"].astype(str).str.strip().str[0].astype(int).values      # 4a/4b/4c -> 4
ordem_fina = {"2": 2, "3": 3, "4a": 4.0, "4b": 4.33, "4c": 4.67, "5": 5}
bir_fino = breast["BIRADS"].astype(str).str.strip().map(ordem_fina).values
pb3f = np.load("resultados/probs_breast_3f.npy").reshape(5, -1).mean(axis=0)
pb3g = np.load("resultados/probs_breast_3g.npy").reshape(5, -1).mean(axis=0)
assert len(pb3f) == len(yb) == 252

# stacking: regressão treinada em TODO o BUS-BRA (previsões fora do fold), aplicada sem ajuste
w_all = regressao_logistica(features(oof["3f"], birads), y)
pb_stack = prever_rl(w_all, features(pb3f, bir_b))

externo = {"3f": pb3f, "3g": pb3g, "BI-RADS (2/3/4/5)": bir_b.astype(float),
           "BI-RADS (com 4a/4b/4c)": bir_fino, "3f + BI-RADS (stacking)": pb_stack}
idx_b = np.arange(len(yb))                    # uma lesão por paciente -> bootstrap simples
for nome, p in externo.items():
    boot = bootstrap_cluster(idx_b, lambda idx: auc(yb[idx], p[idx]))
    lo, hi = ic(boot)
    linha = {"banco": "Breast-Lesions-USG (teste externo)", "modelo": nome,
             "AUC_agrupada": auc(yb, p), "IC95_inf": lo, "IC95_sup": hi}
    if nome in ("3f", "3g", "3f + BI-RADS (stacking)"):
        s, e = sens_esp(yb, p)
        bs = bootstrap_cluster(idx_b, lambda idx: sens_esp(yb[idx], p[idx]))
        linha.update({"sens": s, "sens_IC": "%.3f–%.3f" % ic(bs[:, 0]),
                      "esp": e, "esp_IC": "%.3f–%.3f" % ic(bs[:, 1])})
    linhas_ic.append(linha)

for a_, b_ in [("3f + BI-RADS (stacking)", "3f"), ("3f + BI-RADS (stacking)", "BI-RADS (com 4a/4b/4c)"),
               ("3f", "BI-RADS (2/3/4/5)"), ("3f", "BI-RADS (com 4a/4b/4c)"), ("3f", "3g")]:
    pa, pb = externo[a_], externo[b_]
    boot = bootstrap_cluster(idx_b, lambda idx: auc(yb[idx], pa[idx]) - auc(yb[idx], pb[idx]))
    lo, hi = ic(boot)
    linhas_dif.append({"banco": "Breast-Lesions-USG", "comparacao": f"{a_} − {b_}",
                       "dif_AUC": auc(yb, pa) - auc(yb, pb), "IC95_inf": lo, "IC95_sup": hi,
                       "p_bilateral_aprox": min(1.0, 2 * min((boot <= 0).mean(), (boot >= 0).mean()))})

# ---------------------------------------------------------------- saída
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 20)
df_ic = pd.DataFrame(linhas_ic); df_dif = pd.DataFrame(linhas_dif)
df_ic.to_csv("resultados/ic_paciente.csv", index=False)
df_stack.to_csv("resultados/stacking_auditoria.csv", index=False)
df_dif.to_csv("resultados/diferencas_pareadas.csv", index=False)

print("=== STACKING refeito, fold a fold ===")
print(df_stack.round(3).to_string(index=False))
print("média ± DP  3f: %.3f ± %.3f | stacking: %.3f ± %.3f | vence o 3f em %d de 5 folds" % (
    df_stack.AUC_3f.mean(), df_stack.AUC_3f.std(), df_stack.AUC_stacking.mean(),
    df_stack.AUC_stacking.std(), (df_stack.AUC_stacking > df_stack.AUC_3f).sum()))
print("coeficientes no BUS-BRA inteiro: intercepto %.3f, logit(3f) %.3f, BI-RADS %.3f" % tuple(w_all))
print("\n=== IC 95%% (bootstrap por paciente, B=%d) ===" % B)
print(df_ic.round(3).to_string(index=False))
print("\nrótulo igual nas duas vistas de cada paciente:", rot_ok)
print("AUC por paciente (média das vistas): 3f %.3f | 3g %.3f | n = %d pacientes" % (
    auc(agg.y, agg.p3f), auc(agg.y, agg.p3g), len(agg)))
print("\n=== Diferenças de AUC pareadas ===")
print(df_dif.round(3).to_string(index=False))
