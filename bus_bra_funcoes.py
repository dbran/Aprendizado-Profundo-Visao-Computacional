# bus_bra_funcoes.py
import numpy as np
import pandas as pd
from PIL import Image
import os, pickle
import tensorflow as tf
from tensorflow import keras as ke
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (accuracy_score, precision_score,
                              f1_score, roc_auc_score, confusion_matrix, roc_curve, auc)

os.makedirs("resultados", exist_ok=True)

def criar_modelo():
    """CNN padrão: 3 blocos conv + Dense(64)."""
    model = ke.Sequential()
    model.add(ke.layers.Input(shape=(256, 256, 1)))
    model.add(ke.layers.Conv2D(32, kernel_size=(3,3), activation='relu', padding='same'))
    model.add(ke.layers.MaxPooling2D((2,2)))
    model.add(ke.layers.Conv2D(64, kernel_size=(3,3), activation='relu', padding='same'))
    model.add(ke.layers.MaxPooling2D((2,2)))
    model.add(ke.layers.Conv2D(128, kernel_size=(3,3), activation='relu', padding='same'))
    model.add(ke.layers.MaxPooling2D((2,2)))
    model.add(ke.layers.MaxPooling2D((2,2)))
    model.add(ke.layers.Flatten())
    model.add(ke.layers.Dense(64, activation='relu'))
    model.add(ke.layers.Dense(1, activation='sigmoid'))
    model.compile(loss='binary_crossentropy', metrics=['accuracy'])
    return model


def criar_modelo_resnet50(img_size=256):
    """Transfer Learning com ResNet50 (pré-treinado no ImageNet).
    Mesma família do ResNet18 usado por Gómez-Flores et al. (2024) no BUS-BRA.
    Inclui data augmentation, conversão grayscale->RGB e base congelada."""
    inputs = ke.Input(shape=(img_size, img_size, 1))

    # Data augmentation (ativa apenas durante treino)
    x = ke.Sequential([
        ke.layers.RandomFlip("horizontal"),
        ke.layers.RandomRotation(0.1),
        ke.layers.RandomZoom(0.1),
    ], name="data_augmentation")(inputs)

    # Grayscale -> RGB (modelos pré-treinados esperam 3 canais)
    x = ke.layers.Lambda(lambda t: tf.image.grayscale_to_rgb(t))(x)
    # Preprocessamento do ResNet50 (espera valores em [0, 255])
    x = ke.layers.Lambda(lambda t: t * 255.0)(x)
    x = ke.layers.Lambda(tf.keras.applications.resnet50.preprocess_input)(x)

    # Base ResNet50 congelada
    base = tf.keras.applications.ResNet50(
        include_top=False,
        weights="imagenet",
        input_shape=(img_size, img_size, 3),
    )
    base.trainable = False
    x = base(x)

    # Cabeçote de classificação
    x = ke.layers.GlobalAveragePooling2D()(x)
    x = ke.layers.Dense(128, activation="relu")(x)
    x = ke.layers.Dropout(0.5)(x)
    outputs = ke.layers.Dense(1, activation="sigmoid")(x)

    model = ke.Model(inputs, outputs)
    model.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
    return model


def criar_modelo_densenet121(img_size=256):
    """Transfer Learning com DenseNet121 (pré-treinado no ImageNet).
    Usado por Wen et al. (2025) em classificação de ultrassom de mama."""
    inputs = ke.Input(shape=(img_size, img_size, 1))

    # Data augmentation (ativa apenas durante treino)
    x = ke.Sequential([
        ke.layers.RandomFlip("horizontal"),
        ke.layers.RandomRotation(0.1),
        ke.layers.RandomZoom(0.1),
    ], name="data_augmentation")(inputs)

    # Grayscale -> RGB
    x = ke.layers.Lambda(lambda t: tf.image.grayscale_to_rgb(t))(x)
    # Preprocessamento do DenseNet121 (espera valores em [0, 255])
    x = ke.layers.Lambda(lambda t: t * 255.0)(x)
    x = ke.layers.Lambda(tf.keras.applications.densenet.preprocess_input)(x)

    # Base DenseNet121 congelada
    base = tf.keras.applications.DenseNet121(
        include_top=False,
        weights="imagenet",
        input_shape=(img_size, img_size, 3),
    )
    base.trainable = False
    x = base(x)

    # Cabeçote de classificação
    x = ke.layers.GlobalAveragePooling2D()(x)
    x = ke.layers.Dense(128, activation="relu")(x)
    x = ke.layers.Dropout(0.5)(x)
    outputs = ke.layers.Dense(1, activation="sigmoid")(x)

    model = ke.Model(inputs, outputs)
    model.compile(optimizer="adam", loss="binary_crossentropy", metrics=["accuracy"])
    return model


def criar_modelo_resnet50_finetune(img_size=256, n_camadas_descongelar=30, lr=1e-5):
    """Transfer Learning com ResNet50 + FINE-TUNING.
    Diferente de criar_modelo_resnet50: as últimas 'n_camadas_descongelar'
    da base são treináveis com learning rate baixo, como em Gómez-Flores (2024).

    Args:
        img_size: tamanho da entrada
        n_camadas_descongelar: quantas camadas do final da base ficam treináveis
        lr: learning rate baixo para não destruir os pesos pré-treinados
    """
    inputs = ke.Input(shape=(img_size, img_size, 1))

    # Data augmentation
    x = ke.Sequential([
        ke.layers.RandomFlip("horizontal"),
        ke.layers.RandomRotation(0.1),
        ke.layers.RandomZoom(0.1),
    ], name="data_augmentation")(inputs)

    # Grayscale -> RGB
    x = ke.layers.Lambda(lambda t: tf.image.grayscale_to_rgb(t))(x)
    x = ke.layers.Lambda(lambda t: t * 255.0)(x)
    x = ke.layers.Lambda(tf.keras.applications.resnet50.preprocess_input)(x)

    # Base ResNet50
    base = tf.keras.applications.ResNet50(
        include_top=False,
        weights="imagenet",
        input_shape=(img_size, img_size, 3),
    )
    # Congela tudo, depois descongela as últimas N camadas
    base.trainable = True
    for layer in base.layers[:-n_camadas_descongelar]:
        layer.trainable = False
    x = base(x)

    # Cabeçote
    x = ke.layers.GlobalAveragePooling2D()(x)
    x = ke.layers.Dense(128, activation="relu")(x)
    x = ke.layers.Dropout(0.5)(x)
    outputs = ke.layers.Dense(1, activation="sigmoid")(x)

    model = ke.Model(inputs, outputs)
    # Learning rate baixo para fine-tuning (não destrói pesos do ImageNet)
    model.compile(
        optimizer=ke.optimizers.Adam(learning_rate=lr),
        loss="binary_crossentropy",
        metrics=["accuracy"],
    )
    return model


def criar_modelo_multimodal_3canais(img_size=224, n_camadas_descongelar=30, lr=1e-5):
    """Modelo MULTIMODAL (item c): recebe uma imagem de 3 canais que combina
    a ROI em cinza, a informação da lesão (ROI * máscara) e a própria máscara,
    conforme o método de Moon et al. usado por Gómez-Flores et al. (2024).

    ResNet50 com fine-tuning (mesma estratégia do modelo 3.e).
    """
    inputs = ke.Input(shape=(img_size, img_size, 3))

    # Data augmentation
    x = ke.Sequential([
        ke.layers.RandomFlip("horizontal"),
        ke.layers.RandomRotation(0.1),
        ke.layers.RandomZoom(0.1),
    ], name="data_augmentation")(inputs)

    # A entrada já possui 3 canais; basta reescalar e normalizar para o ResNet50
    x = ke.layers.Lambda(lambda t: t * 255.0)(x)
    x = ke.layers.Lambda(tf.keras.applications.resnet50.preprocess_input)(x)

    # Base ResNet50 com fine-tuning das últimas camadas
    base = tf.keras.applications.ResNet50(
        include_top=False,
        weights="imagenet",
        input_shape=(img_size, img_size, 3),
    )
    base.trainable = True
    for layer in base.layers[:-n_camadas_descongelar]:
        layer.trainable = False
    x = base(x)

    # Cabeçote de classificação
    x = ke.layers.GlobalAveragePooling2D()(x)
    x = ke.layers.Dense(128, activation="relu")(x)
    x = ke.layers.Dropout(0.5)(x)
    outputs = ke.layers.Dense(1, activation="sigmoid")(x)

    model = ke.Model(inputs, outputs)
    model.compile(
        optimizer=ke.optimizers.Adam(learning_rate=lr),
        loss="binary_crossentropy",
        metrics=["accuracy"],
    )
    return model


def criar_modelo_imagem_birads(img_size=224, n_birads=4, n_camadas_descongelar=30, lr=1e-5):
    """Modelo HÍBRIDO (item d): combina a ROI multimodal (3 canais) com a
    variável clínica BI-RADS (one-hot). Duas entradas, fundidas antes do
    classificador final.

    ResNet50 com fine-tuning para o ramo de imagem + ramo denso para o BI-RADS.
    """
    # --- ramo da imagem (ROI multimodal de 3 canais) ---
    img_in = ke.Input(shape=(img_size, img_size, 3), name="imagem")
    x = ke.Sequential([
        ke.layers.RandomFlip("horizontal"),
        ke.layers.RandomRotation(0.1),
        ke.layers.RandomZoom(0.1),
    ], name="data_augmentation")(img_in)
    x = ke.layers.Lambda(lambda t: t * 255.0)(x)
    x = ke.layers.Lambda(tf.keras.applications.resnet50.preprocess_input)(x)

    base = tf.keras.applications.ResNet50(
        include_top=False,
        weights="imagenet",
        input_shape=(img_size, img_size, 3),
    )
    base.trainable = True
    for layer in base.layers[:-n_camadas_descongelar]:
        layer.trainable = False
    x = base(x)
    x = ke.layers.GlobalAveragePooling2D()(x)
    x = ke.layers.Dense(128, activation="relu")(x)

    # --- ramo da variável clínica BI-RADS ---
    b_in = ke.Input(shape=(n_birads,), name="birads")
    b = ke.layers.Dense(16, activation="relu")(b_in)

    # --- fusão ---
    c = ke.layers.Concatenate()([x, b])
    c = ke.layers.Dense(64, activation="relu")(c)
    c = ke.layers.Dropout(0.5)(c)
    outputs = ke.layers.Dense(1, activation="sigmoid")(c)

    model = ke.Model([img_in, b_in], outputs)
    model.compile(
        optimizer=ke.optimizers.Adam(learning_rate=lr),
        loss="binary_crossentropy",
        metrics=["accuracy"],
    )
    return model


def treinar_e_salvar(x_dados, nome, dados, y, epocas=10, modelo_fn=None,
                     usar_class_weight=False, batch_size=32):
    """Treina com 5-fold CV e salva os resultados.

    Args:
        x_dados: array numpy com as imagens/máscaras, OU lista/tupla de arrays
            (para modelos de múltiplas entradas, como o 3.g: imagem + BI-RADS)
        nome: nome do modelo (ex: '3a', '3b', '3c')
        dados: DataFrame com a coluna 'kFold'
        y: rótulos
        epocas: número de épocas
        modelo_fn: função que cria o modelo (padrão: criar_modelo)
        usar_class_weight: se True, calcula pesos inversamente proporcionais
            à frequência das classes no treino (balanceia benigno/maligno)
        batch_size: tamanho do lote
    """
    ke.utils.set_random_seed(20)
    if modelo_fn is None:
        modelo_fn = criar_modelo
    # Suporta entrada única (array) ou múltiplas entradas (lista/tupla de arrays)
    if isinstance(x_dados, (list, tuple)):
        x_lista = [np.asarray(a) for a in x_dados]
        def _selecionar(mask):
            return [a[mask] for a in x_lista]
    else:
        x_dados = np.asarray(x_dados)   # garante indexacao booleana
        def _selecionar(mask):
            return x_dados[mask]
    y = np.asarray(y)
    kfold = dados["kFold"].values
    historicos, previsoes_teste = [], []

    for fold_num in range(1, 6):
        eh_teste = kfold == fold_num
        eh_val = kfold == (fold_num % 5 + 1)     # o fold seguinte vira validação
        eh_treino = ~(eh_teste | eh_val)         # os outros 3 viram treino
        print(f"=== Rodada {fold_num} ({nome}): treino={eh_treino.sum()}, "
              f"validação={eh_val.sum()}, teste={eh_teste.sum()} ===")

        # Calcula class weight a partir dos dados DESTE fold de treino
        class_weight = None
        if usar_class_weight:
            y_treino = y[eh_treino]
            n_total = len(y_treino)
            n_maligno = (y_treino == 1).sum()
            n_benigno = (y_treino == 0).sum()
            # Peso inverso à frequência: classe rara (maligna) recebe peso maior
            class_weight = {
                0: n_total / (2 * n_benigno),
                1: n_total / (2 * n_maligno),
            }
            print(f"    class_weight={class_weight}")

        modelo = modelo_fn()
        h = modelo.fit(x=_selecionar(eh_treino), y=y[eh_treino], epochs=epocas,
                       validation_data=(_selecionar(eh_val), y[eh_val]),
                       class_weight=class_weight, batch_size=batch_size)

        historicos.append(h.history)
        previsoes_teste.append((y[eh_teste], modelo.predict(_selecionar(eh_teste))))
        modelo.save(f"resultados/modelo_{nome}_fold{fold_num}.keras")

        with open(f"resultados/{nome}_historicos_10.pkl", "wb") as f:
            pickle.dump(historicos, f)
        with open(f"resultados/{nome}_previsoes_10.pkl", "wb") as f:
            pickle.dump(previsoes_teste, f)

    return historicos, previsoes_teste

#Redimensiona para 256x256 sem deformar (proporcional + padding preto)
def carregar_256(caminho, tamanho=256):
    img = Image.open(caminho).convert("L")
    largura, altura = img.size
    escala = tamanho / max(largura, altura)
    nova = img.resize((round(largura * escala), round(altura * escala)))
    quadro = Image.new("L", (tamanho, tamanho), 0)
    quadro.paste(nova, ((tamanho - nova.size[0]) // 2, (tamanho - nova.size[1]) // 2))
    return np.array(quadro)


def gerar_roi(X_img, X_mask):
    """Gera imagens ROI: a imagem original com tudo fora da máscara zerado.
    Preserva a textura/ecogenicidade da lesão, removendo o tecido ao redor.
    Usado por Gómez-Flores et al. (2024) no BUS-BRA.

    Args:
        X_img: array (N, 256, 256, 1) com as imagens originais normalizadas [0,1]
        X_mask: array (N, 256, 256, 1) com as máscaras binárias

    Returns:
        array (N, 256, 256, 1) com a ROI (imagem * máscara)
    """
    X_img = np.asarray(X_img, dtype=np.float32)
    X_mask = np.asarray(X_mask, dtype=np.float32)
    # Garante que a máscara é binária
    X_mask_bin = (X_mask > 0.5).astype(np.float32)
    # ROI = imagem * máscara (preserva os pixels da lesão, zera o resto)
    X_roi = X_img * X_mask_bin
    return X_roi


def _resize_pad(arr, tamanho, binary=False):
    """Redimensiona preservando a proporção (maior lado -> tamanho) e completa
    o lado menor com padding circular (repetição), como em Gómez-Flores (2024)."""
    h, w = arr.shape
    escala = tamanho / max(h, w)
    nw, nh = max(1, round(w * escala)), max(1, round(h * escala))
    filtro = Image.NEAREST if binary else Image.BICUBIC
    img = Image.fromarray((arr * 255).astype(np.uint8)).resize((nw, nh), filtro)
    out = np.asarray(img, dtype=np.float32) / 255.0
    if binary:
        out = (out > 0.5).astype(np.float32)
    ph, pw = tamanho - nh, tamanho - nw
    out = np.pad(out, ((ph // 2, ph - ph // 2), (pw // 2, pw - pw // 2)), mode="wrap")
    return out


def gerar_roi_bbox(dados, pasta_img, pasta_mask, tamanho=224, stretch=True):
    """Item c (modelo multimodal): recorta a ROI pelo bounding box da lesão e
    monta a entrada de 3 canais [ROI em cinza, ROI * máscara, máscara].

    Reproduz o pré-processamento de Gómez-Flores et al. (2024) para a tarefa de
    classificação no BUS-BRA:
      1. o bounding box é calculado a partir da máscara binária;
      2. contrast stretching pelos percentis 5 e 95 (opcional);
      3. redimensionamento proporcional (maior lado -> 'tamanho') + padding circular;
      4. 3 canais pelo método de Moon et al.

    Args:
        dados: DataFrame com a coluna 'ID' (e, idealmente, 'link_imagem')
        pasta_img, pasta_mask: pastas das imagens e das máscaras
        tamanho: lado da imagem quadrada de saída (224, como no artigo)
        stretch: aplica contrast stretching (percentis 5/95)

    Returns:
        array (N, tamanho, tamanho, 3) em [0, 1]
    """
    canais = []
    for img_id in dados["ID"]:
        img = np.asarray(
            Image.open(os.path.join(pasta_img, img_id + ".png")).convert("L"),
            dtype=np.float32,
        )
        m = np.asarray(
            Image.open(os.path.join(pasta_mask, "mask" + img_id.removeprefix("bus") + ".png")).convert("L"),
            dtype=np.float32,
        )
        m = (m > 0).astype(np.float32)

        # 1) bounding box calculado a partir da máscara
        ys, xs = np.where(m > 0)
        if len(xs) == 0:                       # máscara vazia -> usa a imagem toda
            x0, y0, w, h = 0, 0, img.shape[1], img.shape[0]
        else:
            x0, y0 = int(xs.min()), int(ys.min())
            w, h = int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)
        roi = img[y0:y0 + h, x0:x0 + w]
        roi_mask = m[y0:y0 + h, x0:x0 + w]

        # 2) contrast stretching (percentis 5 e 95)
        if stretch:
            p5, p95 = np.percentile(roi, [5, 95])
            if p95 > p5:
                roi = np.clip((roi - p5) / (p95 - p5), 0, 1)
            else:
                roi = roi / 255.0
        else:
            roi = roi / 255.0

        # 3) resize proporcional + padding circular
        roi = _resize_pad(roi, tamanho)
        roi_mask = _resize_pad(roi_mask, tamanho, binary=True)

        # 4) 3 canais: [ROI em cinza, lesão (ROI * máscara), máscara]
        canais.append(np.stack([roi, roi * roi_mask, roi_mask], axis=-1))

    return np.stack(canais, axis=0).astype(np.float32)

# calcula o ROI para o BREAST
def gerar_roi_breast(dados, pasta_img, tamanho=224, stretch=True):
    canais = []
    for nome_img, nome_mask in zip(dados["Image_filename"], dados["Mask_tumor_filename"]):
        img = np.asarray(
            Image.open(os.path.join(pasta_img, nome_img)).convert("L"),
            dtype=np.float32,
        )
        m = np.asarray(
            Image.open(os.path.join(pasta_img, nome_mask)).convert("L"),
            dtype=np.float32,
        )
        m = (m > 0).astype(np.float32)

        # 1) bounding box calculado a partir da máscara
        ys, xs = np.where(m > 0)
        if len(xs) == 0:                       # máscara vazia -> usa a imagem toda
            x0, y0, w, h = 0, 0, img.shape[1], img.shape[0]
        else:
            x0, y0 = int(xs.min()), int(ys.min())
            w, h = int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)
        roi = img[y0:y0 + h, x0:x0 + w]
        roi_mask = m[y0:y0 + h, x0:x0 + w]

        # 2) contrast stretching (percentis 5 e 95)
        if stretch:
            p5, p95 = np.percentile(roi, [5, 95])
            if p95 > p5:
                roi = np.clip((roi - p5) / (p95 - p5), 0, 1)
            else:
                roi = roi / 255.0
        else:
            roi = roi / 255.0

        # 3) resize proporcional + padding circular
        roi = _resize_pad(roi, tamanho)
        roi_mask = _resize_pad(roi_mask, tamanho, binary=True)

        # 4) 3 canais: [ROI em cinza, lesão (ROI * máscara), máscara]
        canais.append(np.stack([roi, roi * roi_mask, roi_mask], axis=-1))

    return np.stack(canais, axis=0).astype(np.float32)


def codificar_birads(dados, classes=(2, 3, 4, 5)):
    """Item d: codifica a categoria BI-RADS em one-hot.

    Args:
        dados: DataFrame com a coluna 'BIRADS'
        classes: categorias consideradas (BI-RADS 2, 3, 4 e 5)

    Returns:
        array (N, len(classes)) em {0, 1}
    """
    valores = dados["BIRADS"].astype(int).values
    onehot = np.zeros((len(valores), len(classes)), dtype=np.float32)
    for i, c in enumerate(classes):
        onehot[:, i] = (valores == c).astype(np.float32)
    return onehot


# ===================== AVALIACAO DOS MODELOS =====================

def calcular_metricas_por_fold(previsoes):
    """previsoes: lista de tuplas (y_true, y_prob) por fold.
    Retorna um DataFrame com as metricas de cada fold."""
    linhas = []
    for fold, (y_true, y_prob) in enumerate(previsoes, 1):
        y_prob = y_prob.ravel()
        y_pred = (y_prob >= 0.5).astype(int)

        tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
        acc  = accuracy_score(y_true, y_pred)
        sens = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        spec = tn / (tn + fp) if (tn + fp) > 0 else 0.0
        prec = precision_score(y_true, y_pred, zero_division=0)
        f1   = f1_score(y_true, y_pred, zero_division=0)
        auroc= roc_auc_score(y_true, y_prob)

        linhas.append({
            'fold': fold,
            'accuracy': acc,
            'sensitivity': sens,
            'specificity': spec,
            'precision': prec,
            'f1': f1,
            'auc': auroc
        })
    return pd.DataFrame(linhas)


def teste_mcnemar(previsoes_a, previsoes_b, nome_a='A', nome_b='B', n_comparacoes=1):
    """Teste de McNemar para comparar dois modelos nas mesmas imagens de teste.
    previsoes_a, previsoes_b: listas de tuplas (y_true, y_prob) por fold.
    n_comparacoes: numero total de comparacoes (para correcao de Bonferroni).
    Retorna (tabela_contingencia, p_valor, p_valor_bonferroni)."""
    from scipy.stats import chi2

    y_true_all = []
    pred_a_all = []
    pred_b_all = []

    for (yt_a, yp_a), (yt_b, yp_b) in zip(previsoes_a, previsoes_b):
        yt_a = np.asarray(yt_a).ravel()
        yt_b = np.asarray(yt_b).ravel()
        assert np.array_equal(yt_a, yt_b), \
            "ordem/rotulos das imagens difere entre os modelos no fold"
        yp_a = np.asarray(yp_a).ravel()
        yp_b = np.asarray(yp_b).ravel()
        pa = (yp_a >= 0.5).astype(int)
        pb = (yp_b >= 0.5).astype(int)
        y_true_all.append(yt_a)
        pred_a_all.append(pa)
        pred_b_all.append(pb)

    y_true_all = np.concatenate(y_true_all)
    pred_a_all = np.concatenate(pred_a_all)
    pred_b_all = np.concatenate(pred_b_all)

    # Tabela de contingencia (2x2):
    #   a = ambos acertam,  b = A acerta e B erra
    #   c = A erra e B acerta, d = ambos erram
    a = np.sum((pred_a_all == y_true_all) & (pred_b_all == y_true_all))
    b = np.sum((pred_a_all == y_true_all) & (pred_b_all != y_true_all))
    c = np.sum((pred_a_all != y_true_all) & (pred_b_all == y_true_all))
    d = np.sum((pred_a_all != y_true_all) & (pred_b_all != y_true_all))

    # McNemar com correcao de continuidade
    if (b + c) == 0:
        chi2_stat = 0.0
        p_valor = 1.0
    else:
        chi2_stat = (abs(b - c) - 1) ** 2 / (b + c)
        p_valor = 1 - chi2.cdf(chi2_stat, df=1)

    p_bonferroni = min(p_valor * n_comparacoes, 1.0)

    tabela = pd.DataFrame(
        [[a, b], [c, d]],
        index=[f'{nome_a} acerta', f'{nome_a} erra'],
        columns=[f'{nome_b} acerta', f'{nome_b} erra']
    )

    print(f"=== Teste de McNemar: {nome_a} vs {nome_b} ===")
    print(f"Ambos acertam: {a}")
    print(f"{nome_a} acerta, {nome_b} erra: {b}")
    print(f"{nome_a} erra, {nome_b} acerta: {c}")
    print(f"Ambos erram: {d}")
    print(f"chi2 (com correcao de continuidade): {chi2_stat:.4f}")
    print(f"p-valor: {p_valor:.6f}")
    print(f"p-valor (Bonferroni, {n_comparacoes} comparacoes): {p_bonferroni:.6f}")
    if p_bonferroni < 0.05:
        print("-> Diferenca significativa apos Bonferroni (p < 0.05)")
    else:
        print("-> Nao significativa apos Bonferroni (p >= 0.05)")
    print()
    return tabela, p_valor, p_bonferroni


def resumo_metricas(df_metricas, metricas_cols=None):
    """Recebe o DataFrame de metricas por fold (com coluna 'modelo') e
    retorna (resumo_mean_std, variancia)."""
    if metricas_cols is None:
        metricas_cols = ['accuracy', 'sensitivity', 'specificity', 'precision', 'f1', 'auc']
    resumo = df_metricas.groupby('modelo')[metricas_cols].agg(['mean', 'std'])
    variancia = df_metricas.groupby('modelo')[metricas_cols].var()
    variancia.columns = [f'{c}_var' for c in variancia.columns]
    return resumo, variancia


def matriz_confusao_global(previsoes, nome, ax):
    """Plota a matriz de confusao de todos os folds concatenados no eixo 'ax'."""
    y_true = np.concatenate([p[0] for p in previsoes])
    y_prob = np.concatenate([p[1].ravel() for p in previsoes])
    y_pred = (y_prob >= 0.5).astype(int)
    cm = confusion_matrix(y_true, y_pred)
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=['Benigno', 'Maligno'],
                yticklabels=['Benigno', 'Maligno'], ax=ax)
    ax.set_title(f'Matriz de Confusão - {nome}')
    ax.set_xlabel('Previsto')
    ax.set_ylabel('Real')


def plotar_roc(previsoes, nome):
    """Plota a curva ROC de cada fold em uma unica figura."""
    plt.figure(figsize=(6, 5))
    for fold, (y_true, y_prob) in enumerate(previsoes, 1):
        y_prob = y_prob.ravel()
        fpr, tpr, _ = roc_curve(y_true, y_prob)
        roc_auc = auc(fpr, tpr)
        plt.plot(fpr, tpr, label=f'Fold {fold} (AUC={roc_auc:.3f})')
    plt.plot([0, 1], [0, 1], 'k--', alpha=0.3)
    plt.xlabel('Taxa de Falsos Positivos (1 - Especificidade)')
    plt.ylabel('Taxa de Verdadeiros Positivos (Sensibilidade)')
    plt.title(f'Curva ROC - {nome}')
    plt.legend(fontsize=8)


def plotar_historico(historicos, nome):
    """Plota as curvas de loss e accuracy (treino e validacao) por fold."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    for fold, h in enumerate(historicos, 1):
        axes[0].plot(h['loss'], label=f'Fold {fold} treino')
        axes[0].plot(h['val_loss'], label=f'Fold {fold} val', linestyle='--')
    axes[0].set_title(f'Loss - {nome}')
    axes[0].set_xlabel('Época')
    axes[0].set_ylabel('Loss')

    for fold, h in enumerate(historicos, 1):
        axes[1].plot(h['accuracy'], label=f'Fold {fold} treino')
        axes[1].plot(h['val_accuracy'], label=f'Fold {fold} val', linestyle='--')
    axes[1].set_title(f'Accuracy - {nome}')
    axes[1].set_xlabel('Época')
    axes[1].set_ylabel('Accuracy')

    handles, labels = axes[1].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=5, fontsize=8,
               bbox_to_anchor=(0.5, -0.05))
    plt.tight_layout()