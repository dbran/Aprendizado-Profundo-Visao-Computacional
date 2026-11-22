"""Pista 2 no TESTE EXTERNO: apagar a lesão no modelo 3.a, agora no Breast-Lesions-USG.

Pergunta da professora: o resultado da Pista 2 (o 3.a quase não usa a lesão)
se repete em imagens que o modelo NUNCA viu, de outro país e de outros aparelhos?

O que muda em relação a experimento_apagar_lesao.py (que rodou no BUS-BRA):
  - as imagens agora são as 252 lesões do Breast (os 4 casos normais saem,
    como em treino_Breast_7.py);
  - não existe "fold de teste": TODAS as 252 imagens são teste para os 5 modelos.
    Então cada imagem passa pelos 5 modelos do 3.a e guardamos:
      a) o resultado de cada modelo separado  -> mostra a variância entre folds;
      b) a média das 5 probabilidades          -> previsão final (como no item 7).
  - como é um único conjunto de teste, a incerteza vem do bootstrap
    (sorteia as 252 lesões com reposição 2.000 vezes e recalcula a AUC).

As 4 versões de cada imagem são as mesmas da Pista 2:
  original | sem_lesao | so_lesao | controle (cobre outro lugar, mesmo formato)

O pré-processamento é IGUAL ao do treino do 3.a (trabalho_parte_3.ipynb):
  imagem em cinza -> resize direto para 256x256 -> divide por 255.

Nenhum modelo é retreinado.

Uso: .conda/bin/python experimento_apagar_lesao_breast.py
"""
import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
import numpy as np
import pandas as pd
import tensorflow as tf
import matplotlib.pyplot as plt
from PIL import Image
from sklearn.metrics import roc_auc_score

from bus_bra_funcoes import criar_modelo

os.makedirs("resultados/graficos", exist_ok=True)
PASTA = "data/Breast-Lesion/Images"
MARGEM = 5          # igual ao experimento no BUS-BRA
N_BOOT = 2000
rng = np.random.default_rng(42)

# ---------------- dados do Breast (mesmo filtro do treino_Breast_7.py) ----------------
breast = pd.read_excel("data/Breast-Lesion/BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx")
breast = breast[breast["BIRADS"].astype(str).str.strip() != "1"].reset_index(drop=True)
y = (breast["Classification"].str.lower() == "malignant").astype(int).values
print(f"Breast: {len(y)} lesões, {y.sum()} malignas")


def carregar(nome, mascara=False):
    """Mesmo pré-processamento do 3.a: cinza, 256x256, valores de 0 a 1."""
    img = Image.open(os.path.join(PASTA, nome)).convert("L").resize((256, 256))
    arr = np.asarray(img, dtype="float32") / 255.0
    return arr > 0.5 if mascara else arr


X = np.stack([carregar(f) for f in breast["Image_filename"]])
M = np.stack([carregar(f, mascara=True) for f in breast["Mask_tumor_filename"]])
print(f"imagens {X.shape} | lesão ocupa em média {M.mean():.1%} da imagem")


# ---------------- as 4 versões (mesmas funções da Pista 2 no BUS-BRA) ----------------
def dilatar(mascara, margem=MARGEM):
    m = tf.convert_to_tensor(mascara[None, ..., None], tf.float32)
    m = tf.nn.max_pool2d(m, ksize=2 * margem + 1, strides=1, padding="SAME")
    return m.numpy()[0, ..., 0] > 0.5


def cobrir(img, regiao):
    nova = img.copy()
    nova[regiao] = img[~regiao].mean()
    return nova


def regiao_controle(mascara):
    opcoes = [np.roll(mascara, 128, axis=1),
              np.roll(mascara, 128, axis=0),
              np.roll(np.roll(mascara, 128, axis=0), 128, axis=1)]
    sobreposicao = [(o & mascara).sum() for o in opcoes]
    return opcoes[int(np.argmin(sobreposicao))]


def versoes(img, mascara):
    lesao = dilatar(mascara)
    controle = regiao_controle(lesao)
    return {
        "original":  img,
        "sem_lesao": cobrir(img, lesao),
        "so_lesao":  img * lesao,
        "controle":  cobrir(img, controle),
    }


def metricas(y_real, prob):
    y_prev = (prob >= 0.5).astype(int)
    return {
        "AUC": roc_auc_score(y_real, prob),
        "Acurácia": (y_prev == y_real).mean(),
        "Sensibilidade": ((y_prev == 1) & (y_real == 1)).sum() / (y_real == 1).sum(),
        "Especificidade": ((y_prev == 0) & (y_real == 0)).sum() / (y_real == 0).sum(),
    }


NOMES = ["original", "sem_lesao", "so_lesao", "controle"]

# monta as 4 versões de cada imagem uma vez só (servem para os 5 modelos)
entradas = {n: [] for n in NOMES}
for i in range(len(y)):
    for nome, v in versoes(X[i], M[i]).items():
        entradas[nome].append(v)
entradas = {n: np.stack(v)[..., None].astype("float32") for n, v in entradas.items()}

# ---------------- cada imagem passa pelos 5 modelos do 3.a ----------------
# probs[nome] tem formato (5, 252): 5 modelos (folds) x 252 lesões
probs = {n: np.zeros((5, len(y))) for n in NOMES}
linhas = []
for fold in range(1, 6):
    modelo = criar_modelo()
    modelo.load_weights(f"resultados/modelo_3a_fold{fold}.keras")
    for nome in NOMES:
        p = modelo.predict(entradas[nome], batch_size=32, verbose=0).ravel()
        probs[nome][fold - 1] = p
        linhas.append({"modelo": f"fold {fold}", "versao": nome, **metricas(y, p)})
    print(f"modelo do fold {fold}: AUC original = {linhas[-4]['AUC']:.3f}")

# previsão final = média dos 5 modelos (o mesmo que foi feito com o 3f/3g no item 7)
prob_media = {n: probs[n].mean(axis=0) for n in NOMES}
for nome in NOMES:
    linhas.append({"modelo": "média dos 5", "versao": nome, **metricas(y, prob_media[nome])})

por_modelo = pd.DataFrame(linhas)
por_modelo.to_csv("resultados/experimento_apagar_lesao_breast_por_fold.csv", index=False)

# ---------------- bootstrap: intervalo de 95% da AUC (previsão média) ----------------
# sorteia as 252 lesões com reposição; a MESMA amostra serve para as 4 versões,
# o que permite comparar as versões entre si (diferenças pareadas)
auc_boot = {n: [] for n in NOMES}
for _ in range(N_BOOT):
    idx = rng.integers(0, len(y), len(y))
    if y[idx].min() == y[idx].max():      # amostra sem uma das classes: descarta
        continue
    for n in NOMES:
        auc_boot[n].append(roc_auc_score(y[idx], prob_media[n][idx]))
auc_boot = {n: np.array(v) for n, v in auc_boot.items()}


def ic(v):
    return np.percentile(v, [2.5, 97.5])


# ---------------- tabela principal ----------------
dec_orig = prob_media["original"] >= 0.5
fold_auc = por_modelo[por_modelo.modelo != "média dos 5"].groupby("versao")["AUC"].agg(["mean", "std"])
tabela = pd.DataFrame({
    "AUC (média dos 5)": [f"{metricas(y, prob_media[n])['AUC']:.3f}" for n in NOMES],
    "IC 95% (bootstrap)": [f"{ic(auc_boot[n])[0]:.3f} a {ic(auc_boot[n])[1]:.3f}" for n in NOMES],
    "AUC por fold (média ± DP)": [f"{fold_auc.loc[n, 'mean']:.3f} ± {fold_auc.loc[n, 'std']:.3f}" for n in NOMES],
    "Sensibilidade": [f"{metricas(y, prob_media[n])['Sensibilidade']:.3f}" for n in NOMES],
    "Especificidade": [f"{metricas(y, prob_media[n])['Especificidade']:.3f}" for n in NOMES],
    "Decisões que mudaram": [f"{((prob_media[n] >= 0.5) != dec_orig).mean():.1%}" for n in NOMES],
}, index=NOMES)
tabela.to_csv("resultados/experimento_apagar_lesao_breast.csv")
np.savez("resultados/experimento_apagar_lesao_breast_probs.npz",
         y=y, **{f"{n}_por_fold": probs[n] for n in NOMES})
print("\nModelo 3.a no Breast-Lesions-USG (252 lesões, teste externo)\n")
print(tabela.to_string())

# ---------------- comparações pareadas (a pergunta da Pista 2) ----------------
print("\nDiferenças de AUC (bootstrap pareado, IC 95%):")
comparacoes = [("original", "sem_lesao", "quanto se perde ao apagar a lesão"),
               ("original", "controle", "quanto se perde ao apagar outro lugar"),
               ("controle", "sem_lesao", "apagar a lesão pesa mais que apagar outro lugar?")]
linhas_dif = []
for a, b, texto in comparacoes:
    d = auc_boot[a] - auc_boot[b]
    lo, hi = ic(d)
    print(f"  {a:9s} - {b:9s} = {d.mean():+.3f}  [{lo:+.3f}, {hi:+.3f}]  ({texto})")
    linhas_dif.append({"comparacao": f"{a} - {b}", "diferenca_AUC": d.mean(),
                       "ic_inf": lo, "ic_sup": hi, "leitura": texto})
pd.DataFrame(linhas_dif).to_csv("resultados/experimento_apagar_lesao_breast_diferencas.csv", index=False)

# ---------------- figura: BUS-BRA (validação cruzada) x Breast (teste externo) ----------------
busbra = pd.read_csv("resultados/experimento_apagar_lesao_por_fold.csv")
rotulos = {"original": "Imagem\noriginal", "sem_lesao": "Sem a\nlesão",
           "so_lesao": "Só a\nlesão", "controle": "Controle\n(outro lugar)"}

fig, ax = plt.subplots(figsize=(9, 4.8))
x = np.arange(len(NOMES))
larg = 0.36
for desloc, nome_banco, cor, dados_auc in [
    (-larg / 2, "BUS-BRA (5 folds de teste)", "#a3adb8",
     [busbra[busbra.versao == n].AUC.values for n in NOMES]),
    (+larg / 2, "Breast-Lesions-USG (teste externo, 5 modelos)", "#2a78d6",
     [probs_auc for probs_auc in [[roc_auc_score(y, probs[n][f]) for f in range(5)] for n in NOMES]]),
]:
    medias = [np.mean(v) for v in dados_auc]
    ax.bar(x + desloc, medias, width=larg, color=cor, label=nome_banco)
    # cada ponto é um fold: mostra a variância entre os folds (anotação 1 da professora)
    for xi, v in zip(x + desloc, dados_auc):
        ax.scatter(np.full(len(v), xi), v, s=14, color="#222", zorder=3)
    for xi, m, v in zip(x + desloc, medias, dados_auc):
        ax.text(xi, max(v) + 0.025, f"{m:.2f}".replace(".", ","), ha="center", fontsize=9)
ax.axhline(0.5, ls="--", lw=1, color="#888")
ax.text(len(NOMES) - 0.5, 0.51, "acaso", ha="right", va="bottom", fontsize=9, color="#555")
ax.set_xticks(x, [rotulos[n] for n in NOMES])
ax.set_ylim(0, 1.05)
ax.set_ylabel("AUC (barra = média; pontos = cada fold)")
ax.set_title("Modelo 3.a: apagar a lesão no BUS-BRA e no teste externo", loc="left")
ax.legend(frameon=False, fontsize=9, loc="upper right")
for lado in ["top", "right"]:
    ax.spines[lado].set_visible(False)
fig.tight_layout()
fig.savefig("resultados/graficos/apagar_lesao_breast_vs_busbra.png", dpi=150)

# ---------------- figura: exemplo das 4 versões em um maligno do Breast ----------------
malignos = np.where(y == 1)[0]
i = int(malignos[np.argmax(prob_media["original"][malignos])])
fig, ax = plt.subplots(1, 4, figsize=(13, 4))
for a, (nome, v) in zip(ax, versoes(X[i], M[i]).items()):
    a.imshow(v, cmap="gray", vmin=0, vmax=1)
    a.set_title(f"{rotulos[nome].replace(chr(10), ' ')}\nP(maligno) = {prob_media[nome][i]:.2f}", fontsize=10)
    a.axis("off")
fig.suptitle(f"As 4 versões de uma imagem do Breast ({breast.Image_filename[i]}, maligna)", fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.92))
fig.savefig("resultados/graficos/apagar_lesao_breast_exemplo.png", dpi=130)
print("\nfiguras: resultados/graficos/apagar_lesao_breast_vs_busbra.png e apagar_lesao_breast_exemplo.png")
