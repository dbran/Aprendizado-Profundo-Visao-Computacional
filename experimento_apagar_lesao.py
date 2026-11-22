"""Experimento "apagar a lesão" (shortcut learning) no modelo 3.a.

Pergunta: o modelo 3.a (CNN do zero, imagem inteira) usa a LESÃO para decidir
entre benigno e maligno, ou se apoia em outras partes da imagem (atalhos)?

Ideia (a mesma do Pfungst com o cavalo Clever Hans): tirar uma pista de cada vez
e ver se o modelo continua acertando. Cada imagem de teste é classificada em
4 versões:

  1. original      -> a imagem como no treino (referência)
  2. sem_lesao     -> a lesão é coberta com a cor média do fundo
  3. so_lesao      -> só a lesão fica; o resto da imagem vira preto
  4. controle      -> uma região do MESMO tamanho e formato da lesão, mas em
                      outro lugar, é coberta do mesmo jeito

Leitura:
  - se o 3.a continua acertando SEM a lesão  -> ele usa outra coisa (atalho);
  - se o 3.a perde muito SÓ com a lesão      -> dependia do que está fora dela;
  - o controle separa "faltou a lesão" de "apareceu uma mancha estranha":
    se cobrir outro lugar também derruba o desempenho, a queda do sem_lesao
    pode ser só efeito da mancha artificial.

Cada imagem é classificada pelo modelo do fold em que ela estava no TESTE
(o modelo nunca a viu no treino). Nenhum modelo é retreinado.

Uso: .conda/bin/python experimento_apagar_lesao.py
"""
import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
import pickle
import numpy as np
import pandas as pd
import tensorflow as tf
import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score

from bus_bra_funcoes import criar_modelo

os.makedirs("resultados/graficos", exist_ok=True)
MARGEM = 5   # pixels a mais em volta da lesão ao apagar (tira também a borda)

# ---------------- dados (os mesmos do treino do 3.a) ----------------
dados = pd.read_csv("resultados/dados.csv")
y = np.load("resultados/y.npy")
X = np.load("resultados/x_3a.npy", mmap_mode="r")   # (N, 256, 256, 1), valores 0 a 1
M = np.load("resultados/x_3b.npy", mmap_mode="r")   # (N, 256, 256), 1 = lesão
previsoes_salvas = pickle.load(open("resultados/3a_previsoes.pkl", "rb"))


# ---------------- funções que criam as versões da imagem ----------------
def dilatar(mascara, margem=MARGEM):
    """Aumenta a máscara alguns pixels para fora (como passar um pincel mais grosso)."""
    m = tf.convert_to_tensor(mascara[None, ..., None], tf.float32)
    m = tf.nn.max_pool2d(m, ksize=2 * margem + 1, strides=1, padding="SAME")
    return m.numpy()[0, ..., 0] > 0.5


def cobrir(img, regiao):
    """Pinta a região com a cor média do resto da imagem (o 'fundo')."""
    nova = img.copy()
    nova[regiao] = img[~regiao].mean()
    return nova


def regiao_controle(mascara):
    """Mesma forma e tamanho da lesão, deslocada para longe dela.
    Tenta deslocar metade da imagem na horizontal, depois na vertical,
    depois nas duas; fica com a opção que menos encosta na lesão."""
    opcoes = [np.roll(mascara, 128, axis=1),
              np.roll(mascara, 128, axis=0),
              np.roll(np.roll(mascara, 128, axis=0), 128, axis=1)]
    sobreposicao = [(o & mascara).sum() for o in opcoes]
    return opcoes[int(np.argmin(sobreposicao))]


def versoes(img, mascara):
    """Devolve as 4 versões de uma imagem (img: 256x256, mascara: 256x256)."""
    lesao = dilatar(mascara)
    controle = regiao_controle(lesao)
    return {
        "original":  img,
        "sem_lesao": cobrir(img, lesao),
        "so_lesao":  img * lesao,
        "controle":  cobrir(img, controle),
    }


# ---------------- métricas ----------------
def metricas(y_real, prob):
    y_prev = (prob >= 0.5).astype(int)
    vp = ((y_prev == 1) & (y_real == 1)).sum()
    vn = ((y_prev == 0) & (y_real == 0)).sum()
    return {
        "AUC": roc_auc_score(y_real, prob),
        "Acurácia": (y_prev == y_real).mean(),
        "Sensibilidade": vp / (y_real == 1).sum(),
        "Especificidade": vn / (y_real == 0).sum(),
    }


# ---------------- loop pelos 5 folds ----------------
NOMES = ["original", "sem_lesao", "so_lesao", "controle"]
linhas, probs_por_versao = [], {n: np.zeros(len(y)) for n in NOMES}

for fold in range(1, 6):
    idx = np.where(dados["kFold"].values == fold)[0]
    modelo = criar_modelo()
    modelo.load_weights(f"resultados/modelo_3a_fold{fold}.keras")

    # monta as 4 versões de todas as imagens de teste deste fold
    lotes = {n: [] for n in NOMES}
    for i in idx:
        for nome, v in versoes(X[i, ..., 0], M[i] > 0.5).items():
            lotes[nome].append(v)

    for nome in NOMES:
        entrada = np.stack(lotes[nome])[..., None].astype("float32")
        prob = modelo.predict(entrada, batch_size=32, verbose=0).ravel()
        probs_por_versao[nome][idx] = prob
        linhas.append({"fold": fold, "versao": nome, **metricas(y[idx], prob)})

    # conferência: a versão original tem que repetir as previsões salvas no treino
    _, prob_salva = previsoes_salvas[fold - 1]
    dif = np.abs(probs_por_versao["original"][idx] - np.ravel(prob_salva)).max()
    print(f"fold {fold}: {len(idx)} imagens | diferença máx. para as previsões salvas = {dif:.2e}")

# ---------------- tabela: média ± desvio padrão dos 5 folds ----------------
por_fold = pd.DataFrame(linhas)
por_fold.to_csv("resultados/experimento_apagar_lesao_por_fold.csv", index=False)

cols = ["AUC", "Acurácia", "Sensibilidade", "Especificidade"]
resumo = por_fold.groupby("versao")[cols].agg(["mean", "std"]).reindex(NOMES)
tabela = pd.DataFrame({c: [f"{m:.3f} ± {s:.3f}" for m, s in resumo[c].values] for c in cols},
                      index=NOMES)
# quantas decisões (benigno/maligno) mudaram em relação à imagem original
dec_orig = probs_por_versao["original"] >= 0.5
tabela["Decisões que mudaram"] = [f"{((probs_por_versao[n] >= 0.5) != dec_orig).mean():.1%}" for n in NOMES]
tabela.to_csv("resultados/experimento_apagar_lesao.csv")
np.savez("resultados/experimento_apagar_lesao_probs.npz", **probs_por_versao)   # P(maligno) por imagem e versão
print("\nModelo 3.a — média ± desvio padrão dos 5 folds (1.875 imagens)\n")
print(tabela.to_string())

# ---------------- figura 1: AUC por versão ----------------
rotulos = {"original": "Imagem original", "sem_lesao": "Sem a lesão",
           "so_lesao": "Só a lesão", "controle": "Controle\n(cobre outro lugar)"}
media, dp = resumo["AUC"]["mean"].values, resumo["AUC"]["std"].values

fig, ax = plt.subplots(figsize=(8, 4.5))
x = np.arange(len(NOMES))
cores = ["#5f6b7a", "#2a78d6", "#2a78d6", "#a3adb8"]
ax.bar(x, media, width=0.55, color=cores, yerr=dp, capsize=4,
       error_kw={"elinewidth": 1, "ecolor": "#333"})
ax.axhline(0.5, ls="--", lw=1, color="#888")
ax.text(len(NOMES) - 0.55, 0.51, "acaso (AUC 0,5)", ha="right", va="bottom", fontsize=9, color="#555")
for xi, m in zip(x, media):
    ax.text(xi, m + 0.06, f"{m:.2f}".replace(".", ","), ha="center", fontsize=11)
ax.set_xticks(x, [rotulos[n] for n in NOMES])
ax.set_ylim(0, 1.05)
ax.set_ylabel("AUC (média ± DP, 5 folds)")
ax.set_title("Modelo 3.a: o que acontece quando apagamos a lesão?", loc="left")
for lado in ["top", "right"]:
    ax.spines[lado].set_visible(False)
fig.tight_layout()
fig.savefig("resultados/graficos/apagar_lesao_auc_3a.png", dpi=150)

# ---------------- figura 2: exemplo das 4 versões ----------------
# o maligno do fold 1 em que o 3.a teve MAIS certeza na imagem original
malignos_f1 = np.where((dados["kFold"].values == 1) & (y == 1))[0]
i = int(malignos_f1[np.argmax(probs_por_versao["original"][malignos_f1])])
fig, ax = plt.subplots(1, 4, figsize=(13, 4))
for a, (nome, v) in zip(ax, versoes(X[i, ..., 0], M[i] > 0.5).items()):
    a.imshow(v, cmap="gray", vmin=0, vmax=1)
    a.set_title(f"{rotulos[nome].replace(chr(10), ' ')}\nP(maligno) = {probs_por_versao[nome][i]:.2f}", fontsize=10)
    a.axis("off")
fig.suptitle(f"As 4 versões de uma imagem ({dados.ID[i]}, maligna)", fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.92))
fig.savefig("resultados/graficos/apagar_lesao_exemplo.png", dpi=130)
print("\nfiguras salvas em resultados/graficos/apagar_lesao_auc_3a.png e apagar_lesao_exemplo.png")
