"""Gráfico de dispersão do modelo 3.f: a probabilidade de maligno de cada imagem.

Cada ponto é uma imagem de teste (1.875 no total, somando os 5 folds).
  - eixo x: a classe verdadeira (benigna à esquerda, maligna à direita);
            os pontos são espalhados um pouco na horizontal ("jitter") só
            para não ficarem empilhados uns em cima dos outros
  - eixo y: P(maligno) que o 3.f deu para a imagem
  - linha tracejada em 0,5: o limiar de decisão (acima = "maligno")

Ponto do lado errado da linha = erro. É a matriz de confusão "aberta":
em vez de 4 números, vemos onde cada imagem caiu e se o modelo errou
por pouco (perto de 0,5) ou com convicção (perto de 0 ou de 1).

Não roda modelo nenhum: usa as previsões salvas no treino (3f_previsoes_10.pkl).
Uso (na raiz do projeto): .conda/bin/python scripts/figura_dispersao_3f.py
"""
import pickle
import numpy as np
import matplotlib.pyplot as plt

# cores do tema da apresentação
TEXTO, SUAVE = "#1E1A1D", "#6B7A8F"
ACERTO, ERRO = "#B8C0CC", "#B23A6B"

# ---------- previsões salvas: lista de 5 pares (y_real, prob), um por fold ----------
previsoes = pickle.load(open("resultados/3f_previsoes_10.pkl", "rb"))
y = np.concatenate([np.ravel(y_real) for y_real, _ in previsoes]).astype(int)
prob = np.concatenate([np.ravel(p) for _, p in previsoes])
acertou = (prob >= 0.5) == y

# ---------- posição x: 0 = benigna, 1 = maligna, com jitter ----------
rng = np.random.default_rng(20)
x = y + rng.uniform(-0.28, 0.28, size=len(y))

fig, ax = plt.subplots(figsize=(4.6, 3.9), dpi=300)
# primeiro os acertos (claros), depois os erros por cima (em destaque)
ax.scatter(x[acertou], prob[acertou], s=4, color=ACERTO, alpha=0.7, linewidths=0)
ax.scatter(x[~acertou], prob[~acertou], s=6, color=ERRO, alpha=0.9, linewidths=0)
ax.axhline(0.5, ls="--", lw=0.8, color=SUAVE)
ax.text(1.5, 0.515, "limiar 0,5", ha="right", va="bottom", fontsize=7, color=SUAVE)


# ---------- contagens em cada canto (os 4 números da matriz de confusão) ----------
def contar(classe, acima):
    return int(((y == classe) & ((prob >= 0.5) == acima)).sum())


def fmt(n):
    return f"{n:,}".replace(",", ".")


cantos = [  # (classe, acima do limiar?, y do texto, rótulo)
    (0, False, 0.20, "acertos"),
    (0, True,  0.80, "falsos positivos"),
    (1, True,  0.80, "acertos"),
    (1, False, 0.20, "falsos negativos"),
]
for classe, acima, ytxt, rotulo in cantos:
    n = contar(classe, acima)
    erro = (classe == 1) != acima
    ax.text(classe + 0.33, ytxt, f"{fmt(n)}\n{rotulo}", ha="left", va="center",
            fontsize=7.5, color=ERRO if erro else TEXTO,
            weight="bold" if erro else "normal")

n_b, n_m = (y == 0).sum(), (y == 1).sum()
ax.set_xticks([0, 1], [f"Benignas ({fmt(n_b)})", f"Malignas ({fmt(n_m)})"],
              fontsize=8, color=TEXTO)
ax.set_xlim(-0.4, 1.85)
ax.set_ylim(-0.03, 1.03)
ax.set_yticks([0, 0.5, 1.0], ["0", "0,5", "1,0"], fontsize=8, color=SUAVE)
ax.set_ylabel("P(maligno) dada pelo 3f", fontsize=8, color=SUAVE)
ax.tick_params(length=0)
for lado in ["top", "right"]:
    ax.spines[lado].set_visible(False)
ax.spines["left"].set_color("#C3CAD3")
ax.spines["bottom"].set_color("#C3CAD3")
ax.set_title("Cada ponto é uma imagem de teste (5 folds)", fontsize=8,
             color=SUAVE, loc="left", pad=6)

fig.tight_layout()
saida = "resultados/graficos/dispersao_probabilidades_3f.png"
fig.savefig(saida)
print("salvo:", saida)
