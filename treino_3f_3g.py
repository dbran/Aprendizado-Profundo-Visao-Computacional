"""Treino dos modelos opcionais da Questão 3:

  3.f — MULTIMODAL (item c): ROI recortada pelo bounding box da máscara,
        entrada de 3 canais [ROI em cinza, ROI*máscara, máscara], ResNet50 + fine-tuning.
  3.g — HÍBRIDO (item d): ROI multimodal (3 canais) + variável clínica BI-RADS.

Ambos usam validação cruzada de 5 folds (folds oficiais do BUS-BRA) e class_weight.
"""
import os
import sys
import time

from seaborn import cm

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
import numpy as np
import pandas as pd

from bus_bra_funcoes import (gerar_roi_bbox, codificar_birads,
                             criar_modelo_multimodal_3canais,
                             criar_modelo_imagem_birads, treinar_e_salvar)

BASE = "data/BUSBRA"
os.makedirs("resultados", exist_ok=True)


def log(msg):
    print(msg, flush=True)


# ---------------- dados + folds ----------------
dados = pd.read_csv(f"{BASE}/bus_data.csv")
folds = pd.read_csv(f"{BASE}/5-fold-cv.csv")[["ID", "kFold"]]
dados = dados.merge(folds, on="ID", how="left")
y = (dados["Pathology"].str.lower() == "malignant").astype(int).values
log(f"dados: {len(dados)} imagens | benign={int((y==0).sum())} malign={int((y==1).sum())}")

# ---------------- 1) ROI multimodal (3 canais) ----------------
if os.path.exists("resultados/x_3f.npy"):
    X_3c = np.load("resultados/x_3f.npy")
    log(f"X_3c carregado do disco: {X_3c.shape}")
else:
    t = time.time()
    X_3c = gerar_roi_bbox(dados, f"{BASE}/Images", f"{BASE}/Masks", tamanho=224)
    np.save("resultados/x_3f.npy", X_3c)
    log(f"X_3c gerado: {X_3c.shape} em {time.time()-t:.1f}s")

# ---------------- 2) BI-RADS one-hot ----------------
X_bir = codificar_birads(dados)
np.save("resultados/x_birads.npy", X_bir)
log(f"X_bir: {X_bir.shape}")

# ---------------- 3) Modelo 3.f (multimodal) ----------------
if os.path.exists("resultados/3f_previsoes_10.pkl"):
    log("3.f ja treinado — pulando")
else:
    t = time.time()
    log(">>> treinando 3.f (multimodal, 20 epocas, 5 folds)")
    treinar_e_salvar(X_3c, "3f", dados, y, epocas=20,
                     modelo_fn=criar_modelo_multimodal_3canais,
                     usar_class_weight=True, batch_size=32)
    log(f"<<< 3.f concluido em {time.time()-t:.1f} min")

# ---------------- 4) Modelo 3.g (hibrido imagem + BI-RADS) ----------------
if os.path.exists("resultados/3g_previsoes_10.pkl"):
    log("3.g ja treinado — pulando")
else:
    t = time.time()
    log(">>> treinando 3.g (imagem + BI-RADS, 20 epocas, 5 folds)")
    treinar_e_salvar([X_3c, X_bir], "3g", dados, y, epocas=20,
                     modelo_fn=criar_modelo_imagem_birads,
                     usar_class_weight=True, batch_size=32)
    log(f"<<< 3.g concluido em {time.time()-t:.1f} min")

log("TREINO FINALIZADO")
