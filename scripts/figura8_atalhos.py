"""Figura 8 do artigo (Seção 3.5): o modelo acerta pelo motivo certo?

Junta, no mesmo estilo (ponto + IC 95%), as quatro pistas que antes eram figuras separadas:
  A  Pista 1 (Grad-CAM): quanto do "calor" cai dentro da lesão, contra o esperado ao acaso
     (a fração da área ocupada pela lesão). Fold 1 do BUS-BRA, 376 imagens de teste.
  B  Pista 2 (3a, apagar a lesão): AUC de cada versão, BUS-BRA e teste externo.
     O ponto-chave é comparar "sem lesão" com "controle" (apagar outro lugar do mesmo tamanho).
  C  Pista 3 (3f, forma ou textura): AUC de cada versão, BUS-BRA e teste externo.
  D  Aparelho: falso positivo nos benignos, Toshiba × GE, no 3a (original, esperado pela mistura de
     BI-RADS, sem a lesão) e no 3f.

Fontes (nada é retreinado):
  - Pista 1: saída de grad_cam.py (números copiados abaixo, rodado em 06/12/2026);
  - Pista 2: experimento_apagar_lesao_ic_pareado.csv (BUS-BRA, IC por paciente) e
             experimento_apagar_lesao_breast.csv (Breast);
  - Pista 3: experimento_3f_forma_textura_ic_paciente.csv (BUS-BRA, IC por paciente) e
             experimento_3f_forma_textura_ic.csv (Breast);
  - Aparelho: analise_toshiba.csv (IC de Wilson calculado aqui a partir das contagens).

Uso (na raiz do projeto): .conda/bin/python scripts/figura8_atalhos.py
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

TEXTO, SUAVE, GRADE = "#1E1A1D", "#6B7A8F", "#E3E7EC"
BUSBRA, BREAST = "#3b6ea8", "#d0702a"        # validados (validate_palette.js, modo claro)
TOSHIBA, GE = "#B23A6B", "#7d8a99"           # GE em cinza = referência; Toshiba em destaque


def wilson(k, n, z=1.96):
    p = k / n
    c = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    m = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return c - m, c + m


def virgula(ax, eixo="x", casas=2):
    fmt = plt.FuncFormatter(lambda v, _: f"{v:.{casas}f}".replace(".", ","))
    (ax.xaxis if eixo == "x" else ax.yaxis).set_major_formatter(fmt)


def limpar(ax):
    for lado in ["top", "right"]:
        ax.spines[lado].set_visible(False)
    ax.spines["left"].set_color(SUAVE)
    ax.spines["bottom"].set_color(SUAVE)
    ax.tick_params(colors=SUAVE, labelcolor=TEXTO)


# ---------------- Pista 1: Grad-CAM (saída de grad_cam.py) ----------------
GRADCAM = {  # modelo: (fração média do calor dentro da lesão, fração média da área ocupada pela lesão)
    "3a": (0.082, 0.082),   # 3.a: calor dentro da lesão = 8,2% | lesão ocupa 8,2% da imagem
    "3f": (0.682, 0.666),   # 3.f: calor dentro da lesão = 68,2% | lesão ocupa 66,6% da ROI
}

# ---------------- Pista 2 ----------------
p2_bb = pd.read_csv("resultados/experimento_apagar_lesao_ic_pareado.csv").set_index("comparacao")
p2_br = pd.read_csv("resultados/experimento_apagar_lesao_breast.csv", index_col=0)
p2_br[["lo", "hi"]] = p2_br["IC 95% (bootstrap)"].str.split(" a ", expand=True).astype(float)
VERS2 = [("original", "original"), ("controle", "controle\n(apaga outro lugar)"),
         ("sem_lesao", "sem a lesão"), ("so_lesao", "só a lesão")]

# ---------------- Pista 3 ----------------
# BUS-BRA: IC por paciente (scripts/ic_pista3_busbra.py); Breast: IC do experimento original
p3 = pd.concat([pd.read_csv("resultados/experimento_3f_forma_textura_ic_paciente.csv"),
                pd.read_csv("resultados/experimento_3f_forma_textura_ic.csv").query("banco.str.startswith('Breast')",
                                                                                     engine="python")])
VERS3 = [("original", "original"), ("sem_textura", "sem textura"),
         ("sem_contexto", "sem contexto"), ("so_forma", "só a forma")]

# ---------------- Aparelho ----------------
tosh = pd.read_csv("resultados/analise_toshiba.csv").set_index("aparelho")
n_ben = {"Toshiba": 71, "GE": 1183}
assert tosh.loc["Toshiba", "benignos"] == 71 and tosh.loc["GE", "benignos"] == 1183
COLS4 = [("FP_3a", "3a"), ("FP_3a_sem_lesao", "3a sem\na lesão"), ("FP_3f", "3f")]

# ================= figura =================
plt.rcParams.update({"font.size": 7.5})
fig, axes = plt.subplots(2, 2, figsize=(7.4, 5.6), dpi=300)
(axA, axB), (axC, axD) = axes

# ---- A: Grad-CAM ----
modelos = list(GRADCAM)
y = np.arange(len(modelos))[::-1]
for yi, m in zip(y, modelos):
    calor, area = GRADCAM[m]
    axA.plot([area, calor], [yi, yi], color=GRADE, lw=3, zorder=1, solid_capstyle="round")
    axA.scatter(area, yi, s=28, facecolor="white", edgecolor=SUAVE, lw=1, zorder=2)
    axA.scatter(calor, yi, s=34, color=BUSBRA, zorder=3)
    axA.text(calor, yi + 0.18, f"{100 * calor:.0f}%", ha="center", va="bottom", fontsize=7, color=TEXTO)
    axA.text(area, yi - 0.2, f"{100 * area:.0f}%", ha="center", va="top", fontsize=6.5, color=SUAVE)
axA.set_yticks(y, ["3a\n(imagem inteira)", "3f\n(recorte da lesão)"])
axA.set_xlim(0, 1)
axA.set_ylim(-0.7, len(modelos) - 0.3)
virgula(axA, "x", 1)
axA.set_xlabel("fração do mapa Grad-CAM dentro da lesão")
axA.legend(handles=[Line2D([], [], marker="o", ls="", color=BUSBRA, label="observado"),
                    Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=SUAVE,
                           color=SUAVE, label="esperado ao acaso (área da lesão)")],
           frameon=False, fontsize=6.5, loc="lower right")
axA.set_title("A  Pista 1 · para onde o modelo olha\nBUS-BRA, fold 1 (376 imagens de teste)",
              loc="left", fontsize=8, color=TEXTO)


def pontos_auc(ax, versoes, valores_bb, valores_br, titulo, xlim):
    y = np.arange(len(versoes))[::-1]
    for yi, (chave, _) in zip(y, versoes):
        for desloc, (auc, lo, hi), cor in [(0.13, valores_bb(chave), BUSBRA), (-0.13, valores_br(chave), BREAST)]:
            ax.plot([lo, hi], [yi + desloc] * 2, color=cor, lw=1.2)
            ax.scatter(auc, yi + desloc, s=22, color=cor, zorder=3)
    ax.set_yticks(y, [r for _, r in versoes])
    ax.axvline(0.5, ls=":", lw=0.7, color=SUAVE)
    ax.set_xlim(*xlim)
    virgula(ax, "x", 2)
    ax.set_xlabel("AUC (IC 95%)")
    ax.set_title(titulo, loc="left", fontsize=8, color=TEXTO)
    for yi in y[1:]:
        ax.axhline(yi + 0.5, color=GRADE, lw=0.5, zorder=0)


# ---- B: Pista 2 ----
pontos_auc(axB, VERS2,
           lambda k: tuple(p2_bb.loc[k, ["AUC_ou_diferenca", "ic_inf", "ic_sup"]]),
           lambda k: (p2_br.loc[k, "AUC (média dos 5)"], p2_br.loc[k, "lo"], p2_br.loc[k, "hi"]),
           "B  Pista 2 · apagar a lesão (3a)", (0.4, 1.0))
fig.legend(handles=[Line2D([], [], marker="o", color=BUSBRA, lw=1.2, label="BUS-BRA (validação cruzada)"),
                    Line2D([], [], marker="o", color=BREAST, lw=1.2, label="Breast-Lesions-USG (teste externo)")],
           frameon=False, fontsize=7, loc="center", bbox_to_anchor=(0.5, 0.49), ncol=2,
           title="Painéis B e C · linha pontilhada = AUC 0,5 (acaso)", title_fontsize=6.5)

# ---- C: Pista 3 ----
def p3_val(banco):
    def f(k):
        r = p3[(p3.versao == k) & p3.banco.str.startswith(banco)].iloc[0]
        return r.AUC, r.AUC_ic_inf, r.AUC_ic_sup
    return f


pontos_auc(axC, VERS3, p3_val("BUS-BRA"), p3_val("Breast"),
           "C  Pista 3 · forma ou textura (3f)", (0.4, 1.0))

# ---- D: aparelho ----
x = np.arange(len(COLS4))
for desloc, ap, cor, marc in [(-0.13, "GE", GE, "o"), (0.13, "Toshiba", TOSHIBA, "D")]:
    for xi, (col, _) in zip(x, COLS4):
        taxa = tosh.loc[ap, col]
        k = round(taxa * n_ben[ap])
        lo, hi = wilson(k, n_ben[ap])
        axD.plot([xi + desloc] * 2, [lo, hi], color=cor, lw=1.2)
        axD.scatter(xi + desloc, taxa, s=24, color=cor, marker=marc, zorder=3)
        lado = 1 if ap == "Toshiba" else -1
        axD.text(xi + desloc + 0.07 * lado, taxa, f"{100 * taxa:.0f}%", fontsize=6.5, color=TEXTO,
                 va="center", ha="left" if lado == 1 else "right")
esperado = tosh.loc["Toshiba", "FP_3a_esperado_mesmo_birads"]
axD.scatter(0.13, esperado, s=30, marker="_", color=TOSHIBA, lw=1.5, zorder=4)
axD.text(0.22, esperado, f"← esperado só pela mistura\n   de BI-RADS ({100 * esperado:.0f}%)",
         fontsize=6, color=SUAVE, va="center")
axD.set_xticks(x, [r for _, r in COLS4])
axD.set_xlim(-0.5, len(COLS4) - 0.5)
axD.set_ylim(0, 0.7)
axD.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{100 * v:.0f}%"))
axD.set_ylabel("falso positivo nos benignos (IC 95%)")
axD.legend(handles=[Line2D([], [], marker="o", color=GE, lw=1.2, label="GE (1.183 benignos)"),
                    Line2D([], [], marker="D", color=TOSHIBA, lw=1.2, label="Toshiba (71 benignos)")],
           frameon=False, fontsize=6.5, loc="upper left")
axD.set_title("D  Aparelho · Toshiba × GE (BUS-BRA)", loc="left", fontsize=8, color=TEXTO)

for ax in axes.ravel():
    limpar(ax)
fig.tight_layout(h_pad=5.0, w_pad=2.0)
fig.savefig("resultados/graficos/fig8_atalhos.png", dpi=300, bbox_inches="tight", pad_inches=0.08)
print("figura: resultados/graficos/fig8_atalhos.png")
