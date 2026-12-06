"""Figura 9 do artigo (Seção 3.6): quanto o 3f depende da máscara desenhada pelo especialista?

  A  Exemplo: uma lesão maligna (a primeira do fold 1) com as 7 máscaras; canal 0 do 3f com o contorno
     da máscara alterada, e a P(maligno) dada pelo modelo do fold 1 em cada versão.
  B  Mudança de AUC em relação à máscara original (IC 95% pareado), BUS-BRA e teste externo.
  C  Mudança de sensibilidade no limiar de 0,5 (IC 95% pareado), BUS-BRA e teste externo.

Fontes (nada é retreinado):
  - experimento_mascara_3f_probs.npz  (probabilidades de cada versão, gravadas por experimento_mascara_3f.py)
  - experimento_mascara_3f_ic_pareado.csv (IC pareado; por paciente no BUS-BRA; scripts/ic_perturbacoes_mascara.py)
  - as funções de alteração e de montagem da entrada são copiadas de experimento_mascara_3f.py
    (lidas do arquivo, para não haver duas versões).

Também imprime, para o texto da 3.6, AUC agrupada, sensibilidade e especificidade de cada versão.
Uso (na raiz do projeto): .conda/bin/python scripts/figura9_mascara.py
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from sklearn.metrics import roc_auc_score

# ---- funções do experimento original (do "def disco" até antes do "def ler") ----
fonte = open("experimento_mascara_3f.py", encoding="utf-8").read()
trecho = fonte[fonte.index("def disco"):fonte.index("def ler")]
import sys; sys.path.insert(0, ".")               # bus_bra_funcoes.py está na raiz do projeto
from scipy import ndimage                          # noqa: E402  (usado pelo trecho)
from bus_bra_funcoes import _resize_pad            # noqa: E402,F401
exec(trecho)
from PIL import Image                              # noqa: E402

TEXTO, SUAVE, GRADE = "#1E1A1D", "#6B7A8F", "#E3E7EC"
BUSBRA, BREAST = "#3b6ea8", "#d0702a"
NOMES = ["original", "dilatacao_10", "dilatacao_20", "erosao_10", "erosao_20", "elipse", "retangulo"]
ROT = {"original": "Original", "dilatacao_10": "10% mais\nfolgada", "dilatacao_20": "20% mais\nfolgada",
       "erosao_10": "10% mais\njusta", "erosao_20": "20% mais\njusta", "elipse": "Elipse",
       "retangulo": "Retângulo"}


def v(x, casas=2):
    return f"{x:.{casas}f}".replace(".", ",")


# ---------------- dados ----------------
dados = pd.read_csv("resultados/dados.csv")
y = np.load("resultados/y.npy")
P = np.load("resultados/experimento_mascara_3f_probs.npz")
br = pd.read_excel("data/Breast-Lesion/BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx")
br = br[br["BIRADS"].astype(str).str.strip() != "1"].reset_index(drop=True)
yb = (br["Classification"].str.lower() == "malignant").astype(int).values
ic = pd.read_csv("resultados/experimento_mascara_3f_ic_pareado.csv")

# ---------------- números para o texto ----------------
print("versão          | BUS-BRA AUC  sens  esp  mudou | Breast AUC  sens  esp  mudou")
for n in NOMES:
    linha = f"{n:15s} |"
    for prefixo, yy in [("busbra", y), ("breast", yb)]:
        p, p0 = P[f"{prefixo}_{n}"], P[f"{prefixo}_original"]
        pred = p >= 0.5
        linha += (f" {roc_auc_score(yy, p):.3f} {pred[yy == 1].mean():.3f} {(~pred[yy == 0]).mean():.3f}"
                  f" {(pred != (p0 >= 0.5)).mean():.3f} |")
    print(linha)
mal = y == 1
print(f"\nBUS-BRA, malignas: P(maligno) mediana original = {np.median(P['busbra_original'][mal]):.3f}; "
      f"elipse = {np.median(P['busbra_elipse'][mal]):.3f}")
print(f"Breast, malignas:  P(maligno) mediana original = {np.median(P['breast_original'][yb == 1]):.3f}; "
      f"elipse = {np.median(P['breast_elipse'][yb == 1]):.3f}")

# ---------------- figura ----------------
plt.rcParams.update({"font.size": 7.5})
fig = plt.figure(figsize=(7.4, 5.4), dpi=300)
topo = fig.add_gridspec(2, 1, height_ratios=[1.05, 2.0], hspace=0.38)
g_ex = topo[0].subgridspec(1, len(NOMES), wspace=0.06)
g_baixo = topo[1].subgridspec(1, 2, wspace=0.12)

i = int(np.where((dados.kFold.values == 1) & (y == 1))[0][0])
img = np.asarray(Image.open(dados.link_imagem[i]).convert("L"), dtype=np.float32)
m0 = np.asarray(Image.open(dados.link_mascara[i]).convert("L"), dtype=np.float32) > 0
for k, n in enumerate(NOMES):
    a = fig.add_subplot(g_ex[k])
    e = montar_entrada(img, alterar(m0, n))       # noqa: F821  (definida pelo exec)
    a.imshow(e[..., 0], cmap="gray", vmin=0, vmax=1)
    a.contour(e[..., 2], levels=[0.5], colors="#E0A000", linewidths=0.7)
    p = P["busbra_" + n][i]
    a.set_title(ROT[n], fontsize=6.5, color=TEXTO, pad=3)
    a.text(0.5, -0.08, f"P = {v(p)}", transform=a.transAxes, ha="center", va="top", fontsize=7,
           color=("#B23A6B" if p < 0.5 else TEXTO), fontweight="bold")
    a.set_xticks([]); a.set_yticks([])
    for s in a.spines.values():
        s.set_visible(False)
    if k == 0:
        a.text(-0.08, 1.32, "A  Uma lesão maligna do BUS-BRA com as sete máscaras (P em destaque = "
               "classificada como benigna)", transform=a.transAxes, fontsize=8, color=TEXTO, va="bottom")

VERS = NOMES[1:]
yy_pos = np.arange(len(VERS))[::-1]


def painel(ax, col, titulo, xlim, mostrar_rotulos, marcas):
    for yi, n in zip(yy_pos, VERS):
        for desloc, banco, cor in [(0.14, "BUS-BRA", BUSBRA), (-0.14, "Breast-Lesions-USG", BREAST)]:
            r = ic[(ic.banco == banco) & (ic.versao == n)].iloc[0]
            lo, hi = [float(t) for t in r[f"{col}_IC"].split(" a ")]
            ax.plot([lo, hi], [yi + desloc] * 2, color=cor, lw=1.2)
            ax.scatter(r[col], yi + desloc, s=20, color=cor, zorder=3)
    ax.axvline(0, color=SUAVE, lw=0.8)
    for yi in yy_pos[1:]:
        ax.axhline(yi + 0.5, color=GRADE, lw=0.5, zorder=0)
    ax.set_yticks(yy_pos, [ROT[n].replace("\n", " ") for n in VERS] if mostrar_rotulos else [])
    ax.set_xlim(*xlim)
    ax.set_xticks(marcas)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(
        lambda x, _: "0" if abs(x) < 1e-9 else f"{x:+.2f}".replace(".", ",").replace("-", "−")))
    ax.set_title(titulo, loc="left", fontsize=8, color=TEXTO)
    for lado in ["top", "right"]:
        ax.spines[lado].set_visible(False)
    ax.spines["left"].set_color(SUAVE); ax.spines["bottom"].set_color(SUAVE)
    ax.tick_params(colors=SUAVE, labelcolor=TEXTO)


axB = fig.add_subplot(g_baixo[0])
axC = fig.add_subplot(g_baixo[1])
painel(axB, "d_AUC", "B  Mudança de AUC", (-0.3, 0.05), True, [-0.3, -0.2, -0.1, 0])
painel(axC, "d_sens", "C  Mudança de sensibilidade (limiar 0,5)", (-1.0, 0.2), False,
       [-1.0, -0.75, -0.5, -0.25, 0])
axB.set_xlabel("diferença em relação à máscara original (IC 95%)")
axC.set_xlabel("diferença em relação à máscara original (IC 95%)")
fig.legend(handles=[Line2D([], [], marker="o", color=BUSBRA, lw=1.2, label="BUS-BRA (validação cruzada)"),
                    Line2D([], [], marker="o", color=BREAST, lw=1.2, label="Breast-Lesions-USG (teste externo)")],
           frameon=False, fontsize=7, loc="lower center", bbox_to_anchor=(0.5, -0.04), ncol=2)
fig.savefig("resultados/graficos/fig9_mascara_3f.png", dpi=300, bbox_inches="tight", pad_inches=0.08)
print("\nfigura: resultados/graficos/fig9_mascara_3f.png")
