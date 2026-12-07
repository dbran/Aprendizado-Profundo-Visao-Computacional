"""Treino dos modelos 3c, 3d e 3e da Questão 3 (transfer learning), com os 5 folds oficiais do BUS-BRA.

  3c — imagem inteira (256 × 256, 1 canal), ResNet50 pré-treinada no ImageNet, base CONGELADA,
       Adam 0,001, 10 épocas, sem pesos de classe.            -> criar_modelo_resnet50
  3d — imagem inteira, DenseNet121 pré-treinada, base CONGELADA, Adam 0,001, 10 épocas, sem pesos
       de classe.                                               -> criar_modelo_densenet121
  3e — imagem × máscara (a lesão visível e o fundo preto; gerar_roi), ResNet50 com AJUSTE FINO das
       últimas 30 camadas, Adam 1e-5, 20 épocas, COM pesos de classe. -> criar_modelo_resnet50_finetune

As redes, o aumento de dados e a divisão dos folds estão em bus_bra_funcoes.py (as mesmas funções usadas
no treino original): em cada rodada, 1 fold = teste, o fold seguinte = acompanhamento do treino, os 3
restantes = treino; semente fixa (set_random_seed(20)). Entradas: os arrays salvos em resultados/
(x_3a.npy = imagem inteira; x_3b.npy = máscara), os mesmos do 3a e do 3b.

Saídas (como no treino original): resultados/{3c,3d,3e}_historicos_10.pkl, {3c,3d,3e}_previsoes_10.pkl e
modelo_{3c,3d,3e}_fold{1..5}.keras. Para NÃO sobrescrever os resultados usados no artigo, um modelo só é
treinado se o arquivo de previsões dele ainda não existir (mesma regra do treino_3f_3g.py).

Uso (na raiz do projeto):
  .conda/bin/python treino_3c_3d_3e.py             # treina o que estiver faltando
  .conda/bin/python treino_3c_3d_3e.py --conferir  # não treina: confere se os modelos salvos têm a
                                                   # arquitetura destas funções e reproduzem as previsões
                                                   # salvas a partir destas entradas

Observação honesta: o treino original do 3c, 3d e 3e foi feito antes de este script existir (as
previsões estão em resultados/ desde a Parte 3). Este arquivo registra como reproduzi-lo; a opção
--conferir mostra que ele usa as mesmas redes e entradas dos modelos salvos. Retreinar na GPU/CPU de
outra máquina pode dar números ligeiramente diferentes, porque o treino em TensorFlow não é
totalmente determinístico.
"""
import os
import sys
import pickle
import time

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
import numpy as np
import pandas as pd

from bus_bra_funcoes import (gerar_roi, criar_modelo_resnet50, criar_modelo_densenet121,
                             criar_modelo_resnet50_finetune, treinar_e_salvar)


def log(msg):
    print(msg, flush=True)


# ---------------- dados, folds e entradas ----------------
dados = pd.read_csv("resultados/dados.csv")                  # BUS-BRA com a coluna kFold oficial
y = dados["target_malignant"].values.astype(int)
assert (y == np.load("resultados/y.npy")).all()

X_img = np.load("resultados/x_3a.npy")                        # (1875, 256, 256, 1), em [0, 1]
X_mask = np.load("resultados/x_3b.npy")[..., None]            # (1875, 256, 256, 1), 0/1
X_roi = gerar_roi(X_img, X_mask)                              # entrada do 3e: imagem × máscara
log(f"dados: {len(dados)} imagens | benignas={int((y == 0).sum())} malignas={int((y == 1).sum())}")

MODELOS = {
    #  nome  entrada  função                          épocas  pesos de classe
    "3c": (X_img, criar_modelo_resnet50,          10, False),
    "3d": (X_img, criar_modelo_densenet121,       10, False),
    "3e": (X_roi, criar_modelo_resnet50_finetune, 20, True),
}


def conferir():
    """Sem treinar: arquitetura igual à das funções e previsões salvas reproduzidas pelos modelos salvos."""
    # O modelo é criado pela função deste script e recebe os pesos salvos (load_weights). Os pesos só
    # entram se a arquitetura for idêntica, e sem desserializar as camadas Lambda do arquivo.
    for nome, (X, fn, epocas, cw) in MODELOS.items():
        prev = pickle.load(open(f"resultados/{nome}_previsoes_10.pkl", "rb"))
        hist = pickle.load(open(f"resultados/{nome}_historicos_10.pkl", "rb"))
        assert len(hist[0]["loss"]) == epocas, (nome, len(hist[0]["loss"]))
        for fold in range(1, 6):
            salvo = fn()
            salvo.load_weights(f"resultados/modelo_{nome}_fold{fold}.keras")
            teste = dados.kFold.values == fold
            p = salvo.predict(X[teste], batch_size=32, verbose=0).ravel()
            dif = np.abs(p - np.asarray(prev[fold - 1][1]).ravel()).max()
            assert (prev[fold - 1][0] == y[teste]).all() and dif < 1e-4, (nome, fold, dif)
            log(f"  {nome} fold {fold}: arquitetura ok, previsões reproduzidas (dif. máx. {dif:.1e})")
        log(f"{nome}: {epocas} épocas, pesos de classe = {cw} -> OK")


if "--conferir" in sys.argv:
    conferir()
    sys.exit(0)

for nome, (X, fn, epocas, cw) in MODELOS.items():
    if os.path.exists(f"resultados/{nome}_previsoes_10.pkl"):
        log(f"{nome} já treinado — pulando (apague resultados/{nome}_previsoes_10.pkl para retreinar)")
        continue
    t = time.time()
    log(f">>> treinando {nome} ({epocas} épocas, 5 folds, pesos de classe = {cw})")
    treinar_e_salvar(X, nome, dados, y, epocas=epocas, modelo_fn=fn, usar_class_weight=cw, batch_size=32)
    log(f"<<< {nome} concluído em {(time.time() - t) / 60:.1f} min")

log("TREINO FINALIZADO")
