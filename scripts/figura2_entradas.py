"""Figura 2 do artigo (Seção 2.6): o que cada modelo recebe como entrada.

Uma mesma lesão do BUS-BRA (a mesma da Figura 9A: a primeira maligna do fold 1, bus_0009-l, BI-RADS 4)
mostrada como cada modelo a recebe. Usa exatamente os arrays de entrada salvos no treino (nada é
recalculado): resultados/x_3a.npy, x_3b.npy, x_3f.npy e x_birads.npy. A entrada do 3e é gerada pela
mesma função do treino (gerar_roi = imagem × máscara).

Painéis:
  A  3a, 3c e 3d: imagem inteira, 256 × 256, 1 canal (3c e 3d replicam o canal em 3 dentro da rede)
  B  3b: só a máscara, 256 × 256
  C  3e: imagem × máscara, 256 × 256 (lesão visível, fundo preto)
  D–F  3f e 3g: recorte pelo retângulo da lesão, com contraste esticado (percentis 5 e 95),
       redimensionado com proporção e completado por repetição circular (por isso aparecem pedaços
       repetidos da lesão em cima e embaixo), 224 × 224, 3 canais: [recorte, recorte × máscara, máscara]
  e, para o 3g, o vetor one-hot do BI-RADS (4 categorias: 2, 3, 4, 5).

Uso (na raiz do projeto): .conda/bin/python scripts/figura2_entradas.py
"""
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, ".")                                  # bus_bra_funcoes.py está na raiz do projeto
from bus_bra_funcoes import gerar_roi                    # noqa: E402

TEXTO, SUAVE = "#1E1A1D", "#6B7A8F"
COR_3F = "#257de0"

d = pd.read_csv("resultados/dados.csv")
y = np.load("resultados/y.npy")
i = int(np.where((d.kFold.values == 1) & (y == 1))[0][0])
assert d.ID[i] == "bus_0009-l" and d.BIRADS[i] == 4

x3a = np.asarray(np.load("resultados/x_3a.npy", mmap_mode="r")[i])[..., 0]
x3b = np.asarray(np.load("resultados/x_3b.npy", mmap_mode="r")[i])
x3e = gerar_roi(x3a[None, ..., None], x3b[None, ..., None])[0, ..., 0]
x3f = np.asarray(np.load("resultados/x_3f.npy", mmap_mode="r")[i])
bir = np.load("resultados/x_birads.npy")[i]
assert list(bir) == [0, 0, 1, 0]                         # BI-RADS 4 -> terceira posição

paineis = [
    (x3a, "A  3a, 3c, 3d", "imagem inteira\n256 × 256"),
    (x3b, "B  3b", "só a máscara\n256 × 256"),
    (x3e, "C  3e", "imagem × máscara\n256 × 256"),
    (x3f[..., 0], "D  canal 1", "recorte da lesão"),
    (x3f[..., 1], "E  canal 2", "recorte × máscara"),
    (x3f[..., 2], "F  canal 3", "máscara do recorte"),
]

plt.rcParams.update({"font.size": 7, "font.family": "DejaVu Sans"})
fig, axes = plt.subplots(1, 6, figsize=(7.6, 2.25), dpi=300,
                         gridspec_kw={"wspace": 0.12})
for ax, (img, titulo, sub) in zip(axes, paineis):
    ax.imshow(img, cmap="gray", vmin=0, vmax=1, interpolation="lanczos")
    ax.set_xticks([]), ax.set_yticks([])
    for lado in ax.spines.values():
        lado.set_color("#C8CED6"), lado.set_linewidth(0.6)
    ax.set_title(titulo, loc="left", fontsize=7, color=TEXTO, fontweight="bold", pad=3)
    ax.text(0.5, -0.06, sub, transform=ax.transAxes, ha="center", va="top", fontsize=6.2,
            color=TEXTO, linespacing=1.2)

# chave sobre os três canais do 3f/3g
fig.canvas.draw()
b0, b2 = axes[3].get_position(), axes[5].get_position()
ytop = b0.y1 + 0.13
fig.add_artist(plt.Line2D([b0.x0, b2.x1], [ytop, ytop], transform=fig.transFigure, color=COR_3F, lw=1.1))
for xx in (b0.x0, b2.x1):
    fig.add_artist(plt.Line2D([xx, xx], [ytop, ytop - 0.03], transform=fig.transFigure, color=COR_3F, lw=1.1))
fig.text((b0.x0 + b2.x1) / 2, ytop + 0.02,
         "3f e 3g: uma única entrada de 224 × 224 com 3 canais", ha="center", va="bottom",
         fontsize=6.8, color=COR_3F, fontweight="bold")

# o BI-RADS do 3g, abaixo dos canais
fig.text((b0.x0 + b2.x1) / 2, b0.y0 - 0.17,
         "3g: + BI-RADS em one-hot (2, 3, 4, 5) = [0, 0, 1, 0]",
         ha="center", va="top", fontsize=6.4, color=COR_3F)

fig.savefig("resultados/graficos/fig2_entradas_modelos.png", dpi=300, bbox_inches="tight", pad_inches=0.05)
print("figura: resultados/graficos/fig2_entradas_modelos.png  | exemplo:", d.ID[i], "| BI-RADS", d.BIRADS[i],
      "|", d.Histology[i])
