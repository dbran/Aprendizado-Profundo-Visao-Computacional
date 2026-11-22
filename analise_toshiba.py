"""Anotação 2 da professora: aparelho Toshiba e falsos positivos (modelo 3.a, BUS-BRA).

Fato de partida (item 6): o 3.a chama de maligno 38% dos benignos do Toshiba,
contra 16-20% nos aparelhos GE. O 3.f fica em 7-9% em todos.

Duas explicações possíveis -- o script testa as duas:

  A) CASOS MAIS DIFÍCEIS: os benignos do Toshiba são mais "suspeitos"
     (mais BI-RADS 4). Aí o erro seria da dificuldade, não do aparelho.
     Teste: comparar Toshiba x GE DENTRO do mesmo BI-RADS (padronização).

  B) ATALHO DO APARELHO: no BUS-BRA o Toshiba tem 49% de malignos, contra ~30%
     nos GE. Se o 3.a reconhece "cara de Toshiba", aprende "Toshiba -> maligno".
     Testes:
       B1) o 3.a consegue identificar o aparelho? (as 64 "pistas" da penúltima
           camada do 3.a bastam para separar Toshiba de GE?)
       B2) o excesso de falso positivo some quando apagamos a lesão? Se não some,
           a pista está FORA da lesão (usa as previsões da Pista 2).

Nenhum modelo é retreinado. Cada imagem usa o modelo do fold em que estava no teste.
O U-Systems (25 imagens) fica de fora das comparações: é pequeno demais.

Uso: .conda/bin/python analise_toshiba.py
"""
import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import fisher_exact
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score

os.makedirs("resultados/graficos", exist_ok=True)

d = pd.read_csv("resultados/item6_previsoes_por_imagem.csv")
d["aparelho"] = np.select([d.Device.str.startswith("Toshiba"), d.Device.str.startswith("GE")],
                          ["Toshiba", "GE"], "U-Systems")
# previsões da Pista 2 (mesma ordem de resultados/dados.csv)
pista2 = np.load("resultados/experimento_apagar_lesao_probs.npz")
assert (pd.read_csv("resultados/dados.csv").ID.values == d.ID.values).all()
for versao in ["original", "sem_lesao", "controle"]:
    d[f"fp_{versao}"] = (pista2[versao] >= 0.5).astype(int)

dg = d[d.aparelho != "U-Systems"]
benignos = dg[dg.target_malignant == 0]

# ---------------- 0) o ponto de partida ----------------
print("=== 0) Perfil de cada aparelho ===")
perfil = dg.groupby("aparelho").agg(
    imagens=("ID", "size"), pacientes=("Case", "nunique"),
    pct_malignos=("target_malignant", "mean"))
perfil["benignos BI-RADS 4+"] = benignos.groupby("aparelho").BIRADS.apply(lambda s: (s >= 4).mean())
perfil["FP 3a"] = benignos.groupby("aparelho").pred_3a.mean()
perfil["FP 3f"] = benignos.groupby("aparelho").pred_3f.mean()
print(perfil.round(2).to_string())

# ---------------- A) mesmo BI-RADS: a diferença continua? ----------------
print("\n=== A) Falso positivo dos benignos dentro de cada BI-RADS ===")
por_birads = (benignos.groupby(["BIRADS", "aparelho"])
              .agg(n=("ID", "size"), FP_3a=("pred_3a", "mean"), FP_3f=("pred_3f", "mean"))
              .unstack("aparelho"))
print(por_birads.round(2).to_string())

# padronização: quantos FP o Toshiba teria se errasse como o GE em cada BI-RADS?
taxa_ge = benignos[benignos.aparelho == "GE"].groupby("BIRADS").pred_3a.mean()
tosh = benignos[benignos.aparelho == "Toshiba"]
esperado = tosh.BIRADS.map(taxa_ge).sum()
observado = tosh.pred_3a.sum()
print(f"\nToshiba, 3a: FP observados = {observado} de {len(tosh)} ({observado/len(tosh):.0%})")
print(f"             FP esperados com a taxa do GE no mesmo BI-RADS = {esperado:.1f} ({esperado/len(tosh):.0%})")
print(f"             razão observado/esperado = {observado/esperado:.2f}")
fp_ge = benignos[benignos.aparelho == "GE"].pred_3a.mean()
diferenca_bruta = observado / len(tosh) - fp_ge          # 38% - 18%
diferenca_por_birads = esperado / len(tosh) - fp_ge      # 25% - 18%
print(f"  -> da diferença bruta ({diferenca_bruta:.0%}), {diferenca_por_birads / diferenca_bruta:.0%} "
      "se explica só pela mistura de BI-RADS; o resto fica com o aparelho")

for b in [3, 4]:
    sub = benignos[benignos.BIRADS == b]
    tab = pd.crosstab(sub.aparelho, sub.pred_3a).reindex(index=["Toshiba", "GE"], columns=[1, 0], fill_value=0)
    odds, p = fisher_exact(tab.values)
    print(f"  BI-RADS {b}: Fisher exato Toshiba x GE (3a)  OR = {odds:.2f}, p = {p:.3f}")

# ---------------- B1) o 3.a "sabe" qual é o aparelho? ----------------
print("\n=== B1) As 64 pistas internas do 3.a identificam o aparelho? ===")
import tensorflow as tf
from bus_bra_funcoes import criar_modelo

X = np.load("resultados/x_3a.npy", mmap_mode="r")
pistas = np.zeros((len(d), 64), dtype="float32")
for fold in range(1, 6):
    modelo = criar_modelo()
    modelo.load_weights(f"resultados/modelo_3a_fold{fold}.keras")
    # "corta" o modelo na penúltima camada: Dense(64), antes da decisão final
    extrator = tf.keras.Model(modelo.inputs, modelo.layers[-2].output)
    idx = np.where(d.kFold.values == fold)[0]
    pistas[idx] = extrator.predict(np.asarray(X[idx], dtype="float32"), batch_size=32, verbose=0)

mask = (d.aparelho != "U-Systems").values
eh_toshiba = (d.aparelho[mask] == "Toshiba").astype(int).values
detetive = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced"))
# GroupKFold por paciente: o detetive nunca vê a mesma paciente no treino e no teste
prob_toshiba = cross_val_predict(detetive, pistas[mask], eh_toshiba,
                                 groups=d.Case[mask].values, cv=GroupKFold(5),
                                 method="predict_proba")[:, 1]
auc_aparelho = roc_auc_score(eh_toshiba, prob_toshiba)
print(f"AUC para reconhecer Toshiba x GE a partir das pistas do 3a: {auc_aparelho:.3f}")

# e só entre os BENIGNOS (assim o detetive não pode usar 'maligno' como atalho para 'Toshiba')
mb = (d.target_malignant[mask] == 0).values
prob_tb = cross_val_predict(detetive, pistas[mask][mb], eh_toshiba[mb],
                            groups=d.Case[mask].values[mb], cv=GroupKFold(5),
                            method="predict_proba")[:, 1]
auc_aparelho_benignos = roc_auc_score(eh_toshiba[mb], prob_tb)
print(f"Só entre benignos: {auc_aparelho_benignos:.3f}")

# ---------------- B2) o excesso some quando apagamos a lesão? ----------------
print("\n=== B2) Falso positivo do 3a nos benignos, com e sem a lesão (Pista 2) ===")
b2 = benignos.groupby("aparelho")[["fp_original", "fp_sem_lesao", "fp_controle"]].mean()
print(b2.round(2).to_string())

# ---------------- tabela para o artigo ----------------
pd.DataFrame({
    "aparelho": ["Toshiba", "GE"],
    "benignos": [len(tosh), (benignos.aparelho == "GE").sum()],
    "benignos_birads4+": [perfil.loc[a, "benignos BI-RADS 4+"] for a in ["Toshiba", "GE"]],
    "FP_3a": [perfil.loc[a, "FP 3a"] for a in ["Toshiba", "GE"]],
    "FP_3a_esperado_mesmo_birads": [esperado / len(tosh), np.nan],
    "FP_3a_sem_lesao": [b2.loc[a, "fp_sem_lesao"] for a in ["Toshiba", "GE"]],
    "FP_3f": [perfil.loc[a, "FP 3f"] for a in ["Toshiba", "GE"]],
}).to_csv("resultados/analise_toshiba.csv", index=False)

# ---------------- figura ----------------
fig, ax = plt.subplots(1, 2, figsize=(12, 4.5), gridspec_kw={"width_ratios": [1.3, 1]})

# (a) FP por BI-RADS, Toshiba x GE, 3a e 3f
birads_plot = [2, 3, 4]
x = np.arange(len(birads_plot))
for desloc, ap, cor in [(-0.2, "GE", "#a3adb8"), (0.2, "Toshiba", "#d6542a")]:
    sub = benignos[benignos.aparelho == ap]
    fp = [sub[sub.BIRADS == b].pred_3a.mean() for b in birads_plot]
    n = [(sub.BIRADS == b).sum() for b in birads_plot]
    ax[0].bar(x + desloc, fp, width=0.38, color=cor, label=f"{ap} (3a)")
    for xi, f, ni in zip(x + desloc, fp, n):
        ax[0].text(xi, f + 0.01, f"{f:.0%}\nn={ni}", ha="center", fontsize=8)
    fp3f = [sub[sub.BIRADS == b].pred_3f.mean() for b in birads_plot]
    ax[0].scatter(x + desloc, fp3f, marker="_", s=300, color="#222", zorder=3,
                  label="3f (mesmo aparelho)" if ap == "GE" else None)
ax[0].set_xticks(x, [f"BI-RADS {b}" for b in birads_plot])
ax[0].set_ylabel("benignos chamados de malignos")
ax[0].set_ylim(0, 0.65)
ax[0].set_title("(a) Mesmo BI-RADS, Toshiba ainda erra mais (3a)", loc="left", fontsize=11)
ax[0].legend(frameon=False, fontsize=8, loc="upper left")

# (b) o 3a separa os aparelhos pelas suas pistas internas
for ap, cor in [("GE", "#a3adb8"), ("Toshiba", "#d6542a")]:
    ax[1].hist(prob_toshiba[eh_toshiba == (ap == "Toshiba")], bins=25, range=(0, 1),
               density=True, alpha=0.7, color=cor, label=ap)
ax[1].set_xlabel("P(Toshiba) estimada a partir das 64 pistas do 3a")
ax[1].set_yticks([])
ax[1].set_title(f"(b) O 3a reconhece o aparelho (AUC {auc_aparelho:.2f})".replace(".", ","),
                loc="left", fontsize=11)
ax[1].legend(frameon=False, fontsize=9)
for a in ax:
    for lado in ["top", "right"]:
        a.spines[lado].set_visible(False)
fig.tight_layout()
fig.savefig("resultados/graficos/analise_toshiba.png", dpi=150)
print("\nfigura: resultados/graficos/analise_toshiba.png | tabela: resultados/analise_toshiba.csv")
