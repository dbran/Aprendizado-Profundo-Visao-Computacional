"""Figuras dos slides "Pista 2" (3.a, apagar a lesão) e "Pista 3" (3.f, forma ou
textura), nas cores da apresentação.

Não roda modelo nenhum: lê os resultados já salvos pelos experimentos
  - experimento_apagar_lesao.py      -> resultados/experimento_apagar_lesao_*
  - experimento_3f_forma_textura.py  -> resultados/experimento_3f_forma_textura_*
e só redesenha. As versões das imagens de exemplo seguem as MESMAS regras
desses dois scripts (copiadas abaixo de forma resumida).

Uso (na raiz do projeto): .conda/bin/python scripts/figuras_slides_atalhos.py
"""
import numpy as np
import pandas as pd
import tensorflow as tf
import matplotlib.pyplot as plt

# cores do tema da apresentação
TEXTO, SUAVE = "#1E1A1D", "#6B7A8F"
REFERENCIA, TESTE, CONTROLE = "#6B7A8F", "#B23A6B", "#C3CAD3"

dados = pd.read_csv("resultados/dados.csv")
y = np.load("resultados/y.npy")


# ---------- versões das imagens (mesmas regras dos scripts de experimento) ----------
def versoes_3a(img, mascara, margem=5):
    m = tf.nn.max_pool2d(tf.convert_to_tensor(mascara[None, ..., None], tf.float32),
                         ksize=2 * margem + 1, strides=1, padding="SAME").numpy()[0, ..., 0] > 0.5
    opcoes = [np.roll(m, 128, axis=1), np.roll(m, 128, axis=0),
              np.roll(np.roll(m, 128, axis=0), 128, axis=1)]
    ctrl = opcoes[int(np.argmin([(o & m).sum() for o in opcoes]))]
    def cobrir(regiao):
        nova = img.copy(); nova[regiao] = img[~regiao].mean(); return nova
    return {"original": img, "sem_lesao": cobrir(m), "so_lesao": img * m, "controle": cobrir(ctrl)}


def versoes_3f(img):
    roi, dentro = img[..., 0], img[..., 2] > 0.5
    cor_lesao, cor_fundo = roi[dentro].mean(), roi[~dentro].mean()
    sem_textura = roi.copy(); sem_textura[dentro] = cor_lesao
    return {"original": roi, "sem_textura": sem_textura,
            "sem_contexto": roi * dentro, "so_forma": np.where(dentro, cor_lesao, cor_fundo)}


# ---------- figura: 4 miniaturas em cima, barras de AUC embaixo ----------
def figura(nomes, rotulos, cores, imagens, probs_exemplo, por_fold, saida, id_img):
    resumo = por_fold.groupby("versao")["AUC"].agg(["mean", "std"]).reindex(nomes)
    fig = plt.figure(figsize=(4.6, 3.9), dpi=300)
    gs = fig.add_gridspec(2, 4, height_ratios=[0.78, 1.2], hspace=0.2, wspace=0.08,
                          left=0.10, right=0.99, top=0.93, bottom=0.10)
    for k, nome in enumerate(nomes):
        a = fig.add_subplot(gs[0, k])
        a.imshow(imagens[nome], cmap="gray", vmin=0, vmax=1)
        p = f"{probs_exemplo[nome]:.2f}".replace(".", ",")
        a.set_title(f"P = {p}", fontsize=7.5, color=TEXTO, pad=2)
        a.set_xticks([]); a.set_yticks([])
        for lado in a.spines.values():
            lado.set_color(cores[k]); lado.set_linewidth(1.5)
    fig.text(0.10, 0.975, f"Exemplo: {id_img} (maligna) · P = chance de maligno", fontsize=8, color=SUAVE, va="top")

    ax = fig.add_subplot(gs[1, :])
    x = np.arange(len(nomes))
    ax.bar(x, resumo["mean"], width=0.6, color=cores, yerr=resumo["std"], capsize=3,
           error_kw={"elinewidth": 0.8, "ecolor": TEXTO})
    ax.axhline(0.5, ls="--", lw=0.8, color=SUAVE)
    ax.set_xlim(-0.5, len(nomes) - 0.05)
    ax.text(len(nomes) - 0.07, 0.52, "acaso", ha="right", va="bottom", fontsize=8, color=SUAVE)
    for xi, m in zip(x, resumo["mean"]):
        ax.text(xi, m + 0.07, f"{m:.2f}".replace(".", ","), ha="center", fontsize=10, color=TEXTO, weight="bold")
    ax.set_xticks(x, rotulos, fontsize=8, color=TEXTO)
    ax.set_ylim(0, 1.12)
    ax.set_yticks([0, 0.5, 1.0], ["0", "0,5", "1,0"], fontsize=8, color=SUAVE)
    ax.set_ylabel("AUC (5 folds)", fontsize=8, color=SUAVE)
    ax.tick_params(length=0)
    for lado in ["top", "right", "left"]:
        ax.spines[lado].set_visible(False)
    ax.spines["bottom"].set_color(CONTROLE)
    fig.savefig(saida)
    plt.close(fig)
    print("salvo:", saida)


def exemplo(probs):
    """O maligno do fold 1 em que o modelo teve mais certeza na imagem original."""
    malignos_f1 = np.where((dados["kFold"].values == 1) & (y == 1))[0]
    return int(malignos_f1[np.argmax(probs["original"][malignos_f1])])


# Pista 2: modelo 3.a
probs = np.load("resultados/experimento_apagar_lesao_probs.npz")
i = exemplo(probs)
X = np.load("resultados/x_3a.npy", mmap_mode="r"); M = np.load("resultados/x_3b.npy", mmap_mode="r")
nomes = ["original", "sem_lesao", "controle", "so_lesao"]
figura(nomes, ["Original", "Sem a lesão", "Cobre outro\nlugar", "Só a lesão"],
       [REFERENCIA, TESTE, CONTROLE, TESTE], versoes_3a(np.array(X[i, ..., 0]), np.array(M[i]) > 0.5),
       {n: probs[n][i] for n in nomes}, pd.read_csv("resultados/experimento_apagar_lesao_por_fold.csv"),
       "resultados/graficos/slide_pista2_3a.png", dados.ID[i])

# Pista 3: modelo 3.f
probs = np.load("resultados/experimento_3f_forma_textura_probs.npz")
i = exemplo(probs)
X = np.load("resultados/x_3f.npy", mmap_mode="r")
nomes = ["original", "sem_textura", "sem_contexto", "so_forma"]
figura(nomes, ["Original", "Sem textura", "Sem tecido\nem volta", "Só o formato"],
       [REFERENCIA, TESTE, TESTE, TESTE], versoes_3f(np.array(X[i])),
       {n: probs[n][i] for n in nomes}, pd.read_csv("resultados/experimento_3f_forma_textura_por_fold.csv"),
       "resultados/graficos/slide_pista3_3f.png", dados.ID[i])
