"""Figura 7 do artigo (Seção 3.4, §4): desempenho do 3f por tipo histológico e por tamanho da lesão.

Substitui resultados/graficos/item6_desempenho_por_grupo.png (ponto decimal, 3g em laranja).

Como ler:
  - A: sensibilidade por tipo histológico maligno   B: especificidade por tipo benigno
  - C: sensibilidade por quartil de tamanho relativo D: especificidade por quartil
  - ponto = proporção; traço = IC 95% de Wilson (conta imagens, como no resto da 3.4);
  - azul = 3f (mesma cor da Figura 5); cinza = 3a, só como comparação;
  - abaixo de cada grupo, o n que entra na proporção (malignas em A e C, benignas em B e D);
    em C e D, também a % de malignas do quartil, porque tamanho e prevalência andam juntos.

Não roda modelo nenhum. Recalcula cada proporção a partir de resultados/item6_previsoes_por_imagem.csv
e confere com resultados/item6_desempenho_por_grupo.csv (assert).
Uso (na raiz do projeto): .conda/bin/python scripts/figura7_subgrupos.py
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

COR = {"3f": "#257de0", "3a": "#8a8a8a"}          # mesmas cores da Figura 5
TEXTO, SUAVE, GRADE = "#1E1A1D", "#6B7A8F", "#e6e6e6"


def wilson(k, n, z=1.96):
    p = k / n
    centro = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    margem = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return p, centro - margem, centro + margem


def pct(v, casas=1):
    return f"{100 * v:.{casas}f}".replace(".", ",") + "%"


d = pd.read_csv("resultados/item6_previsoes_por_imagem.csv")
ref = pd.read_csv("resultados/item6_desempenho_por_grupo.csv")

HIST_M = ["carcinoma ductal invasivo", "carcinoma lobular invasivo", "outros malignos"]
HIST_B = ["fibroadenoma", "cisto", "alterações fibrocísticas", "outros benignos"]
QUART = ["Q1 (menores)", "Q2", "Q3", "Q4 (maiores)"]
ROT = {"carcinoma ductal invasivo": "Ductal\ninvasivo", "carcinoma lobular invasivo": "Lobular\ninvasivo",
       "outros malignos": "Outros\nmalignos", "fibroadenoma": "Fibro-\nadenoma", "cisto": "Cisto",
       "alterações fibrocísticas": "Alterações\nfibrocísticas", "outros benignos": "Outros\nbenignos",
       "Q1 (menores)": "Q1\n(menores)", "Q2": "Q2", "Q3": "Q3", "Q4 (maiores)": "Q4\n(maiores)"}


def proporcoes(coluna, grupos, classe):
    """classe 1 -> sensibilidade (acertos entre malignas); 0 -> especificidade (entre benignas)."""
    linhas = []
    for g in grupos:
        sub = d[(d[coluna] == g) & (d.target_malignant == classe)]
        todos = d[d[coluna] == g]
        for m in ("3a", "3f"):
            k, n = int(sub[f"acerto_{m}"].sum()), len(sub)
            p, lo, hi = wilson(k, n)
            r = ref[(ref.grupo == g) & (ref.modelo == m)].iloc[0]
            esperado = r.sens if classe == 1 else r.espec
            assert abs(p - esperado) < 1e-9, (g, m, p, esperado)
            linhas.append(dict(grupo=g, modelo=m, p=p, lo=lo, hi=hi, n=n,
                               prev=todos.target_malignant.mean()))
    return pd.DataFrame(linhas)


paineis = [
    ("A  Sensibilidade por tipo histológico (malignas)", proporcoes("grupo_histologia", HIST_M, 1), False),
    ("B  Especificidade por tipo histológico (benignas)", proporcoes("grupo_histologia", HIST_B, 0), False),
    ("C  Sensibilidade por tamanho relativo da lesão", proporcoes("quartil_tamanho", QUART, 1), True),
    ("D  Especificidade por tamanho relativo da lesão", proporcoes("quartil_tamanho", QUART, 0), True),
]

plt.rcParams.update({"font.size": 7, "axes.edgecolor": SUAVE, "axes.labelcolor": TEXTO,
                     "xtick.color": TEXTO, "ytick.color": SUAVE, "font.family": "DejaVu Sans"})
fig, axes = plt.subplots(2, 2, figsize=(7.4, 5.6), dpi=300)

for ax, (titulo, t, quartil) in zip(axes.ravel(), paineis):
    grupos = list(dict.fromkeys(t.grupo))
    for i, g in enumerate(grupos):
        for m, dx in (("3a", -0.13), ("3f", 0.13)):
            r = t[(t.grupo == g) & (t.modelo == m)].iloc[0]
            ax.plot([i + dx, i + dx], [r.lo, r.hi], color=COR[m], lw=1.4, solid_capstyle="round", zorder=2)
            ax.plot(i + dx, r.p, "o", ms=5.5 if m == "3f" else 4.5, color=COR[m],
                    markeredgecolor="white", markeredgewidth=0.8, zorder=3)
            if m == "3f":
                ax.text(i + dx + 0.09, r.p, pct(r.p), fontsize=6, color=TEXTO, va="center", ha="left")
        r = t[t.grupo == g].iloc[0]
        rotulo = f"{ROT[g]}\nn = {r.n}"
        if quartil:
            rotulo += f"\n{pct(r.prev, 0)} malignas"
        ax.text(i, -0.07, rotulo, transform=ax.get_xaxis_transform(), ha="center", va="top",
                fontsize=5.8, color=TEXTO, linespacing=1.2)
    ax.set_xlim(-0.6, len(grupos) - 0.4)
    ax.set_ylim(0, 1.02)
    ax.set_xticks([])
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0], ["0%", "25%", "50%", "75%", "100%"], fontsize=6)
    ax.yaxis.grid(True, color=GRADE, lw=0.6)
    ax.set_axisbelow(True)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    ax.set_title(titulo, loc="left", fontsize=7.8, color=TEXTO, fontweight="bold", pad=6)

legenda = [Line2D([0], [0], marker="o", color=COR["3f"], lw=1.4, ms=5.5, markeredgecolor="white",
                  label="3f (ROI em 3 canais)"),
           Line2D([0], [0], marker="o", color=COR["3a"], lw=1.4, ms=4.5, markeredgecolor="white",
                  label="3a (imagem inteira), para comparação")]
fig.legend(handles=legenda, loc="upper center", ncol=2, frameon=False, fontsize=6.8,
           bbox_to_anchor=(0.5, 1.015))
fig.tight_layout(rect=(0, 0, 1, 0.97), h_pad=3.2, w_pad=1.5)
fig.savefig("resultados/graficos/fig7_subgrupos_3f.png", dpi=300, bbox_inches="tight", pad_inches=0.05)
print("figura: resultados/graficos/fig7_subgrupos_3f.png")
for titulo, t, _ in paineis:
    print("\n" + titulo)
    print(t.assign(p=t.p.round(3), lo=t.lo.round(3), hi=t.hi.round(3), prev=t.prev.round(3)).to_string(index=False))
