"""Figuras 3 e 4 do artigo (Seção 3.1), no padrão das demais (vírgula decimal, 300 dpi).

Figura 3: variância entre os 5 folds do BUS-BRA (anotação 1 da professora). AUC (A) e sensibilidade (B)
de cada modelo e do BI-RADS em cada fold de teste. Substitui resultados/graficos/variancia_folds.png.
  - barra cinza = do pior ao melhor fold; traço preto = média;
  - cada fold tem cor E marcador próprios (o mesmo fold em todos os modelos), para ver se o fold difícil
    é o mesmo para todos. Paleta conferida com validate_palette.js (passa nos testes de daltonismo; o
    amarelo tem contraste baixo, por isso o marcador diferente e a legenda).
  - números: resultados/variancia_folds.csv (gerado por variancia_folds.py), conferidos aqui com assert.

Figura 4: curvas de aprendizado do 3f (perda e acurácia por época), no treino e no fold de ajuste. Linha
grossa = média dos 5 folds; linhas finas = cada fold. Marca o mínimo da perda no fold de ajuste.
Substitui resultados/graficos/historico_3f.png. Fonte: resultados/3f_historicos_10.pkl.

Uso (na raiz do projeto): .conda/bin/python scripts/figura3_4_folds_curvas.py
"""
import pickle
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter

TEXTO, SUAVE, GRADE = "#1E1A1D", "#6B7A8F", "#e6e6e6"
COR_FOLD = {1: "#2a78d6", 2: "#1b9e77", 3: "#d6542a", 4: "#7b57c6", 5: "#c49a00"}
MARC_FOLD = {1: "o", 2: "s", 3: "^", 4: "D", 5: "v"}
virgula = FuncFormatter(lambda v, _: f"{v:.2f}".replace(".", ","))
virgula1 = FuncFormatter(lambda v, _: f"{v:.1f}".replace(".", ","))

plt.rcParams.update({"font.size": 7, "axes.edgecolor": SUAVE, "axes.labelcolor": TEXTO,
                     "xtick.color": TEXTO, "ytick.color": SUAVE, "font.family": "DejaVu Sans"})


def limpar(ax):
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    ax.yaxis.grid(True, color=GRADE, lw=0.6)
    ax.set_axisbelow(True)


# =============================== Figura 3 ===============================
pf = pd.read_csv("resultados/variancia_folds.csv")
ORDEM = ["3a", "3b", "3c", "3d", "3e", "3f", "3g", "BI-RADS"]

# conferência com os números citados na Seção 3.1
auc = pf.pivot(index="modelo", columns="fold", values="auc")
sen = pf.pivot(index="modelo", columns="fold", values="sensitivity")
assert (round(auc.loc["3f"].min(), 3), round(auc.loc["3f"].max(), 3)) == (0.886, 0.965)
assert (round(auc.loc["3e"].min(), 3), round(auc.loc["3e"].max(), 3)) == (0.834, 0.945)
assert (round(sen.loc["3c"].min(), 2), round(sen.loc["3c"].max(), 2)) == (0.26, 0.64)
assert round(auc.loc["3f"].mean(), 3) == 0.929 and round(auc.loc["3f"].std(), 3) == 0.030

fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.0), dpi=300)
x = np.arange(len(ORDEM))
for ax, (chave, titulo, ylim) in zip(axes, [("auc", "A  AUC em cada fold de teste", (0.55, 1.0)),
                                           ("sensitivity", "B  Sensibilidade em cada fold de teste", (0, 1.0))]):
    tab = pf.pivot(index="modelo", columns="fold", values=chave).loc[ORDEM]
    ax.vlines(x, tab.min(axis=1), tab.max(axis=1), color="#D5DAE1", lw=7, zorder=1,
              capstyle="round")
    ax.hlines(tab.mean(axis=1), x - 0.3, x + 0.3, color=TEXTO, lw=1.2, zorder=3)
    for f in range(1, 6):
        ax.scatter(x + (f - 3) * 0.09, tab[f], s=13, marker=MARC_FOLD[f], color=COR_FOLD[f],
                   edgecolor="white", linewidth=0.4, zorder=4)
    ax.set_xticks(x, ORDEM, fontsize=6.5)
    ax.axvline(6.5, color="#bbb", lw=0.7, ls=":")
    ax.set_ylim(*ylim)
    ax.yaxis.set_major_formatter(virgula1 if chave == "sensitivity" else virgula)
    ax.set_title(titulo, loc="left", fontsize=7.8, color=TEXTO, fontweight="bold", pad=6)
    limpar(ax)

leg = [Line2D([0], [0], marker=MARC_FOLD[f], color="w", markerfacecolor=COR_FOLD[f], markersize=5,
              label=f"Fold {f}") for f in range(1, 6)]
leg += [Line2D([0], [0], color=TEXTO, lw=1.2, label="Média"),
        Line2D([0], [0], color="#D5DAE1", lw=5, label="Pior a melhor fold")]
fig.legend(handles=leg, loc="upper center", ncol=7, frameon=False, fontsize=6.3,
           bbox_to_anchor=(0.5, 1.04), handletextpad=0.6, columnspacing=1.2)
fig.tight_layout(rect=(0, 0, 1, 0.95), w_pad=2)
fig.savefig("resultados/graficos/fig3_variancia_folds.png", dpi=300, bbox_inches="tight", pad_inches=0.05)
print("figura: resultados/graficos/fig3_variancia_folds.png")
print("\nAUC por fold:\n", auc.loc[ORDEM].round(3).to_string())
print("\nSensibilidade por fold:\n", sen.loc[ORDEM].round(3).to_string())

# =============================== Figura 4 ===============================
h = pickle.load(open("resultados/3f_historicos_10.pkl", "rb"))       # 5 dicionários, um por fold
ep = np.arange(1, len(h[0]["loss"]) + 1)
COR_TR, COR_AJ = "#8a8a8a", "#257de0"                                 # treino cinza; fold de ajuste = azul do 3f

media = {k: np.mean([hf[k] for hf in h], axis=0) for k in ("loss", "val_loss", "accuracy", "val_accuracy")}
emin = int(np.argmin(media["val_loss"])) + 1
assert (emin, round(media["val_loss"][emin - 1], 3), round(media["val_loss"][-1], 3),
        round(media["loss"][-1], 3)) == (6, 0.341, 0.367, 0.226)
va = media["val_accuracy"][7:]
assert (round(va.min(), 3), round(va.max(), 3)) == (0.872, 0.878)

fig, axes = plt.subplots(1, 2, figsize=(7.4, 2.8), dpi=300)
for ax, (k_tr, k_aj, titulo) in zip(axes, [("loss", "val_loss", "A  Perda (entropia cruzada)"),
                                           ("accuracy", "val_accuracy", "B  Acurácia")]):
    for hf in h:
        ax.plot(ep, hf[k_tr], color=COR_TR, lw=0.5, alpha=0.35)
        ax.plot(ep, hf[k_aj], color=COR_AJ, lw=0.5, alpha=0.35)
    ax.plot(ep, media[k_tr], color=COR_TR, lw=2, label="Treino (média dos 5 folds)")
    ax.plot(ep, media[k_aj], color=COR_AJ, lw=2, label="Fold de ajuste (média dos 5 folds)")
    ax.set_xlabel("Época", fontsize=6.5, color=SUAVE)
    ax.set_xticks([1, 5, 10, 15, 20])
    ax.set_xlim(0.5, len(ep) + 0.5)
    ax.yaxis.set_major_formatter(virgula)
    ax.set_title(titulo, loc="left", fontsize=7.8, color=TEXTO, fontweight="bold", pad=6)
    limpar(ax)
a = axes[0]
y = media["val_loss"][emin - 1]
a.plot(emin, y, "o", ms=6, color=COR_AJ, markeredgecolor="white", markeredgewidth=0.8, zorder=5)
a.annotate(f"mínimo na {emin}ª época\n({y:.3f})".replace(".", ","), (emin, y), xytext=(emin + 2.5, y - 0.12),
           fontsize=6, color=TEXTO, arrowprops=dict(arrowstyle="-", color=SUAVE, lw=0.6))
h1, l1 = axes[0].get_legend_handles_labels()
fig.legend(h1, l1, loc="upper center", ncol=2, frameon=False, fontsize=6.5, bbox_to_anchor=(0.5, 1.04))
fig.tight_layout(rect=(0, 0, 1, 0.94), w_pad=2)
fig.savefig("resultados/graficos/fig4_curvas_3f.png", dpi=300, bbox_inches="tight", pad_inches=0.05)
print("\nfigura: resultados/graficos/fig4_curvas_3f.png")
print(f"perda no fold de ajuste: mínimo {media['val_loss'].min():.3f} na época {emin}; "
      f"época 20: {media['val_loss'][-1]:.3f}; perda de treino na 20: {media['loss'][-1]:.3f}")
