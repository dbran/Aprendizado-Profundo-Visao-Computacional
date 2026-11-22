"""Grad-CAM (XAI) para os modelos 3.a (CNN do zero, imagem completa) e
3.f (ResNet50 fine-tuning, ROI recortada em 3 canais).

Grad-CAM responde: "para qual região da imagem a rede olhou para tomar
a decisão que tomou?". Passos:
  1. pega os mapas da ÚLTIMA camada convolucional (A_k);
  2. calcula o gradiente da saída (prob. da classe prevista) em relação a cada mapa;
  3. faz a média espacial desses gradientes -> um peso por mapa (alpha_k);
  4. soma ponderada sum_k alpha_k * A_k, aplica ReLU e normaliza em [0, 1].

Cada imagem é explicada pelo modelo do fold em que ela estava no TESTE
(o modelo nunca a viu no treino).

Uso: .conda/bin/python grad_cam.py
"""
import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
import pickle
import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow import keras as ke
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from bus_bra_funcoes import criar_modelo, criar_modelo_multimodal_3canais

FOLD = 1    # fold usado nos exemplos
os.makedirs("resultados/graficos", exist_ok=True)

#----------------- desenhar o card -----------------
def desenhar_card(ax, legenda, cor="#e8e8e8"):
    """Desenha um card: moldura arredondada em volta da imagem + legenda embaixo."""
    # 1) moldura atrás da imagem
    moldura = FancyBboxPatch((-0.04, -0.16), 1.08, 1.20,
                             boxstyle="round,pad=0,rounding_size=0.04",
                             transform=ax.transAxes,
                             facecolor=cor, edgecolor="gray", linewidth=1,
                             clip_on=False, zorder=-1)
    ax.add_patch(moldura)
    # 2) legenda embaixo
    ax.text(0.5, -0.04, legenda, transform=ax.transAxes,
            ha="center", va="top", fontsize=9)

# ---------------- dados ----------------
dados = pd.read_csv("resultados/dados.csv")
y = np.load("resultados/y.npy")
X_3a = np.load("resultados/x_3a.npy", mmap_mode="r")    # (N, 256, 256, 1) imagem completa
M_256 = np.load("resultados/x_3b.npy", mmap_mode="r")   # (N, 256, 256)    máscara no mesmo enquadramento
X_3f = np.load("resultados/x_3f.npy", mmap_mode="r")    # (N, 224, 224, 3) [ROI, ROI*máscara, máscara]
idx_teste = np.where(dados["kFold"].values == FOLD)[0]


# ---------------- modelos ----------------
# O .keras do 3.f tem camadas Lambda que não recarregam; por isso recriamos a
# arquitetura com a mesma função do treino e carregamos só os pesos.
modelo_3a = criar_modelo()
modelo_3a.load_weights(f"resultados/modelo_3a_fold{FOLD}.keras")
modelo_3f = criar_modelo_multimodal_3canais()
modelo_3f.load_weights(f"resultados/modelo_3f_fold{FOLD}.keras")


def gradcam_3a(img):
    """3.a é Sequential: a última convolução é a 3ª Conv2D (64×64×128).
    Separamos o modelo em 'até a convolução' e 'resto' para observar os mapas."""
    camadas = modelo_3a.layers
    i_conv = max(i for i, l in enumerate(camadas) if isinstance(l, ke.layers.Conv2D))
    with tf.GradientTape() as tape:
        x = tf.convert_to_tensor(img[None], tf.float32)
        for l in camadas[:i_conv + 1]:
            x = l(x)
        mapas = x                                  # A_k
        tape.watch(mapas)
        for l in camadas[i_conv + 1:]:
            x = l(x)
        prob = x[0, 0]                             # P(maligno)
        alvo = _alvo(prob)
    return _combinar(tape.gradient(alvo, mapas), mapas), float(prob)


def gradcam_3f(img):
    """3.f: a ResNet50 inteira é UMA camada do modelo (x = base(x)); a saída
    dela já é a última convolução (conv5_block3_out, 7×7×2048).
    Refazemos o caminho do modelo sem o data augmentation (só atua no treino)."""
    # atenção: o data augmentation também é um ke.Model (Sequential), por isso buscamos pelo nome
    base = next(l for l in modelo_3f.layers if l.name.startswith("resnet50"))
    cabeca = modelo_3f.layers[modelo_3f.layers.index(base) + 1:]   # GAP, Dense, Dropout, Dense
    with tf.GradientTape() as tape:
        x = tf.convert_to_tensor(img[None], tf.float32) * 255.0
        x = tf.keras.applications.resnet50.preprocess_input(x)
        mapas = base(x, training=False)
        tape.watch(mapas)
        x = mapas
        for l in cabeca:
            x = l(x, training=False)
        prob = x[0, 0]
        alvo = _alvo(prob)
    return _combinar(tape.gradient(alvo, mapas), mapas), float(prob)


def _alvo(prob):
    """Explica a classe PREVISTA: P(maligno) se a rede disse maligno,
    1 - P(maligno) se disse benigno. Sem isso, os casos benignos dariam um
    mapa vazio (a rede não vê 'malignidade' em lugar nenhum)."""
    return prob if prob >= 0.5 else 1.0 - prob


def _combinar(grads, mapas):
    """Passos 3 e 4: pesos = média espacial dos gradientes; soma ponderada + ReLU."""
    pesos = tf.reduce_mean(grads, axis=(1, 2))[0]          # (canais,)
    cam = tf.nn.relu(tf.reduce_sum(mapas[0] * pesos, axis=-1)).numpy()
    return cam / cam.max() if cam.max() > 0 else cam


def redimensionar(cam, tamanho):
    return tf.image.resize(cam[..., None], (tamanho, tamanho), "bilinear").numpy()[..., 0]


def fracao_dentro(cam, mascara):
    """Quanto do 'calor' cai dentro da lesão (0 = nada, 1 = tudo)."""
    return float((cam * (mascara > 0.5)).sum() / (cam.sum() + 1e-8))


# ---------------- escolha dos casos (pelas previsões do 3.f) ----------------
yt, yp = pickle.load(open("resultados/3f_previsoes_10.pkl", "rb"))[FOLD - 1]
yp = np.ravel(yp)
mal, ben = yt == 1, yt == 0
casos = {
    "VP (maligno, acertou)": idx_teste[np.where(mal)[0][np.argmax(yp[mal])]],
    "VN (benigno, acertou)": idx_teste[np.where(ben)[0][np.argmin(yp[ben])]],
    "FN (maligno, errou)":   idx_teste[np.where(mal)[0][np.argmin(yp[mal])]],
    "FP (benigno, errou)":   idx_teste[np.where(ben)[0][np.argmax(yp[ben])]],
}
def resultado(real, prob):
    disse_maligno = prob >= 0.5
    if disse_maligno and real == 1:
        return "VP (acertou)"
    elif not disse_maligno and real == 0:
        return "VN (acertou)"
    elif not disse_maligno and real == 1:
        return "FN (errou)"
    else:
        return "FP (errou)"
  
# ---------------- figura ----------------
fig, ax = plt.subplots(len(casos), 4, figsize=(13, 3.3 * len(casos)))
for lin, (rotulo, i) in enumerate(casos.items()):
    cam_a, p_a = gradcam_3a(X_3a[i])
    cam_f, p_f = gradcam_3f(X_3f[i])
    cam_a, cam_f = redimensionar(cam_a, 256), redimensionar(cam_f, 224)

    ax[lin, 0].imshow(X_3a[i, ..., 0], cmap="gray")
    ax[lin, 0].contour(M_256[i], levels=[0.5], colors="lime", linewidths=1)
    desenhar_card(ax[lin, 0], f"{dados.ID[i]}  \nreal: {'maligno' if y[i] == 1 else 'benigno'}")
    ax[lin, 1].imshow(X_3a[i, ..., 0], cmap="gray")
    ax[lin, 1].imshow(cam_a, cmap="jet", alpha=0.45)
    ax[lin, 1].contour(M_256[i], levels=[0.5], colors="white", linewidths=1)
    desenhar_card(ax[lin, 1], f"3.a  P(mal)={p_a:.2f}  \n{resultado(y[i], p_a)} | dentro={fracao_dentro(cam_a, M_256[i]):.0%}")
    ax[lin, 2].imshow(X_3f[i, ..., 0], cmap="gray")
    ax[lin, 2].contour(X_3f[i, ..., 2], levels=[0.5], colors="lime", linewidths=1)
    desenhar_card(ax[lin, 2], "ROI recortada (entrada do 3.f)")
    ax[lin, 3].imshow(X_3f[i, ..., 0], cmap="gray")
    ax[lin, 3].imshow(cam_f, cmap="jet", alpha=0.45)
    ax[lin, 3].contour(X_3f[i, ..., 2], levels=[0.5], colors="white", linewidths=1)
    desenhar_card(ax[lin, 3], f"3.f  P(mal)={p_f:.2f}  \n{resultado(y[i], p_f)} | dentro={fracao_dentro(cam_f, X_3f[i, ..., 2]):.0%}")
for a in ax.ravel():
    a.axis("off")
fig.suptitle(f"Grad-CAM da classe prevista — fold {FOLD} (contorno = lesão marcada pelo médico; dentro = % da atenção na lesão)", fontsize=13)
fig.tight_layout(rect=(0, 0, 1, 0.98))

fig.savefig("resultados/graficos/gradcam_3a_3f.png", dpi=130)
print("figura salva em resultados/graficos/gradcam_3a_3f.png")
print(resultado(1, 0.9))   # disse maligno, era maligno → ?
print(resultado(0, 0.1))   # disse benigno, era benigno → ?
print(resultado(1, 0.1))   # disse benigno, era maligno → ?
print(resultado(0, 0.9))   # disse maligno, era benigno → ?

# ---------------- medida quantitativa no fold inteiro ----------------
# Fração do calor dentro da lesão, para todas as imagens de teste do fold.
fr_a = [fracao_dentro(redimensionar(gradcam_3a(X_3a[i])[0], 256), M_256[i]) for i in idx_teste]
fr_f = [fracao_dentro(redimensionar(gradcam_3f(X_3f[i])[0], 224), X_3f[i, ..., 2]) for i in idx_teste]
area_a = M_256[idx_teste].mean(axis=(1, 2))           # fração da imagem ocupada pela lesão
area_f = X_3f[idx_teste, ..., 2].mean(axis=(1, 2))
print(f"\nFold {FOLD}: {len(idx_teste)} imagens de teste")
print(f"3.a: calor dentro da lesão = {np.mean(fr_a):.1%} (mediana {np.median(fr_a):.1%}) | lesão ocupa {area_a.mean():.1%} da imagem")
print(f"3.f: calor dentro da lesão = {np.mean(fr_f):.1%} (mediana {np.median(fr_f):.1%}) | lesão ocupa {area_f.mean():.1%} da ROI")
