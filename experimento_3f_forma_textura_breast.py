"""Experimento "forma ou textura?" do 3.f no TESTE EXTERNO (Breast-Lesions-USG),
com intervalos de confiança pareados nos dois bancos.

Contexto: experimento_3f_forma_textura.py fez este teste só no BUS-BRA e mostrou
média ± DP dos folds. Aqui:
  1) repetimos no Breast (252 lesões), com as mesmas 4 versões:
       original | sem_textura (interior liso) | sem_contexto (tecido em volta preto)
       | so_forma (silhueta: só sobra o formato)
     Cada versão passa pelos 5 modelos de fold e a probabilidade é a MÉDIA dos 5,
     como no teste externo do item 7;
  2) calculamos, nos dois bancos, a diferença de AUC de cada versão para a original,
     com bootstrap PAREADO (as mesmas imagens sorteadas para as duas versões).

Por que isso importa: no 3.a a pergunta era "usa a lesão ou um atalho?". No 3.f
a pergunta é "QUAL parte da lesão ele usa?". Se a silhueta sozinha bastar, o 3.f
decide pelo formato, que é critério do BI-RADS (legítimo), mas que no nosso
pipeline vem da MÁSCARA desenhada por um especialista. Isso vira uma limitação
de uso clínico: sem uma boa segmentação, o modelo perde a principal pista.

Nenhum modelo é retreinado.
Uso: .conda/bin/python experimento_3f_forma_textura_breast.py
"""
import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score

from bus_bra_funcoes import criar_modelo_multimodal_3canais

NOMES = ["original", "sem_textura", "sem_contexto", "so_forma"]
N_BOOT = 2000
rng = np.random.default_rng(42)


def versoes(img):
    """Igual a experimento_3f_forma_textura.py (mesmas 4 versões, 3 canais coerentes)."""
    roi, mascara = img[..., 0], img[..., 2]
    dentro = mascara > 0.5
    cor_lesao = roi[dentro].mean()
    cor_fundo = roi[~dentro].mean() if (~dentro).any() else cor_lesao

    def montar(canal0):
        return np.stack([canal0, canal0 * mascara, mascara], axis=-1)

    sem_textura = roi.copy()
    sem_textura[dentro] = cor_lesao
    return {
        "original": img,
        "sem_textura": montar(sem_textura),
        "sem_contexto": montar(roi * mascara),
        "so_forma": montar(np.where(dentro, cor_lesao, cor_fundo)),
    }


def bootstrap_pareado(y, probs):
    """AUC de cada versão e diferença (versão - original), com IC 95% por percentil."""
    n = len(y)
    aucs = {v: [] for v in NOMES}
    for _ in range(N_BOOT):
        i = rng.integers(0, n, n)
        if y[i].min() == y[i].max():      # amostra sem uma das classes: descarta
            continue
        for v in NOMES:
            aucs[v].append(roc_auc_score(y[i], probs[v][i]))
    aucs = {v: np.array(a) for v, a in aucs.items()}
    linhas = []
    for v in NOMES:
        dif = aucs[v] - aucs["original"]
        linhas.append({
            "versao": v,
            "AUC": roc_auc_score(y, probs[v]),
            "AUC_ic_inf": np.percentile(aucs[v], 2.5), "AUC_ic_sup": np.percentile(aucs[v], 97.5),
            "dif_vs_original": roc_auc_score(y, probs[v]) - roc_auc_score(y, probs["original"]),
            "dif_ic_inf": np.percentile(dif, 2.5), "dif_ic_sup": np.percentile(dif, 97.5),
            "decisoes_que_mudaram": ((probs[v] >= 0.5) != (probs["original"] >= 0.5)).mean(),
        })
    return pd.DataFrame(linhas)


# ---------------- 1) Breast: rodar as 4 versões nos 5 modelos ----------------
breast = pd.read_excel("data/Breast-Lesion/BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx")
breast = breast[breast["BIRADS"].astype(str).str.strip() != "1"].reset_index(drop=True)
y_breast = (breast["Classification"].str.lower() == "malignant").astype(int).values
X = np.load("resultados/x_breast_roi.npy")               # (252, 224, 224, 3)
assert len(X) == len(y_breast)

entradas = {v: [] for v in NOMES}
for img in X:
    for v, arr in versoes(img).items():
        entradas[v].append(arr)
entradas = {v: np.stack(a).astype("float32") for v, a in entradas.items()}

por_fold = {v: np.zeros((5, len(X))) for v in NOMES}
for fold in range(1, 6):
    modelo = criar_modelo_multimodal_3canais()
    modelo.load_weights(f"resultados/modelo_3f_fold{fold}.keras")
    for v in NOMES:
        por_fold[v][fold - 1] = modelo.predict(entradas[v], batch_size=32, verbose=0).ravel()
    print(f"fold {fold}: " + " | ".join(
        f"{v} {roc_auc_score(y_breast, por_fold[v][fold - 1]):.3f}" for v in NOMES))

# conferência: a versão original tem que repetir as previsões salvas do item 7
salvas = np.load("resultados/probs_breast_3f.npy")[..., 0]
print(f"diferença máx. para probs_breast_3f.npy = {np.abs(salvas - por_fold['original']).max():.2e}")

probs_breast = {v: por_fold[v].mean(axis=0) for v in NOMES}
np.savez("resultados/experimento_3f_forma_textura_breast_probs.npz", y=y_breast,
         **{f"{v}_por_fold": por_fold[v] for v in NOMES})

# ---------------- 2) BUS-BRA: reaproveita as probabilidades já salvas ----------------
y_busbra = np.load("resultados/y.npy")
salvas_busbra = np.load("resultados/experimento_3f_forma_textura_probs.npz")
probs_busbra = {v: salvas_busbra[v] for v in NOMES}

# ---------------- 3) tabela com IC pareado nos dois bancos ----------------
tab = pd.concat([
    bootstrap_pareado(y_busbra, probs_busbra).assign(banco="BUS-BRA (validação cruzada)"),
    bootstrap_pareado(y_breast, probs_breast).assign(banco="Breast (teste externo)"),
], ignore_index=True)
tab.to_csv("resultados/experimento_3f_forma_textura_ic.csv", index=False)
for banco, t in tab.groupby("banco", sort=False):
    print(f"\n=== {banco} ===")
    for _, r in t.iterrows():
        print(f"{r.versao:13s} AUC {r.AUC:.3f} [{r.AUC_ic_inf:.3f}–{r.AUC_ic_sup:.3f}]  "
              f"dif {r.dif_vs_original:+.3f} [{r.dif_ic_inf:+.3f}, {r.dif_ic_sup:+.3f}]  "
              f"decisões mudadas {r.decisoes_que_mudaram:.1%}")

# ---------------- 4) figura: os dois bancos lado a lado ----------------
rotulos = {"original": "Original", "sem_textura": "Sem textura",
           "sem_contexto": "Sem tecido\nem volta", "so_forma": "Só formato\n(silhueta)"}
fig, ax = plt.subplots(figsize=(9, 4.5))
x = np.arange(len(NOMES))
for desloc, (banco, t), cor in zip([-0.2, 0.2], tab.groupby("banco", sort=False), ["#2a78d6", "#d6542a"]):
    t = t.set_index("versao").loc[NOMES]
    err = np.vstack([t.AUC - t.AUC_ic_inf, t.AUC_ic_sup - t.AUC])
    ax.bar(x + desloc, t.AUC, width=0.38, color=cor, label=banco, yerr=err, capsize=3,
           error_kw={"elinewidth": 0.8, "ecolor": "#333"})
    for xi, a in zip(x + desloc, t.AUC):
        ax.text(xi, 0.52, f"{a:.2f}".replace(".", ","), ha="center", fontsize=9, color="white")
ax.axhline(0.5, ls="--", lw=1, color="#888")
ax.set_xticks(x, [rotulos[v] for v in NOMES])
ax.set_ylim(0.5, 1.05)
ax.set_ylabel("AUC (barra = IC 95% bootstrap)")
ax.set_title("Modelo 3.f: o que sobra quando tiramos cada parte da lesão", loc="left")
ax.legend(frameon=False, fontsize=9, loc="upper right", ncol=2, bbox_to_anchor=(1, 1.02))
for lado in ["top", "right"]:
    ax.spines[lado].set_visible(False)
fig.tight_layout()
fig.savefig("resultados/graficos/forma_textura_3f_busbra_vs_breast.png", dpi=150)
print("\nfigura: resultados/graficos/forma_textura_3f_busbra_vs_breast.png")
