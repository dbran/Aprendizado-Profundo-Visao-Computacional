"""IC 95% pareado da Pista 2 (apagar a lesão, modelo 3a) no BUS-BRA, por paciente.

O experimento original (experimento_apagar_lesao.py) só deu média ± DP dos folds no BUS-BRA.
No Breast já havia IC pareado (experimento_apagar_lesao_breast_diferencas.csv). Este script
completa o BUS-BRA com o mesmo método do resto do artigo: AUC agrupada (previsões fora do fold
reunidas) e bootstrap por PACIENTE (as duas vistas entram ou saem juntas), 2000 reamostragens,
semente 42, sempre com as mesmas imagens nas duas versões comparadas (pareado).

Não roda modelo: usa resultados/experimento_apagar_lesao_probs.npz.
Saída: resultados/experimento_apagar_lesao_ic_pareado.csv
Uso: .conda/bin/python scripts/ic_pista2_busbra.py
"""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

B, SEED = 2000, 42
dados = pd.read_csv("resultados/dados.csv")
y = np.load("resultados/y.npy")
probs = np.load("resultados/experimento_apagar_lesao_probs.npz")
paciente = dados["Case"].values
assert len(paciente) == len(y) == len(probs["original"])

pacientes = np.unique(paciente)
pos = {p: np.where(paciente == p)[0] for p in pacientes}
rng = np.random.default_rng(SEED)
amostras = [np.concatenate([pos[p] for p in rng.choice(pacientes, len(pacientes))]) for _ in range(B)]

versoes = ["original", "sem_lesao", "controle", "so_lesao"]
auc_boot = {v: np.array([roc_auc_score(y[i], probs[v][i]) for i in amostras]) for v in versoes}

linhas = []
for v in versoes:
    lo, hi = np.percentile(auc_boot[v], [2.5, 97.5])
    linhas.append({"comparacao": v, "AUC_ou_diferenca": roc_auc_score(y, probs[v]), "ic_inf": lo, "ic_sup": hi})
for a, b, leitura in [("original", "sem_lesao", "quanto se perde ao apagar a lesão"),
                      ("original", "controle", "quanto se perde ao apagar outro lugar"),
                      ("controle", "sem_lesao", "apagar a lesão pesa mais que apagar outro lugar?")]:
    d = auc_boot[a] - auc_boot[b]
    lo, hi = np.percentile(d, [2.5, 97.5])
    linhas.append({"comparacao": f"{a} - {b}", "AUC_ou_diferenca": roc_auc_score(y, probs[a]) - roc_auc_score(y, probs[b]),
                   "ic_inf": lo, "ic_sup": hi, "leitura": leitura})
tab = pd.DataFrame(linhas)
tab.to_csv("resultados/experimento_apagar_lesao_ic_pareado.csv", index=False)
print(tab.round(3).to_string(index=False))
