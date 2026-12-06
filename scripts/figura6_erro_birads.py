"""Figura 6 do artigo (Seção 3.4): onde e com que convicção o 3f erra, por categoria BI-RADS.

Junta as duas figuras antigas numa só:
  - dispersao_probabilidades_3f.png (só BUS-BRA, sem BI-RADS);
  - erro_por_birads.png (barras de erro por BI-RADS).

Como ler:
  - painel A = BUS-BRA (validação cruzada: cada imagem prevista pelo modelo do fold
    em que ela estava no TESTE); painel B = Breast-Lesions-USG (teste externo:
    média dos 5 modelos de fold, sem nenhum ajuste);
  - eixo x: a categoria BI-RADS do especialista; dentro de cada categoria, as
    lesões benignas ficam à esquerda (B) e as malignas à direita (M);
  - eixo y: P(maligno) dada pelo 3f; linha tracejada = limiar 0,5;
  - ponto cinza = acerto; ponto colorido = erro (benigna acima da linha =
    falso positivo; maligna abaixo = falso negativo);
  - no topo de cada categoria: % de erro do 3f (IC 95% de Wilson).

Decisão de desenho: o BI-RADS foi para o eixo x em vez de virar a cor dos pontos.
Com 6 categorias no Breast, 6 cores ficariam difíceis de separar (e para quem tem
daltonismo); no eixo, cada categoria tem a sua coluna e a cor fica livre para
mostrar o que importa, que é o erro.

Não roda modelo nenhum. Confere os números com resultados/erro_por_birads.csv.
Uso (na raiz do projeto): .conda/bin/python scripts/figura6_erro_birads.py
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

LIMIAR = 0.5
ACERTO, ERRO = "#B8C0CC", "#B23A6B"
TEXTO, SUAVE = "#1E1A1D", "#6B7A8F"


def wilson(k, n, z=1.96):
    p = k / n
    centro = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    margem = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return centro - margem, centro + margem


def virgula(v, casas=0):
    return f"{v:.{casas}f}".replace(".", ",")


# ---------------- dados (mesmas fontes do erro_por_birads.py) ----------------
bb = pd.read_csv("resultados/item6_previsoes_por_imagem.csv")
busbra = pd.DataFrame({"BIRADS": bb.BIRADS.astype(str), "y": bb.target_malignant, "p": bb.prob_3f})

br = pd.read_excel("data/Breast-Lesion/BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx")
br = br[br["BIRADS"].astype(str).str.strip() != "1"].reset_index(drop=True)
y_br = (br["Classification"].str.lower() == "malignant").astype(int).values
breast = pd.DataFrame({
    "BIRADS": br.BIRADS.astype(str).str.strip(),
    "y": y_br,
    "p": np.load("resultados/probs_breast_3f.npy").mean(axis=0).ravel(),
})

# ---------------- conferência com a tabela já publicada ----------------
ref = pd.read_csv("resultados/erro_por_birads.csv", dtype={"BIRADS": str})
ref = ref[ref.modelo == "3f"]
for nome, df in [("BUS-BRA", busbra), ("Breast", breast)]:
    for cat, g in df.groupby("BIRADS"):
        erro = ((g.p >= LIMIAR).astype(int) != g.y).mean()
        esperado = ref[(ref.banco == nome) & (ref.BIRADS == cat)].erro_total.item()
        assert abs(erro - esperado) < 1e-9, (nome, cat, erro, esperado)
print("conferido: erro por BI-RADS do 3f bate com resultados/erro_por_birads.csv")

# ---------------- números para o texto da 3.4 ----------------
print("\nbanco  BI-RADS  n  ben  mal  erro  (IC)  FP  FN  | erros 'convictos' (p<0,1 ou p>0,9)")
for nome, df in [("BUS-BRA", busbra), ("Breast", breast)]:
    for cat, g in df.groupby("BIRADS"):
        pred = (g.p >= LIMIAR).astype(int)
        errou = pred != g.y
        fp = int(((pred == 1) & (g.y == 0)).sum())
        fn = int(((pred == 0) & (g.y == 1)).sum())
        lo, hi = wilson(int(errou.sum()), len(g))
        convictos = int((errou & ((g.p < 0.1) | (g.p > 0.9))).sum())
        print(f"{nome:7s} {cat:3s} {len(g):4d} {int((g.y == 0).sum()):4d} {int(g.y.sum()):4d} "
              f"{errou.mean():.3f} ({lo:.3f}–{hi:.3f})  FP {fp}/{int((g.y == 0).sum())}  "
              f"FN {fn}/{int(g.y.sum())}  | convictos {convictos}/{int(errou.sum())}")
    fn_baixo = df[(df.y == 1) & df.BIRADS.isin(["2", "3"])]
    if len(fn_baixo):
        print(f"  {nome}: malignos BI-RADS 2–3 = {len(fn_baixo)}; mediana P(maligno) = "
              f"{fn_baixo.p.median():.3f}; abaixo de 0,1 = {(fn_baixo.p < 0.1).sum()}")

# ---------------- figura ----------------
plt.rcParams.update({"font.size": 8, "axes.edgecolor": SUAVE, "axes.labelcolor": TEXTO,
                     "xtick.color": TEXTO, "ytick.color": SUAVE})
fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.8), dpi=300, sharey=True,
                         gridspec_kw={"width_ratios": [4, 6], "wspace": 0.08})
rng = np.random.default_rng(20)

for ax, (titulo, df) in zip(axes, [
        ("A  BUS-BRA\nvalidação cruzada, n = 1.875", busbra),
        ("B  Breast-Lesions-USG\nteste externo, n = 252", breast)]):
    cats = sorted(df.BIRADS.unique())
    rotulos = []
    for i, cat in enumerate(cats):
        g = df[df.BIRADS == cat]
        for classe, desloc in [(0, -0.2), (1, 0.2)]:
            h = g[g.y == classe]
            if len(h) == 0:
                continue
            x = i + desloc + rng.uniform(-0.13, 0.13, size=len(h))
            errou = (h.p >= LIMIAR).astype(int).values != classe
            s = 2.5 if len(df) > 1000 else 6
            ax.scatter(x[~errou], h.p.values[~errou], s=s, color=ACERTO, alpha=0.7, linewidths=0)
            ax.scatter(x[errou], h.p.values[errou], s=s + 1.5, color=ERRO, alpha=0.95, linewidths=0)
        errou_cat = (g.p >= LIMIAR).astype(int) != g.y
        lo, hi = wilson(int(errou_cat.sum()), len(g))
        ax.text(i, 1.06, f"{virgula(100 * errou_cat.mean())}%", ha="center", va="bottom",
                fontsize=7.5, color=TEXTO, fontweight="bold")
        ax.text(i, 1.035, f"({virgula(100 * lo)}–{virgula(100 * hi)})", ha="center", va="bottom",
                fontsize=5.5, color=SUAVE)
        rotulos.append(f"B  M\n{cat}\n{int((g.y == 0).sum())} / {int(g.y.sum())}")
    ax.set_xticks(range(len(cats)), rotulos, fontsize=6)
    ax.tick_params(axis="x", length=0)
    ax.set_xlim(-0.6, len(cats) - 0.4)
    ax.axhline(LIMIAR, ls="--", lw=0.7, color=SUAVE)
    for i in range(1, len(cats)):
        ax.axvline(i - 0.5, lw=0.4, color="#E3E7EC", zorder=0)
    ax.set_title(titulo, loc="left", fontsize=8.5, color=TEXTO, pad=22)
    for lado in ["top", "right"]:
        ax.spines[lado].set_visible(False)

axes[0].set_ylim(-0.03, 1.03)
axes[0].set_yticks([0, 0.25, 0.5, 0.75, 1], ["0", "0,25", "0,5", "0,75", "1"])
axes[0].set_ylabel("P(maligno) dada pelo 3f")
for ax in axes:
    ax.set_xlabel("BI-RADS do especialista (nº de benignas / malignas)", fontsize=6.5, color=SUAVE)
axes[0].text(-0.6, 1.06, "erro do 3f\n(IC 95%)", ha="right", va="bottom", fontsize=5.5, color=SUAVE)
legenda = [Line2D([], [], marker="o", ls="", color=ACERTO, markersize=4, label="acerto"),
           Line2D([], [], marker="o", ls="", color=ERRO, markersize=4,
                  label="erro (B acima da linha = falso positivo; M abaixo = falso negativo)"),
           Line2D([], [], ls="--", lw=0.7, color=SUAVE, label="limiar 0,5")]
fig.legend(handles=legenda, loc="lower right", bbox_to_anchor=(0.98, -0.1), ncol=3,
           frameon=False, fontsize=6.5)
fig.savefig("resultados/graficos/fig6_erro_por_birads_3f.png", dpi=300,
            bbox_inches="tight", pad_inches=0.08)
print("\nfigura: resultados/graficos/fig6_erro_por_birads_3f.png")
