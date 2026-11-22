"""Experimento "forma ou textura?" no modelo 3.f (o melhor modelo).

No 3.a a pergunta foi "o modelo usa a lesão?" (experimento_apagar_lesao.py).
No 3.f essa pergunta não serve: ele recebe a imagem JÁ RECORTADA em volta da
lesão, em 3 canais:
    canal 0 = ROI em cinza (lesão + um pouco de tecido em volta)
    canal 1 = ROI × máscara (só o interior da lesão)
    canal 2 = máscara (só o formato da lesão, preto e branco)

Então a pergunta passa a ser: o 3.f usa O QUE ESTÁ DENTRO da lesão (textura,
ecos), o FORMATO dela, ou o TECIDO EM VOLTA?

Cada imagem de teste é classificada em 4 versões:
  1. original       -> como no treino (referência)
  2. sem_textura    -> o interior da lesão vira uma cor lisa (a média da própria
                       lesão); formato e tecido em volta ficam iguais
  3. sem_contexto   -> o tecido em volta da lesão vira preto; textura e
                       formato ficam iguais
  4. so_forma       -> silhueta: interior liso + fundo liso; só sobra o formato

Leitura:
  - sem_textura ≈ original  -> o 3.f decide pelo formato, não pela textura;
  - so_forma ≈ original     -> o formato sozinho basta;
  - sem_contexto cai muito  -> o tecido em volta pesa na decisão.
Formato e margem da lesão são critérios do próprio BI-RADS, então usar o
formato NÃO é um atalho: é um sinal clinicamente legítimo.

Cada imagem é classificada pelo modelo do fold em que ela estava no TESTE.
Nenhum modelo é retreinado.

Uso: .conda/bin/python experimento_3f_forma_textura.py
"""
import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
import pickle
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score

from bus_bra_funcoes import criar_modelo_multimodal_3canais

os.makedirs("resultados/graficos", exist_ok=True)

# ---------------- dados (os mesmos do treino do 3.f) ----------------
dados = pd.read_csv("resultados/dados.csv")
y = np.load("resultados/y.npy")
X = np.load("resultados/x_3f.npy", mmap_mode="r")   # (N, 224, 224, 3), valores 0 a 1
previsoes_salvas = pickle.load(open("resultados/3f_previsoes_10.pkl", "rb"))


# ---------------- funções que criam as versões da imagem ----------------
def versoes(img):
    """img: (224, 224, 3). Devolve as 4 versões, sempre com os 3 canais coerentes."""
    roi, mascara = img[..., 0], img[..., 2]
    dentro = mascara > 0.5
    cor_lesao = roi[dentro].mean()                       # brilho médio da lesão
    cor_fundo = roi[~dentro].mean() if (~dentro).any() else cor_lesao

    def montar(canal0):
        # canal 1 é sempre canal0 × máscara, como no treino; canal 2 não muda
        return np.stack([canal0, canal0 * mascara, mascara], axis=-1)

    sem_textura = roi.copy()
    sem_textura[dentro] = cor_lesao

    so_forma = np.where(dentro, cor_lesao, cor_fundo)

    return {
        "original":     img,
        "sem_textura":  montar(sem_textura),
        "sem_contexto": montar(roi * mascara),
        "so_forma":     montar(so_forma),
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
NOMES = ["original", "sem_textura", "sem_contexto", "so_forma"]
linhas, probs_por_versao = [], {n: np.zeros(len(y)) for n in NOMES}

for fold in range(1, 6):
    idx = np.where(dados["kFold"].values == fold)[0]
    # o .keras do 3.f tem camadas Lambda: recriamos a arquitetura e carregamos só os pesos
    modelo = criar_modelo_multimodal_3canais()
    modelo.load_weights(f"resultados/modelo_3f_fold{fold}.keras")

    lotes = {n: [] for n in NOMES}
    for i in idx:
        for nome, v in versoes(np.array(X[i])).items():
            lotes[nome].append(v)

    for nome in NOMES:
        entrada = np.stack(lotes[nome]).astype("float32")
        prob = modelo.predict(entrada, batch_size=32, verbose=0).ravel()
        probs_por_versao[nome][idx] = prob
        linhas.append({"fold": fold, "versao": nome, **metricas(y[idx], prob)})

    # conferência: a versão original tem que repetir as previsões salvas no treino
    _, prob_salva = previsoes_salvas[fold - 1]
    dif = np.abs(probs_por_versao["original"][idx] - np.ravel(prob_salva)).max()
    print(f"fold {fold}: {len(idx)} imagens | diferença máx. para as previsões salvas = {dif:.2e}")

# ---------------- tabela: média ± desvio padrão dos 5 folds ----------------
por_fold = pd.DataFrame(linhas)
por_fold.to_csv("resultados/experimento_3f_forma_textura_por_fold.csv", index=False)

cols = ["AUC", "Acurácia", "Sensibilidade", "Especificidade"]
resumo = por_fold.groupby("versao")[cols].agg(["mean", "std"]).reindex(NOMES)
tabela = pd.DataFrame({c: [f"{m:.3f} ± {s:.3f}" for m, s in resumo[c].values] for c in cols},
                      index=NOMES)
dec_orig = probs_por_versao["original"] >= 0.5
tabela["Decisões que mudaram"] = [f"{((probs_por_versao[n] >= 0.5) != dec_orig).mean():.1%}" for n in NOMES]
tabela.to_csv("resultados/experimento_3f_forma_textura.csv")
np.savez("resultados/experimento_3f_forma_textura_probs.npz", **probs_por_versao)   # P(maligno) por imagem e versão
print("\nModelo 3.f — média ± desvio padrão dos 5 folds (1.875 imagens)\n")
print(tabela.to_string())

# ---------------- figura 1: AUC por versão ----------------
rotulos = {"original": "Imagem original", "sem_textura": "Sem a textura\nda lesão",
           "sem_contexto": "Sem o tecido\nem volta", "so_forma": "Só o formato\n(silhueta)"}
media, dp = resumo["AUC"]["mean"].values, resumo["AUC"]["std"].values

fig, ax = plt.subplots(figsize=(8, 4.5))
x = np.arange(len(NOMES))
cores = ["#5f6b7a", "#2a78d6", "#2a78d6", "#2a78d6"]
ax.bar(x, media, width=0.55, color=cores, yerr=dp, capsize=4,
       error_kw={"elinewidth": 1, "ecolor": "#333"})
ax.axhline(0.5, ls="--", lw=1, color="#888")
ax.text(len(NOMES) - 0.55, 0.51, "acaso (AUC 0,5)", ha="right", va="bottom", fontsize=9, color="#555")
for xi, m in zip(x, media):
    ax.text(xi, m + 0.06, f"{m:.2f}".replace(".", ","), ha="center", fontsize=11)
ax.set_xticks(x, [rotulos[n] for n in NOMES])
ax.set_ylim(0, 1.05)
ax.set_ylabel("AUC (média ± DP, 5 folds)")
ax.set_title("Modelo 3.f: forma ou textura?", loc="left")
for lado in ["top", "right"]:
    ax.spines[lado].set_visible(False)
fig.tight_layout()
fig.savefig("resultados/graficos/forma_textura_auc_3f.png", dpi=150)

# ---------------- figura 2: exemplo das 4 versões (canal 0, o que a gente "vê") ----------------
malignos_f1 = np.where((dados["kFold"].values == 1) & (y == 1))[0]
i = int(malignos_f1[np.argmax(probs_por_versao["original"][malignos_f1])])
fig, ax = plt.subplots(1, 4, figsize=(13, 4))
for a, (nome, v) in zip(ax, versoes(np.array(X[i])).items()):
    a.imshow(v[..., 0], cmap="gray", vmin=0, vmax=1)
    a.set_title(f"{rotulos[nome].replace(chr(10), ' ')}\nP(maligno) = {probs_por_versao[nome][i]:.2f}", fontsize=10)
    a.axis("off")
fig.suptitle(f"As 4 versões de uma imagem ({dados.ID[i]}, maligna) — canal 0 da entrada do 3.f", fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.92))
fig.savefig("resultados/graficos/forma_textura_exemplo_3f.png", dpi=130)
print("\nfiguras salvas em resultados/graficos/forma_textura_auc_3f.png e forma_textura_exemplo_3f.png")
