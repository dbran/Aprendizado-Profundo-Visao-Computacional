"""Experimento "e se a máscara fosse outra?" no modelo 3.f.

O 3.f depende da máscara desenhada à mão pelo especialista: ela define o recorte
(bounding box) e entra como canal. Na clínica, uma máscara viria de outra pessoa
ou de um modelo de segmentação, com contorno diferente. Este experimento mede
quanto o desempenho depende da máscara EXATA.

Cada imagem é reclassificada com a máscara alterada de 7 formas:
  original        -> a máscara do especialista (referência)
  erosao_10       -> contorno 10% mais justo (encolhe a lesão)
  dilatacao_10    -> contorno 10% mais folgado (inclui um pouco de tecido)
  erosao_20       -> contorno 20% mais justo
  dilatacao_20    -> contorno 20% mais folgado
  elipse          -> a lesão vira uma elipse com mesma posição, área e orientação
                     (simula um contorno grosseiro, sem os detalhes da margem)
  retangulo       -> a máscara vira o retângulo inteiro do recorte
                     (sem nenhuma informação de formato)
A porcentagem é do raio equivalente da lesão (raio do círculo de mesma área),
então lesões grandes e pequenas são alteradas na mesma proporção.

Todo o resto do pré-processamento é o mesmo do treino (gerar_roi_bbox).
BUS-BRA: cada imagem é classificada pelo modelo do fold em que estava no TESTE.
Breast-Lesions-USG: média dos 5 modelos, como no teste externo.
Nenhum modelo é retreinado.

Leitura:
  - erosão/dilatação ≈ original -> o modelo tolera pequenas diferenças de contorno;
  - elipse cai muito            -> os detalhes da margem pesam (margem é critério BI-RADS);
  - retangulo cai muito         -> o formato da máscara é parte central da decisão.

Uso: .conda/bin/python experimento_mascara_3f.py   (leva alguns minutos)
"""
import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
import pickle
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image
from scipy import ndimage
from sklearn.metrics import roc_auc_score

from bus_bra_funcoes import criar_modelo_multimodal_3canais, _resize_pad

os.makedirs("resultados/graficos", exist_ok=True)
NOMES = ["original", "erosao_10", "dilatacao_10", "erosao_20", "dilatacao_20", "elipse", "retangulo"]


# ---------------- alterações da máscara (no tamanho original da imagem) ----------------
def disco(r):
    yy, xx = np.ogrid[-r:r + 1, -r:r + 1]
    return xx ** 2 + yy ** 2 <= r ** 2


def elipse_equivalente(m):
    ys, xs = np.nonzero(m)
    mu = np.array([xs.mean(), ys.mean()])
    cov = np.cov(np.vstack([xs, ys]))
    inv = np.linalg.inv(cov + 1e-6 * np.eye(2))
    yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
    d = np.stack([xx - mu[0], yy - mu[1]], axis=-1)
    q = np.einsum("...i,ij,...j->...", d, inv, d)
    return q <= 4.0          # elipse uniforme: variância no eixo = (semi-eixo)² / 4


def alterar(m, nome):
    m = m > 0
    if nome == "original" or m.sum() == 0:
        return m
    r_eq = np.sqrt(m.sum() / np.pi)
    if nome.startswith(("erosao", "dilatacao")):
        r = max(1, int(round(r_eq * int(nome.split("_")[1]) / 100)))
        if nome.startswith("erosao"):
            nova = ndimage.binary_erosion(m, structure=disco(r))
            return nova if nova.sum() > 0 else m
        return ndimage.binary_dilation(m, structure=disco(r))
    if nome == "elipse":
        return elipse_equivalente(m)
    if nome == "retangulo":
        ys, xs = np.nonzero(m)
        nova = np.zeros_like(m)
        nova[ys.min():ys.max() + 1, xs.min():xs.max() + 1] = True
        return nova
    raise ValueError(nome)


# ---------------- mesmo pré-processamento do gerar_roi_bbox ----------------
def montar_entrada(img, m, tamanho=224):
    m = m.astype(np.float32)
    ys, xs = np.where(m > 0)
    x0, y0 = int(xs.min()), int(ys.min())
    w, h = int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)
    roi = img[y0:y0 + h, x0:x0 + w]
    roi_mask = m[y0:y0 + h, x0:x0 + w]
    p5, p95 = np.percentile(roi, [5, 95])
    roi = np.clip((roi - p5) / (p95 - p5), 0, 1) if p95 > p5 else roi / 255.0
    roi = _resize_pad(roi, tamanho)
    roi_mask = _resize_pad(roi_mask, tamanho, binary=True)
    return np.stack([roi, roi * roi_mask, roi_mask], axis=-1)


def ler(caminho):
    return np.asarray(Image.open(caminho).convert("L"), dtype=np.float32)


def metricas(y_real, prob):
    y_prev = (prob >= 0.5).astype(int)
    return {"AUC": roc_auc_score(y_real, prob),
            "Sensibilidade": ((y_prev == 1) & (y_real == 1)).sum() / (y_real == 1).sum(),
            "Especificidade": ((y_prev == 0) & (y_real == 0)).sum() / (y_real == 0).sum()}


def carregar_modelo(fold):
    modelo = criar_modelo_multimodal_3canais()
    modelo.load_weights(f"resultados/modelo_3f_fold{fold}.keras")
    return modelo


# ---------------- BUS-BRA ----------------
dados = pd.read_csv("resultados/dados.csv")
y = dados["target_malignant"].values
previsoes_salvas = pickle.load(open("resultados/3f_previsoes_10.pkl", "rb"))
probs = {n: np.zeros(len(y)) for n in NOMES}
area_rel = {n: np.zeros(len(y)) for n in NOMES}
linhas = []

for fold in range(1, 6):
    idx = np.where(dados["kFold"].values == fold)[0]
    modelo = carregar_modelo(fold)
    lotes = {n: [] for n in NOMES}
    for i in idx:
        img = ler(dados.link_imagem[i])
        m0 = ler(dados.link_mascara[i]) > 0
        for n in NOMES:
            m = alterar(m0, n)
            area_rel[n][i] = m.sum() / m0.sum()
            lotes[n].append(montar_entrada(img, m))
    for n in NOMES:
        prob = modelo.predict(np.stack(lotes[n]).astype("float32"), batch_size=32, verbose=0).ravel()
        probs[n][idx] = prob
        linhas.append({"fold": fold, "versao": n, **metricas(y[idx], prob)})
    dif = np.abs(probs["original"][idx] - np.ravel(previsoes_salvas[fold - 1][1])).max()
    print(f"fold {fold}: {len(idx)} imagens | diferença máx. para as previsões salvas = {dif:.2e}")

por_fold = pd.DataFrame(linhas)
por_fold.to_csv("resultados/experimento_mascara_3f_por_fold.csv", index=False)
cols = ["AUC", "Sensibilidade", "Especificidade"]
resumo = por_fold.groupby("versao")[cols].agg(["mean", "std"]).reindex(NOMES)
tabela = pd.DataFrame({c: [f"{m:.3f} ± {s:.3f}" for m, s in resumo[c].values] for c in cols}, index=NOMES)
dec0 = probs["original"] >= 0.5
tabela["Decisões que mudaram"] = [f"{((probs[n] >= 0.5) != dec0).mean():.1%}" for n in NOMES]
tabela["Área da máscara (mediana, × original)"] = [f"{np.median(area_rel[n]):.2f}" for n in NOMES]

# ---------------- Breast-Lesions-USG (teste externo) ----------------
breast = pd.read_excel("data/Breast-Lesion/BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx")
breast = breast[breast["BIRADS"].astype(str).str.strip() != "1"].reset_index(drop=True)
yb = (breast["Classification"].astype(str).str.lower() == "malignant").astype(int).values
pasta = "data/Breast-Lesion/Images"
entradas_b = {n: [] for n in NOMES}
for nome_img, nome_mask in zip(breast["Image_filename"], breast["Mask_tumor_filename"]):
    img = ler(os.path.join(pasta, nome_img))
    m0 = ler(os.path.join(pasta, nome_mask)) > 0
    for n in NOMES:
        entradas_b[n].append(montar_entrada(img, alterar(m0, n)))
probs_b = {n: np.zeros(len(yb)) for n in NOMES}
for fold in range(1, 6):
    modelo = carregar_modelo(fold)
    for n in NOMES:
        probs_b[n] += modelo.predict(np.stack(entradas_b[n]).astype("float32"),
                                     batch_size=32, verbose=0).ravel() / 5
salvo = np.load("resultados/probs_breast_3f.npy").reshape(5, -1).mean(axis=0)
print(f"Breast: diferença máx. para as previsões salvas = {np.abs(probs_b['original'] - salvo).max():.2e}")
ext = pd.DataFrame([metricas(yb, probs_b[n]) for n in NOMES], index=NOMES).round(3)
tabela["AUC no teste externo"] = ext["AUC"].map(lambda v: f"{v:.3f}")

tabela.to_csv("resultados/experimento_mascara_3f.csv")
np.savez("resultados/experimento_mascara_3f_probs.npz",
         **{f"busbra_{n}": probs[n] for n in NOMES}, **{f"breast_{n}": probs_b[n] for n in NOMES})
pd.set_option("display.width", 250)
print("\nModelo 3.f com a máscara alterada (BUS-BRA: média ± DP dos 5 folds)\n")
print(tabela.to_string())

# ---------------- figura: AUC por versão, nos dois bancos ----------------
rot = {"original": "Original", "erosao_10": "Erosão\n10%", "dilatacao_10": "Dilatação\n10%",
       "erosao_20": "Erosão\n20%", "dilatacao_20": "Dilatação\n20%", "elipse": "Elipse",
       "retangulo": "Retângulo"}
x = np.arange(len(NOMES))
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.bar(x - 0.18, resumo["AUC"]["mean"].values, 0.36, yerr=resumo["AUC"]["std"].values, capsize=3,
       color="#1F3864", label="BUS-BRA (validação cruzada)")
ax.bar(x + 0.18, ext["AUC"].values, 0.36, color="#8FA9D6", label="Breast-Lesions-USG (teste externo)")
ax.axhline(0.5, ls="--", lw=1, color="#888")
ax.set_xticks(x, [rot[n] for n in NOMES])
ax.set_ylim(0.4, 1.0)
ax.set_ylabel("AUC")
ax.set_title("Modelo 3.f: quanto o desempenho depende da máscara desenhada à mão?", loc="left")
ax.legend(frameon=False, loc="lower left")
for lado in ["top", "right"]:
    ax.spines[lado].set_visible(False)
fig.tight_layout()
fig.savefig("resultados/graficos/mascara_3f_auc.png", dpi=150)

# exemplo visual de uma lesão maligna com as 7 máscaras (canal 0 com o contorno)
i = int(np.where((dados.kFold.values == 1) & (y == 1))[0][0])
img = ler(dados.link_imagem[i]); m0 = ler(dados.link_mascara[i]) > 0
fig, axs = plt.subplots(1, len(NOMES), figsize=(17, 3))
for a, n in zip(axs, NOMES):
    e = montar_entrada(img, alterar(m0, n))
    a.imshow(e[..., 0], cmap="gray", vmin=0, vmax=1)
    a.contour(e[..., 2], levels=[0.5], colors="#E0A000", linewidths=1)
    a.set_title(f"{rot[n].replace(chr(10), ' ')}\nP = {probs[n][i]:.2f}", fontsize=9)
    a.axis("off")
fig.tight_layout()
fig.savefig("resultados/graficos/mascara_3f_exemplo.png", dpi=130)
print("\nfiguras: resultados/graficos/mascara_3f_auc.png e mascara_3f_exemplo.png")
