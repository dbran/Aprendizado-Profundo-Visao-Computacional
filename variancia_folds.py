"""Anotação 1 da professora: mostrar a variância entre os folds.

"Média ± DP" esconde duas coisas que a professora quer ver:
  1) o valor de CADA fold (com 5 folds, um fold ruim muda muito a média);
  2) se a variação é do MODELO ou dos DADOS: se o mesmo fold é difícil para
     todos os modelos (e até para o BI-RADS do especialista), a dificuldade
     está nas imagens daquele fold, não no treino.

O script usa as previsões já salvas (nenhum modelo é retreinado) e gera:
  - resultados/variancia_folds.csv          -> métricas de cada modelo em cada fold
  - resultados/variancia_folds_resumo.csv   -> média, DP, mínimo, máximo e amplitude
  - resultados/graficos/variancia_folds.png -> AUC e sensibilidade, um ponto por fold

Uso: .conda/bin/python variancia_folds.py
"""
import pickle
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score

from bus_bra_funcoes import calcular_metricas_por_fold

ARQUIVOS = {
    "3a": "3a_previsoes.pkl", "3b": "3b_previsoes.pkl",
    "3c": "3c_previsoes_10.pkl", "3d": "3d_previsoes_10.pkl",
    "3e": "3e_previsoes_10.pkl", "3f": "3f_previsoes_10.pkl", "3g": "3g_previsoes_10.pkl",
}
METRICAS = {"auc": "AUC", "sensitivity": "Sensibilidade",
            "specificity": "Especificidade", "accuracy": "Acurácia"}

# ---------------- métricas de cada fold, para cada modelo ----------------
tabelas = []
for modelo, arq in ARQUIVOS.items():
    previsoes = pickle.load(open(f"resultados/{arq}", "rb"))   # lista de 5 (y, prob)
    t = calcular_metricas_por_fold(previsoes)                  # a mesma função dos slides
    t.insert(0, "modelo", modelo)
    tabelas.append(t)

# referência: o BI-RADS do especialista, usado como escore (sem modelo nenhum)
d = pd.read_csv("resultados/item6_previsoes_por_imagem.csv")
birads = pd.DataFrame([{
    "modelo": "BI-RADS", "fold": f,
    "auc": roc_auc_score(g.target_malignant, g.BIRADS),
    "sensitivity": (g.BIRADS[g.target_malignant == 1] > 3).mean(),
    "specificity": (g.BIRADS[g.target_malignant == 0] <= 3).mean(),
    "accuracy": ((g.BIRADS > 3).astype(int) == g.target_malignant).mean(),
} for f, g in d.groupby("kFold")])
tabelas.append(birads)

por_fold = pd.concat(tabelas, ignore_index=True)[["modelo", "fold", *METRICAS]]
por_fold.to_csv("resultados/variancia_folds.csv", index=False)

# ---------------- resumo: média, DP, mínimo, máximo, amplitude ----------------
resumo = (por_fold.melt(id_vars=["modelo", "fold"], var_name="metrica", value_name="valor")
          .groupby(["metrica", "modelo"], sort=False).valor
          .agg(media="mean", dp="std", minimo="min", maximo="max"))   # std do pandas = n-1
resumo["amplitude"] = resumo.maximo - resumo.minimo
resumo.round(3).to_csv("resultados/variancia_folds_resumo.csv")

ordem = list(ARQUIVOS) + ["BI-RADS"]
for chave, nome in METRICAS.items():
    largo = por_fold.pivot(index="modelo", columns="fold", values=chave).loc[ordem]
    largo.columns = [f"fold {c}" for c in largo.columns]
    r = resumo.loc[chave].loc[ordem]
    largo["média ± DP"] = [f"{m:.3f} ± {s:.3f}" for m, s in r[["media", "dp"]].values]
    largo["amplitude"] = r.amplitude.round(3)
    print(f"\n=== {nome} por fold ===")
    print(largo.round(3).to_string())

# ---------------- o fold difícil é o mesmo para todos? ----------------
auc = por_fold.pivot(index="modelo", columns="fold", values="auc").loc[ordem]
posicao = auc.rank(axis=1, ascending=False)        # 1 = melhor fold daquele modelo
print("\n=== Posição de cada fold (1 = melhor AUC, 5 = pior) ===")
print(posicao.astype(int).to_string())
print("\nPosição média do fold (todos os modelos):", posicao.loc[list(ARQUIVOS)].mean().round(1).to_dict())
corr = auc.loc[list(ARQUIVOS)].T.corrwith(auc.loc["BI-RADS"], method="spearman")
print("Correlação (Spearman) entre a AUC por fold de cada modelo e a do BI-RADS:")
print(corr.round(2).to_string())

# ---------------- figura ----------------
cores = {1: "#2a78d6", 2: "#1b9e77", 3: "#d6542a", 4: "#7b57c6", 5: "#c49a00"}
fig, ax = plt.subplots(1, 2, figsize=(13, 4.6), sharex=True)
x = np.arange(len(ordem))
for a, chave in zip(ax, ["auc", "sensitivity"]):
    tab = por_fold.pivot(index="modelo", columns="fold", values=chave).loc[ordem]
    r = resumo.loc[chave].loc[ordem]
    # faixa mínimo–máximo e média
    a.vlines(x, r.minimo, r.maximo, color="#ccc", lw=6, zorder=1)
    a.scatter(x, r.media, marker="_", s=400, color="#222", zorder=3, label="média")
    # um ponto por fold, com cor fixa por fold (para ver se o mesmo fold é sempre o pior)
    for f in range(1, 6):
        a.scatter(x + (f - 3) * 0.07, tab[f], s=22, color=cores[f], zorder=2, label=f"fold {f}")
    a.set_xticks(x, ordem)
    a.axvline(len(ARQUIVOS) - 0.5, color="#bbb", lw=0.8, ls=":")
    a.set_title(f"{METRICAS[chave]}: cada ponto é um fold", loc="left", fontsize=11)
    for lado in ["top", "right"]:
        a.spines[lado].set_visible(False)
ax[0].set_ylim(0.6, 1.0)
ax[1].set_ylim(0, 1.0)
ax[0].legend(frameon=False, fontsize=8, ncol=2, loc="lower left")
fig.suptitle("Variação entre os 5 folds do BUS-BRA (barra cinza = do pior ao melhor fold)",
             x=0.01, ha="left", fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig("resultados/graficos/variancia_folds.png", dpi=150)
print("\nfigura: resultados/graficos/variancia_folds.png")
