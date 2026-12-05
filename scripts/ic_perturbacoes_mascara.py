"""IC 95% pareado das mudanças de AUC e sensibilidade nas perturbações da máscara (modelo 3f).

Usa as probabilidades salvas por experimento_mascara_3f.py (resultados/experimento_mascara_3f_probs.npz).
Só numpy + pandas (+ openpyxl para a planilha do Breast-Lesions-USG). Nada é retreinado nem reclassificado.

BUS-BRA: bootstrap por PACIENTE (as duas imagens de uma paciente entram ou saem juntas).
Breast-Lesions-USG: uma lesão por paciente -> bootstrap simples.
Em cada reamostragem, a versão alterada e a original são avaliadas nas MESMAS imagens (pareado).

Saída: resultados/experimento_mascara_3f_ic_pareado.csv
"""
import numpy as np
import pandas as pd

B, SEED = 2000, 42
rng = np.random.default_rng(SEED)
NOMES = ["erosao_10", "dilatacao_10", "erosao_20", "dilatacao_20", "elipse", "retangulo"]


def rankdata(x):
    x = np.asarray(x, dtype=float)
    ordem = np.argsort(x, kind="mergesort")
    inv = np.empty(len(x), dtype=int); inv[ordem] = np.arange(len(x))
    xs = x[ordem]
    novo = np.r_[True, xs[1:] != xs[:-1]]
    denso = novo.cumsum()[inv]
    limites = np.r_[np.nonzero(novo)[0], len(novo)]
    return 0.5 * (limites[denso] + limites[denso - 1] + 1)


def auc(y, p):
    n1 = (y == 1).sum(); n0 = (y == 0).sum()
    r = rankdata(p)
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def sens(y, p):
    return ((p >= 0.5) & (y == 1)).sum() / (y == 1).sum()


def esp(y, p):
    return ((p < 0.5) & (y == 0)).sum() / (y == 0).sum()


def amostras(grupos):
    """Gera B vetores de índices, reamostrando grupos (pacientes) com reposição."""
    ordem = np.argsort(grupos, kind="mergesort")
    _, inicio, tamanho = np.unique(grupos[ordem], return_index=True, return_counts=True)
    G = len(inicio)
    for _ in range(B):
        s = rng.integers(0, G, size=G)
        n = tamanho[s]
        desloc = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
        yield ordem[np.repeat(inicio[s], n) + desloc]


def analisar(banco, y, probs, grupos):
    p0 = probs["original"]
    idxs = list(amostras(grupos))
    linhas = []
    for nome in NOMES:
        p1 = probs[nome]
        d_auc = np.array([auc(y[i], p1[i]) - auc(y[i], p0[i]) for i in idxs])
        d_sen = np.array([sens(y[i], p1[i]) - sens(y[i], p0[i]) for i in idxs])
        d_esp = np.array([esp(y[i], p1[i]) - esp(y[i], p0[i]) for i in idxs])
        lin = {"banco": banco, "versao": nome}
        for rot, d, f in [("AUC", d_auc, auc), ("sens", d_sen, sens), ("esp", d_esp, esp)]:
            lo, hi = np.percentile(d, [2.5, 97.5])
            lin[f"d_{rot}"] = f(y, p1) - f(y, p0)
            lin[f"d_{rot}_IC"] = f"{lo:+.3f} a {hi:+.3f}"
            lin[f"d_{rot}_inclui_zero"] = bool(lo <= 0 <= hi)
        linhas.append(lin)
    return linhas


npz = np.load("resultados/experimento_mascara_3f_probs.npz")

dados = pd.read_csv("resultados/dados.csv")
y = dados["target_malignant"].values
linhas = analisar("BUS-BRA", y, {n: npz[f"busbra_{n}"] for n in ["original"] + NOMES}, dados["Case"].values)

breast = pd.read_excel("data/Breast-Lesion/BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx")
breast = breast[breast["BIRADS"].astype(str).str.strip() != "1"].reset_index(drop=True)
yb = (breast["Classification"].astype(str).str.lower() == "malignant").astype(int).values
linhas += analisar("Breast-Lesions-USG", yb, {n: npz[f"breast_{n}"] for n in ["original"] + NOMES},
                   np.arange(len(yb)))

df = pd.DataFrame(linhas)
df.to_csv("resultados/experimento_mascara_3f_ic_pareado.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 20)
print(df.round(3).to_string(index=False))
