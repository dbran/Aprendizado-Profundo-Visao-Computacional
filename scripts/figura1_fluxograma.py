"""Figura 1 do artigo (Seção 2.5; CLAIM item 35): fluxograma dos dados.

Mostra, para cada banco, quantos casos entraram, quantos foram excluídos e por quê, como o BUS-BRA foi
dividido (5 folds oficiais por paciente, com o papel de cada fold em cada rodada) e como o teste externo
foi feito (os 5 modelos de fold, sem nenhum ajuste). Todas as contagens são calculadas aqui, a partir de
resultados/dados.csv e da planilha do Breast-Lesions-USG, e conferidas com assert.

Uso (na raiz do projeto): .conda/bin/python scripts/figura1_fluxograma.py
"""
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

TEXTO, SUAVE = "#1E1A1D", "#6B7A8F"
BUSBRA, BREAST = "#3b6ea8", "#d0702a"          # mesmas cores das Figuras 8 e 9
FUNDO_BB, FUNDO_BR, CINZA = "#EEF3F9", "#FBF1EA", "#F3F4F6"


def mil(n):
    return f"{n:,}".replace(",", ".")


def pct(a, b):
    return f"{100 * a / b:.1f}".replace(".", ",") + "%"


# ---------------- contagens ----------------
d = pd.read_csv("resultados/dados.csv")
n_img, n_pac, n_mal = len(d), d.Case.nunique(), int(d.target_malignant.sum())
assert (n_img, n_pac, n_mal) == (1875, 1064, 607)
assert (d.groupby("Case").kFold.nunique() > 1).sum() == 0          # nenhuma paciente em dois folds
folds = d.groupby("kFold").agg(img=("ID", "size"), pac=("Case", "nunique"), mal=("target_malignant", "sum"))

b = pd.read_excel("data/Breast-Lesion/BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx")
normais = int((b.BIRADS.astype(str).str.strip() == "1").sum())
bl = b[b.BIRADS.astype(str).str.strip() != "1"]
n_b, ben_b, mal_b = len(bl), int((bl.Classification == "benign").sum()), int((bl.Classification == "malignant").sum())
biop = int((bl.Verification == "confirmed by biopsy").sum())
acomp = int((bl.Verification == "confirmed by follow-up care").sum())
assert (len(b), normais, n_b, ben_b, mal_b, biop, acomp) == (256, 4, 252, 154, 98, 197, 55)

# ---------------- desenho ----------------
fig, ax = plt.subplots(figsize=(7.4, 4.8), dpi=300)
ax.set_xlim(0, 100)
ax.set_ylim(18, 100)
ax.axis("off")


def caixa(x, y, w, h, texto, borda, fundo, tam=7, peso="normal"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                                lw=0.9, edgecolor=borda, facecolor=fundo))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=tam, color=TEXTO,
            fontweight=peso, linespacing=1.35)


def seta(x0, y0, x1, y1, cor=SUAVE, estilo="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=estilo, mutation_scale=8,
                                 lw=0.9, color=cor, linestyle=ls, shrinkA=0, shrinkB=0))


# títulos das colunas
ax.text(27, 98, "Treino e validação cruzada", ha="center", fontsize=8.5, color=BUSBRA, fontweight="bold")
ax.text(79, 98, "Teste externo", ha="center", fontsize=8.5, color=BREAST, fontweight="bold")

# ---- coluna BUS-BRA ----
caixa(4, 81, 46, 14,
      f"BUS-BRA (Brasil)\n{mil(n_img)} imagens de {mil(n_pac)} pacientes\n"
      f"{mil(n_img - n_mal)} benignas · {n_mal} malignas ({pct(n_mal, n_img)})\ntodas confirmadas por biópsia",
      BUSBRA, FUNDO_BB)
ax.text(28.2, 78.4, "nenhuma exclusão", fontsize=6, color=SUAVE, ha="left", va="center", style="italic")
seta(27, 80.4, 27, 77.2)

caixa(4, 58, 46, 18.6, "", BUSBRA, FUNDO_BB)
ax.text(27, 74.2, "5 folds oficiais, separados por paciente", ha="center", fontsize=7, color=TEXTO)
ax.text(27, 71.6, "(as duas vistas de uma paciente ficam no mesmo fold)", ha="center",
        fontsize=5.8, color=SUAVE)
for k, (fold, r) in enumerate(folds.iterrows()):
    x = 5.2 + k * 9.0
    ax.add_patch(FancyBboxPatch((x, 59.2), 7.6, 10.2, boxstyle="round,pad=0.2,rounding_size=0.8",
                                lw=0.6, edgecolor=BUSBRA, facecolor="white"))
    ax.text(x + 3.8, 67.4, f"Fold {fold}", ha="center", fontsize=6.3, color=TEXTO, fontweight="bold")
    ax.text(x + 3.8, 63.6, f"{r.img} img.\n{r.pac} pac.\n{pct(r.mal, r.img)} mal.", ha="center", va="center",
            fontsize=5.4, color=TEXTO, linespacing=1.25)
seta(27, 57.4, 27, 53.2)

caixa(4, 39, 46, 13.4,
      "Em cada uma das 5 rodadas:\n"
      "1 fold = teste (o modelo nunca o viu)\n"
      "o fold seguinte = acompanhamento do treino\n"
      "os 3 restantes = treino (60% das imagens)",
      BUSBRA, FUNDO_BB)
seta(27, 38.4, 27, 34.2)

caixa(4, 20, 46, 13.4,
      f"Validação cruzada: cada uma das {mil(n_img)} imagens\n"
      "é prevista uma vez, pelo modelo da rodada\n"
      "em que estava no teste\n"
      "→ Tabela 3; Seções 3.1 a 3.6",
      BUSBRA, "white")

# ---- coluna Breast-Lesions-USG ----
caixa(58, 82, 40, 12,
      f"Breast-Lesions-USG (Polônia)\n{len(b)} imagens, uma por paciente",
      BREAST, FUNDO_BR)
seta(78, 81.4, 78, 77.2)
caixa(58, 64, 40, 12.6,
      f"{n_b} lesões incluídas\n{ben_b} benignas · {mal_b} malignas ({pct(mal_b, n_b)})\n"
      f"biópsia: {biop} · acompanhamento: {acomp}",
      BREAST, FUNDO_BR)
# exclusão, à direita do fluxo
ax.text(79.2, 79.2, f"excluídas: {normais} imagens normais (sem lesão)", fontsize=6, color=SUAVE,
        va="center", ha="left", style="italic")
seta(78, 63.4, 78, 34.2)
ax.text(79.2, 50, "nenhuma imagem\nusada no treino,\nno ajuste ou na\nescolha de modelos", fontsize=6,
        color=SUAVE, va="center", ha="left", style="italic", linespacing=1.2)

caixa(58, 20, 40, 13.4,
      "Teste externo: cada lesão recebe a média\n"
      "das probabilidades dos 5 modelos,\n"
      "sem nenhum ajuste ao novo banco\n"
      "→ Tabela 4; Seções 3.2 a 3.6",
      BREAST, "white")

# ---- os 5 modelos vão para o teste externo ----
caixa(57, 40.5, 19, 10.4, "5 modelos\n(um por rodada)", SUAVE, CINZA, tam=6.5)
seta(50.4, 45.7, 56.6, 45.7)
seta(66.5, 40.0, 70, 34.2)

fig.savefig("resultados/graficos/fig1_fluxograma.png", dpi=300, bbox_inches="tight", pad_inches=0.05)
print("figura: resultados/graficos/fig1_fluxograma.png")
print(folds.assign(pct_mal=(100 * folds.mal / folds.img).round(1)).to_string())
