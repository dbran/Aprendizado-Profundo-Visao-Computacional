"""IC 95% pareado da Pista 3 (forma ou textura, modelo 3f) no BUS-BRA, por PACIENTE.

O experimento_3f_forma_textura_breast.py calculou o bootstrap sorteando IMAGENS nos dois bancos.
No Breast isso está certo (uma lesão por paciente). No BUS-BRA, 811 pacientes têm duas vistas da
mesma lesão, e o resto do artigo sorteia PACIENTES (as duas vistas entram ou saem juntas). Este
script refaz só o BUS-BRA desse jeito, com 2000 reamostragens e semente 42, como
scripts/ic_paciente_e_stacking.py e scripts/ic_pista2_busbra.py.

Não roda modelo: usa resultados/experimento_3f_forma_textura_probs.npz.
Saída: resultados/experimento_3f_forma_textura_ic_paciente.csv (mesmas colunas do _ic.csv)
Uso: .conda/bin/python scripts/ic_pista3_busbra.py
"""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

B, SEED = 2000, 42
NOMES = ["original", "sem_textura", "sem_contexto", "so_forma"]
dados = pd.read_csv("resultados/dados.csv")
y = np.load("resultados/y.npy")
probs = np.load("resultados/experimento_3f_forma_textura_probs.npz")
paciente = dados["Case"].values
assert len(paciente) == len(y) == len(probs["original"])

pacientes = np.unique(paciente)
pos = {p: np.where(paciente == p)[0] for p in pacientes}
rng = np.random.default_rng(SEED)
amostras = [np.concatenate([pos[p] for p in rng.choice(pacientes, len(pacientes))]) for _ in range(B)]
aucs = {v: np.array([roc_auc_score(y[i], probs[v][i]) for i in amostras]) for v in NOMES}

linhas = []
for v in NOMES:
    dif = aucs[v] - aucs["original"]
    linhas.append({
        "versao": v, "AUC": roc_auc_score(y, probs[v]),
        "AUC_ic_inf": np.percentile(aucs[v], 2.5), "AUC_ic_sup": np.percentile(aucs[v], 97.5),
        "dif_vs_original": roc_auc_score(y, probs[v]) - roc_auc_score(y, probs["original"]),
        "dif_ic_inf": np.percentile(dif, 2.5), "dif_ic_sup": np.percentile(dif, 97.5),
        "decisoes_que_mudaram": ((probs[v] >= 0.5) != (probs["original"] >= 0.5)).mean(),
        "banco": "BUS-BRA (validação cruzada, bootstrap por paciente)",
    })
tab = pd.DataFrame(linhas)
tab.to_csv("resultados/experimento_3f_forma_textura_ic_paciente.csv", index=False)
print(tab.round(3).to_string(index=False))
