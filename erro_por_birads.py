"""Anotação 4 da professora: % de erro em cada BI-RADS.

Junta, numa tabela só, os dois bancos e os três modelos que mais importam:
  - BUS-BRA (validação cruzada): cada imagem prevista pelo modelo do fold em que
    estava no teste (previsões salvas em item6_previsoes_por_imagem.csv);
  - Breast-Lesions-USG (teste externo): média dos 5 modelos de fold, como no item 7.
    O Breast tem as subcategorias 4a, 4b e 4c; o BUS-BRA só tem "4".

Para cada BI-RADS calculamos três "erros", porque eles dizem coisas diferentes:
  - erro total      = % das lesões classificadas errado (limiar 0,5)
  - falso positivo  = % dos BENIGNOS chamados de malignos
  - falso negativo  = % dos MALIGNOS chamados de benignos (câncer perdido)
e o intervalo de confiança de 95% de Wilson (bom para proporções com n pequeno).

A coluna "% malignos" é a referência do especialista: quanto de câncer existe em
cada nota do BI-RADS (é o que o radiologista "prevê" ao dar a nota).

Uso: .conda/bin/python erro_por_birads.py
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

LIMIAR = 0.5
MODELOS = ["3a", "3f", "3g"]


def wilson(acertos, n, z=1.96):
    """Intervalo de 95% de Wilson para uma proporção (acertos/n)."""
    if n == 0:
        return np.nan, np.nan
    p = acertos / n
    centro = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    margem = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return centro - margem, centro + margem


# ---------------- BUS-BRA ----------------
busbra = pd.read_csv("resultados/item6_previsoes_por_imagem.csv")
busbra = pd.DataFrame({
    "banco": "BUS-BRA",
    "BIRADS": busbra.BIRADS.astype(str),
    "y": busbra.target_malignant,
    **{f"prob_{m}": busbra[f"prob_{m}"] for m in MODELOS},
})

# ---------------- Breast (mesma ordem e filtro do treino_Breast_7.py) ----------------
breast = pd.read_excel("data/Breast-Lesion/BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx")
breast = breast[breast["BIRADS"].astype(str).str.strip() != "1"].reset_index(drop=True)
y_breast = (breast["Classification"].str.lower() == "malignant").astype(int).values
probs_3a = np.load("resultados/experimento_apagar_lesao_breast_probs.npz")
assert (probs_3a["y"] == y_breast).all(), "ordem do Breast diferente da do experimento da Pista 2"
breast = pd.DataFrame({
    "banco": "Breast",
    "BIRADS": breast.BIRADS.astype(str).str.strip(),
    "y": y_breast,
    "prob_3a": probs_3a["original_por_fold"].mean(axis=0),
    "prob_3f": np.load("resultados/probs_breast_3f.npy").mean(axis=0).ravel(),
    "prob_3g": np.load("resultados/probs_breast_3g.npy").mean(axis=0).ravel(),
})

todos = pd.concat([busbra, breast], ignore_index=True)

# ---------------- tabela longa: banco x BI-RADS x modelo ----------------
linhas = []
for (banco, birads), g in todos.groupby(["banco", "BIRADS"]):
    ben, mal = g[g.y == 0], g[g.y == 1]
    for m in MODELOS:
        pred = (g[f"prob_{m}"] >= LIMIAR).astype(int)
        erros = int((pred != g.y).sum())
        fp = int((pred[g.y == 0] == 1).sum())
        fn = int((pred[g.y == 1] == 0).sum())
        lo, hi = wilson(erros, len(g))
        linhas.append({
            "banco": banco, "BIRADS": birads, "modelo": m,
            "n": len(g), "n_benignos": len(ben), "n_malignos": len(mal),
            "pct_malignos": len(mal) / len(g),
            "erro_total": erros / len(g), "erro_ic_inf": lo, "erro_ic_sup": hi,
            "falso_positivo": fp / len(ben) if len(ben) else np.nan,
            "falso_negativo": fn / len(mal) if len(mal) else np.nan,
        })
tab = pd.DataFrame(linhas)
tab.to_csv("resultados/erro_por_birads.csv", index=False)

# ---------------- tabela em formato de artigo (texto) ----------------
def pct(v):
    return "—" if pd.isna(v) else f"{v:.0%}"


for banco in ["BUS-BRA", "Breast"]:
    t = tab[tab.banco == banco]
    print(f"\n=== {banco} ===")
    base = t[t.modelo == "3f"].set_index("BIRADS")[["n", "n_benignos", "n_malignos", "pct_malignos"]]
    saida = base.assign(pct_malignos=base.pct_malignos.map(pct))
    for m in MODELOS:
        tm = t[t.modelo == m].set_index("BIRADS")
        saida[f"erro {m}"] = [f"{e:.0%} ({lo:.0%}–{hi:.0%})"
                              for e, lo, hi in tm[["erro_total", "erro_ic_inf", "erro_ic_sup"]].values]
        saida[f"FP {m}"] = tm.falso_positivo.map(pct)
        saida[f"FN {m}"] = tm.falso_negativo.map(pct)
    print(saida.to_string())

# ---------------- figura ----------------
cores = {"3a": "#a3adb8", "3f": "#2a78d6", "3g": "#1b9e77"}
fig, ax = plt.subplots(1, 2, figsize=(13, 4.6), gridspec_kw={"width_ratios": [4, 6]}, sharey=True)
for a, banco in zip(ax, ["BUS-BRA", "Breast"]):
    t = tab[tab.banco == banco]
    cats = sorted(t.BIRADS.unique())
    x = np.arange(len(cats))
    for k, m in enumerate(MODELOS):
        tm = t[t.modelo == m].set_index("BIRADS").loc[cats]
        desloc = (k - 1) * 0.27
        err = np.vstack([tm.erro_total - tm.erro_ic_inf, tm.erro_ic_sup - tm.erro_total])
        a.bar(x + desloc, tm.erro_total, width=0.26, color=cores[m], label=m,
              yerr=err, capsize=2, error_kw={"elinewidth": 0.8, "ecolor": "#555"})
    base = t[t.modelo == "3f"].set_index("BIRADS").loc[cats]
    a.set_xticks(x, [f"{c}\nn={n}\n{p:.0%} malig." for c, n, p in zip(cats, base.n, base.pct_malignos)],
                 fontsize=8.5)
    a.set_title(banco + (" (validação cruzada)" if banco == "BUS-BRA" else " (teste externo)"),
                loc="left", fontsize=11)
    for lado in ["top", "right"]:
        a.spines[lado].set_visible(False)
ax[0].set_ylabel("% de lesões classificadas errado\n(barra = IC 95% de Wilson)")
ax[0].set_ylim(0, 1)
ax[1].legend(frameon=False, title="modelo", fontsize=9)
fig.suptitle("Erro por categoria BI-RADS: o modelo erra onde a nota do especialista é incerta",
             x=0.01, ha="left", fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig("resultados/graficos/erro_por_birads.png", dpi=150)
print("\nfigura: resultados/graficos/erro_por_birads.png | tabela: resultados/erro_por_birads.csv")
