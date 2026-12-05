"""Tabela 4 (teste externo) e Figura 5 (ROC: validação cruzada × teste externo) do artigo.

Não retreina nada. Usa as previsões já salvas:
  BUS-BRA ............ resultados/3a_previsoes.pkl, 3f_previsoes_10.pkl (fora do fold)
  Breast-Lesions-USG . resultados/probs_breast_3f.npy, probs_breast_3g.npy,
                       experimento_apagar_lesao_breast_probs.npz (3a, versão "original")
Os AUCs e IC já publicados em resultados/ic_paciente.csv são recalculados aqui e conferidos
(assert), para a tabela e a figura saírem exatamente dos mesmos números.

O que este script acrescenta:
  1) ponto de operação do especialista: BI-RADS >= 4 tratado como "positivo" (é o corte em que
     o laudo recomenda biópsia), com sensibilidade e especificidade (IC 95% de Wilson);
  2) sensibilidade/especificidade do 3a no teste externo, com IC (bootstrap);
  3) a queda de AUC entre os bancos para cada modelo;
  4) a Figura 5.

Saídas:
  resultados/tabela4_teste_externo.csv
  resultados/ponto_especialista_birads.csv
  resultados/graficos/fig5_roc_cv_vs_externo.png  (300 dpi)

Uso: .conda/bin/python scripts/tabela4_figura5.py
"""
import pickle
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

B, SEED = 2000, 42
rng = np.random.default_rng(SEED)


# ------------------------------------------------------------------ utilidades
def auc(y, p):
    """AUC pela estatística de Mann-Whitney (postos médios para empates)."""
    y = np.asarray(y); p = np.asarray(p, dtype=float)
    r = pd.Series(p).rank(method="average").values
    n1, n0 = (y == 1).sum(), (y == 0).sum()
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def roc(y, p):
    """Pontos (1 − especificidade, sensibilidade) para todos os limiares distintos."""
    y = np.asarray(y); p = np.asarray(p, dtype=float)
    limiares = np.r_[np.inf, np.unique(p)[::-1]]
    fpr = [((p >= t) & (y == 0)).sum() / (y == 0).sum() for t in limiares]
    tpr = [((p >= t) & (y == 1)).sum() / (y == 1).sum() for t in limiares]
    return np.array(fpr), np.array(tpr)


def sens_esp(y, pred):
    y = np.asarray(y); pred = np.asarray(pred).astype(bool)
    return (pred & (y == 1)).sum() / (y == 1).sum(), (~pred & (y == 0)).sum() / (y == 0).sum()


def wilson(k, n, z=1.96):
    p = k / n
    centro = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    meia = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return centro - meia, centro + meia


def ic_boot_simples(y, p, func):
    idx = np.arange(len(y))
    v = [func(y[s], p[s]) for s in (rng.choice(idx, len(idx)) for _ in range(B))]
    return np.percentile(v, [2.5, 97.5], axis=0)


def logit(p):
    p = np.clip(np.asarray(p, dtype=float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def regressao_logistica(X, y, iters=50):
    """Igual a scripts/ic_paciente_e_stacking.py (Newton-Raphson, sem regularização relevante)."""
    X = np.column_stack([np.ones(len(X)), X]); w = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ w))
        H = (X * (p * (1 - p))[:, None]).T @ X + 1e-6 * np.eye(len(w))
        passo = np.linalg.solve(H, X.T @ (p - y) + 1e-6 * w); w -= passo
        if np.abs(passo).max() < 1e-10:
            break
    return w


def prever_rl(w, X):
    return 1 / (1 + np.exp(-np.column_stack([np.ones(len(X)), X]) @ w))


# ------------------------------------------------------------------ BUS-BRA (fora do fold)
dados = pd.read_csv("resultados/dados.csv")
y = dados["target_malignant"].values
k = dados["kFold"].values
birads = dados["BIRADS"].astype(int).values

oof = {}
for nome, arq in {"3a": "3a_previsoes.pkl", "3f": "3f_previsoes_10.pkl"}.items():
    p = np.full(len(dados), np.nan)
    for fold, (yt, pr) in enumerate(pickle.load(open(f"resultados/{arq}", "rb")), start=1):
        assert (np.asarray(yt).ravel() == y[k == fold]).all()
        p[k == fold] = np.asarray(pr).ravel()
    oof[nome] = p

feat = lambda p3f, bir: np.column_stack([logit(p3f), bir])
stack = np.full(len(dados), np.nan)
for fold in range(1, 6):
    tr, te = k != fold, k == fold
    stack[te] = prever_rl(regressao_logistica(feat(oof["3f"][tr], birads[tr]), y[tr]),
                          feat(oof["3f"][te], birads[te]))
oof["stack"] = stack

# ------------------------------------------------------------------ Breast-Lesions-USG
breast = pd.read_excel("data/Breast-Lesion/BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx")
breast = breast[breast["BIRADS"].astype(str).str.strip() != "1"].reset_index(drop=True)
yb = (breast["Classification"].astype(str).str.lower() == "malignant").astype(int).values
bir_txt = breast["BIRADS"].astype(str).str.strip()
bir_b = bir_txt.str[0].astype(int).values                                   # 4a/4b/4c -> 4
bir_fino = bir_txt.map({"2": 2, "3": 3, "4a": 4.0, "4b": 4.33, "4c": 4.67, "5": 5}).values

z = np.load("resultados/experimento_apagar_lesao_breast_probs.npz")
assert (z["y"] == yb).all()
ext = {
    "3a": z["original_por_fold"].mean(axis=0),
    "3f": np.load("resultados/probs_breast_3f.npy").reshape(5, -1).mean(axis=0),
    "3g": np.load("resultados/probs_breast_3g.npy").reshape(5, -1).mean(axis=0),
}
ext["stack"] = prever_rl(regressao_logistica(feat(oof["3f"], birads), y), feat(ext["3f"], bir_b))

# conferência com os números já publicados (ic_paciente.csv / experimento_apagar_lesao_breast.csv)
assert abs(auc(y, oof["3f"]) - 0.92203) < 1e-4
assert abs(auc(y, oof["stack"]) - 0.94139) < 1e-3
assert abs(auc(yb, ext["3f"]) - 0.86695) < 1e-4
assert abs(auc(yb, ext["stack"]) - 0.91141) < 1e-3
assert abs(auc(yb, ext["3a"]) - 0.668) < 1e-3

# ------------------------------------------------------------------ ponto do especialista
linhas_pt = []
for banco, yy, bir, corte in [("BUS-BRA", y, birads, 4), ("Breast-Lesions-USG", yb, bir_b, 4)]:
    pred = bir >= corte
    s, e = sens_esp(yy, pred)
    tp, pos = (pred & (yy == 1)).sum(), (yy == 1).sum()
    tn, neg = (~pred & (yy == 0)).sum(), (yy == 0).sum()
    linhas_pt.append({"banco": banco, "regra": "BI-RADS >= 4 = positivo",
                      "sens": s, "sens_IC": "%.3f–%.3f" % wilson(tp, pos), "VP": tp, "malignas": pos,
                      "esp": e, "esp_IC": "%.3f–%.3f" % wilson(tn, neg), "VN": tn, "benignas": neg})
pt = pd.DataFrame(linhas_pt)
pt.to_csv("resultados/ponto_especialista_birads.csv", index=False)

# ------------------------------------------------------------------ Tabela 4
def linha(nome, p_int, p_ext, limiar=True):
    a_ext = auc(yb, p_ext)
    lo, hi = ic_boot_simples(yb, p_ext, auc)
    d = {"Modelo": nome, "AUC BUS-BRA (agrupada)": auc(y, p_int) if p_int is not None else np.nan,
         "AUC teste externo": a_ext, "IC95": "%.3f–%.3f" % (lo, hi)}
    d["Queda"] = d["AUC teste externo"] - d["AUC BUS-BRA (agrupada)"]
    if limiar:
        s, e = sens_esp(yb, p_ext >= 0.5)
        (slo, elo), (shi, ehi) = ic_boot_simples(yb, p_ext, lambda a, b: sens_esp(a, b >= 0.5))
        d.update({"Sens (0,5)": s, "Sens IC": "%.3f–%.3f" % (slo, shi),
                  "Esp (0,5)": e, "Esp IC": "%.3f–%.3f" % (elo, ehi)})
    return d


tab = pd.DataFrame([
    linha("3a (imagem inteira)", oof["3a"], ext["3a"]),
    linha("3f (ROI 3 canais)", oof["3f"], ext["3f"]),
    linha("3g (3f + BI-RADS na rede)", None, ext["3g"]),
    linha("BI-RADS agrupado (2/3/4/5)", birads, bir_b.astype(float), limiar=False),
    linha("BI-RADS com 4a/4b/4c", None, bir_fino, limiar=False),
    linha("3f + BI-RADS (stacking)", oof["stack"], ext["stack"]),
])
tab.loc[tab.Modelo.str.startswith("3g"), "AUC BUS-BRA (agrupada)"] = 0.92261  # ic_paciente.csv
tab["Queda"] = tab["AUC teste externo"] - tab["AUC BUS-BRA (agrupada)"]
tab.to_csv("resultados/tabela4_teste_externo.csv", index=False)
pd.set_option("display.width", 200); pd.set_option("display.max_columns", 20)
print(tab.round(3).to_string(index=False)); print(); print(pt.to_string(index=False))

# ------------------------------------------------------------------ Figura 5
COR = {"3f": "#257de0", "stack": "#00b894", "bir": "#f47230", "3a": "#8a8a8a"}
TINTA, TINTA2, GRADE = "#1f1f1f", "#5c5c5c", "#e6e6e6"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": TINTA2, "axes.labelcolor": TINTA,
                     "xtick.color": TINTA2, "ytick.color": TINTA2, "axes.formatter.use_locale": False})
virgula = plt.FuncFormatter(lambda v, _: f"{v:.1f}".replace(".", ","))
f2 = lambda v: f"{v:.2f}".replace(".", ",")

fig, eixos = plt.subplots(1, 2, figsize=(7.2, 3.7), sharey=True)
paineis = [
    ("A  BUS-BRA\nvalidação cruzada, n = 1.875", y, oof, birads, None),
    ("B  Breast-Lesions-USG\nteste externo, n = 252", yb, ext, bir_b, bir_fino),
]
for ax, (titulo, yy, P, bir, fino) in zip(eixos, paineis):
    ax.plot([0, 1], [0, 1], color=GRADE, lw=1, zorder=0)
    curvas = [("3a", P["3a"], "3a (imagem inteira)", (0, (4, 2)), 1.4),
              ("bir", bir, "BI-RADS (especialista)", (0, (1, 1.5)), 2.0),
              ("3f", P["3f"], "3f (ROI)", "-", 2.0),
              ("stack", P["stack"], "3f + BI-RADS (stacking)", "-", 2.0)]
    for chave, p, rot, estilo, lw in curvas:
        fx, tx = roc(yy, p)
        ax.plot(fx, tx, color=COR[chave], ls=estilo, lw=lw, label=f"{rot}  AUC {f2(auc(yy, p))}")
    if fino is not None:   # BI-RADS com as subcategorias: mesma cor, linha fina, para comparar
        fx, tx = roc(yy, fino)
        ax.plot(fx, tx, color=COR["bir"], lw=1.0, alpha=0.9,
                label=f"BI-RADS com 4a/4b/4c  AUC {f2(auc(yy, fino))}")
    s, e = sens_esp(yy, bir >= 4)
    ax.plot(1 - e, s, "o", ms=8, mfc=COR["bir"], mec="white", mew=2, zorder=5,
            label="Laudo: BI-RADS ≥ 4")
    p3f = P["3f"] >= 0.5
    s3, e3 = sens_esp(yy, p3f)
    ax.plot(1 - e3, s3, "s", ms=7, mfc=COR["3f"], mec="white", mew=2, zorder=5,
            label="3f no limiar 0,5")
    ax.set_title(titulo, loc="left", fontsize=9, color=TINTA, fontweight="bold")
    ax.set_xlabel("1 − especificidade")
    ax.set_xlim(-0.01, 1.01); ax.set_ylim(-0.01, 1.01); ax.set_aspect("equal")
    ax.xaxis.set_major_formatter(virgula); ax.yaxis.set_major_formatter(virgula)
    ax.grid(color=GRADE, lw=0.6); ax.set_axisbelow(True)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    leg = ax.legend(loc="lower right", fontsize=6.6, frameon=True, framealpha=0.92,
                    edgecolor="none", handlelength=2.6, labelcolor=TINTA)
eixos[0].set_ylabel("Sensibilidade")
fig.tight_layout()
fig.savefig("resultados/graficos/fig5_roc_cv_vs_externo.png", dpi=300, bbox_inches="tight", pad_inches=0.08)
print("\nFigura salva em resultados/graficos/fig5_roc_cv_vs_externo.png")
