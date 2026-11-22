import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import pickle
from sklearn.metrics import roc_auc_score
from bus_bra_funcoes import plotar_historico , criar_modelo_imagem_birads , calcular_metricas_por_fold, matriz_confusao_global, plotar_roc
from bus_bra_funcoes import  criar_modelo_multimodal_3canais, gerar_roi_breast, codificar_birads 
breast = pd.read_excel("data/Breast-Lesion/BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx")
# colunas : CaseID
# Image_filename              ; Mask_tumor_filename   ; Mask_other_filename  ; Pixel_size     ; Age ;  
# Tissue_composition          ; Signs                 ; Symptoms             ; Shape          ; Margin ; 
# Echogenicity                ; Posterior_features    ; Halo                 ; Calcifications ; Skin_thickening ; 
# Interpretation              ; BIRADS                ; Verification         ; Diagnosis      ; Classification .
import os as cm
# configura para mostrar todo o resultado
pd.set_option("display.max_rows", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", None)      # não quebra a linha em colunas
pd.set_option("display.max_colwidth", None)  # não corta o texto das células
# BIRADS
# 4c    49
# 4b    46
# 5     46
# 4a    44
# 3     37
# 2     30
# 1      4
#print(breast["BIRADS"].dtype) #object
# Extract BIRADS, Interpretation, and Diagnosis columns from the breast dataframe
selected_columns = breast[breast["BIRADS"].isin(["4a", "4b", "4c"])][["BIRADS", "Interpretation", "Diagnosis", "Classification"]]

#print(selected_columns)
sel = breast[breast["BIRADS"].isin(["4a", "4b", "4c"])]

tabela = pd.crosstab(sel["BIRADS"], sel["Classification"]).loc[["4a", "4b", "4c"]]
#print(tabela)
# Classification  benign  malignant
# BIRADS                           
# 4a                  43          1
# 4b                  30         16
# 4c                   8         41
# remover do breast os 4 casos normal where BIRADS == 1
breast = breast[breast["BIRADS"].astype(str).str.strip() != "1"]
#print(breast.shape[0])  
breast["birads_modelo"] = breast["BIRADS"].astype(str).str.strip()
breast["birads_modelo"] = breast["birads_modelo"].str[0]
# apos converter para string a coluna BIRADS, pega o primeiro caracter de cada string 
# Resultado : 2,3,4,5
breast["birads_modelo"] = breast["birads_modelo"].astype(int)
#print("birads_modelo:", breast["birads_modelo"].unique())
#print(pd.crosstab(breast["BIRADS"], breast["birads_modelo"]))
# gera os ROI
if cm.path.exists("resultados/x_breast_roi.npy"):
    X_breast = np.load("resultados/x_breast_roi.npy")
else:
    X_breast = gerar_roi_breast(breast, "data/Breast-Lesion/Images")
    np.save("resultados/x_breast_roi.npy", X_breast)
    print(f"X_breast gerado: {X_breast.shape}")
#print(X_breast.shape)
#print(X_breast.min(), X_breast.max()) # 0.0 1.0 (correto!!)
# Posição	Valor	Significado
# 1º	    252	    todas as imagens
# 2º	    224	    altura
# 3º	    224	    largura
# 4º	    3	    os 3 canais: [ROI em cinza, ROI × máscara, máscara]
y_breast = (breast["Classification"].str.lower() == "malignant").astype(int).values

tabela_birads = pd.DataFrame({"dataset":"breast", "BIRADS": breast['birads_modelo'] })
X_bir_breast = codificar_birads(tabela_birads)
#print(X_bir_breast.shape)
#print(X_bir_breast.sum(axis=0))
# Coluna	BI-RADS	Quantidade	
# 1ª	    2	    30	
# 2ª	    3	    37	
# 3ª	    4	    139 (44 + 46 + 49)	
# 4ª	    5	    46	
#print(y_breast.shape, y_breast.sum())
# print(y_breast.min(), y_breast.max())
# Entrada	        Variável	    Shape
# Imagens           (ROI)	        X_breast	(252, 224, 224, 3)
# BI-RADS	        X_bir_breast	(252, 4)
# y-min              0.0
# y-max              1.0
# Resposta  certa	y_breast	    (252,), 98 malignas
## Testar o breast com o 3f - predict()
if cm.path.exists("resultados/probs_breast_3f.npy"):
    probs_breast_3f = np.load("resultados/probs_breast_3f.npy")
    print(f"probs 3f carregadas do disco: {probs_breast_3f.shape}")
else:
    probs_breast_3f = []  
    for fold_num in range(1, 6):
        print(f"=== Fold 3f {fold_num} ===")        
        modelo_breast = criar_modelo_multimodal_3canais()
        modelo_breast.load_weights(f"resultados/modelo_3f_fold{fold_num}.keras")          
        prob = modelo_breast.predict(X_breast)
        probs_breast_3f.append(prob)
    print(len(probs_breast_3f))
    np.save("resultados/probs_breast_3f.npy", probs_breast_3f)
    print("probs 3f geradas e salvas")
# print(probs_breast_3f[0].shape)
# 5: 5 previsões guardadas, uma por fold. 
# (252, 1): cada previsão tem 252 probabilidades, uma por lesão. 
# (5, 252, 1)
#  ↑   ↑   ↑
#  │   │   └─ axis=2 → 1 probabilidade
#  │   └───── axis=1 → 252 lesões
#  └───────── axis=0 → 5 folds
prob_media_3f = np.mean(probs_breast_3f, axis=0)
print(prob_media_3f.shape) # (252, 1)
## Testar o breast com o 3g - predict()
if cm.path.exists("resultados/probs_breast_3g.npy"):
    probs_breast_3g = np.load("resultados/probs_breast_3g.npy")
    print(f"probs 3g carregadas do disco: {probs_breast_3g.shape}")
else:
    probs_breast_3g = []  
    for fold_num in range(1, 6):
        print(f"=== Fold 3g {fold_num} ===")        
        modelo_breast_g = criar_modelo_imagem_birads()
        modelo_breast_g.load_weights(f"resultados/modelo_3g_fold{fold_num}.keras")          
        prob_g = modelo_breast_g.predict([X_breast, X_bir_breast]) # as duas entradas: imagem e BIRADS
        probs_breast_3g.append(prob_g)
    np.save("resultados/probs_breast_3g.npy", probs_breast_3g)
    print("probs 3g geradas e salvas")
    print(len(probs_breast_3g))
    print(probs_breast_3g[0].shape)             #(252, 1)        # conferência do formato
prob_media_3g = np.mean(probs_breast_3g, axis=0)   # média dos 5 folds
print(prob_media_3g.shape) #(252, 1)
#calculo das metricas por fold
metricas_3f = calcular_metricas_por_fold([(y_breast, prob_media_3f)])
print(metricas_3f)
metricas_3g = calcular_metricas_por_fold([(y_breast, prob_media_3g)])
print(metricas_3g)
# MODELO        Acurácia	Sensibilidade	Especificidade	Precisão	F1	    AUC
# 3f no Breast	0,754	    0,857	        0,688	        0,636	    0,730	0,867
# 3g no Breast	0,758	    0,847	        0,701	        0,643	    0,731	0,862
# matriz de confusao
fig, axes = plt.subplots(1, 2, figsize=(10, 4))    # 1 linha, 2 quadros
matriz_confusao_global([(y_breast, prob_media_3f)], "3f - Breast", axes[0])
matriz_confusao_global([(y_breast, prob_media_3g)], "3g - Breast", axes[1])
plt.tight_layout()
plt.savefig("resultados/graficos/matriz_breast_3f_3g.png", dpi=150)
# curva roc
plotar_roc([(y_breast, prob_media_3f), (y_breast, prob_media_3g)],  "Breast (teste externo)")
plt.legend([f"3f (AUC = {metricas_3f['auc'][0]:.3f})",
            f"3g (AUC = {metricas_3g['auc'][0]:.3f})"])
plt.savefig("resultados/graficos/curva_roc_3f_3g.png", dpi=150)
# curvas de aprendizado
historicos_3f = pickle.load(open("resultados/3f_historicos_10.pkl", "rb"))
plotar_historico(historicos_3f, "3f")
plt.savefig("resultados/graficos/historico_3f.png", dpi=150, bbox_inches="tight")
historicos_3g = pickle.load(open("resultados/3g_historicos_10.pkl", "rb"))
plotar_historico(historicos_3g, "3g")
plt.savefig("resultados/graficos/historico_3g.png", dpi=150, bbox_inches="tight")

print(max(historicos_3f[2]["val_loss"])) #0.644102931022644
print(min(historicos_3f[2]["val_accuracy"][5:])) #0.8273972868919373
print(max(historicos_3g[2]["val_loss"])) #0.5333821773529053
print(min(historicos_3g[2]["val_accuracy"][5:])) #0.8082191944122314
"""
BI-RADS (benignos)	Quantos	Falso positivo 3f	Falso positivo 3g
2	                    30	    13%	                17%
3	                    37	    19%	                14%
4a	                    43	    26%	                23%
4b	                    30	    53%	                53%
4c	                    8	    75%	                75%
5	                    6	    67%	                67%

Resultado: 

No Breast, cerca de 56% dos benignos são BI-RADS 4 ou 5, ou seja, lesões benignas com aparência suspeita, 
contra cerca de 22% no BUS-BRA. Por isso o modelo errou mais os benignos (falsos positivos) e a especificidade caiu.”
Mesmo nos benignos de baixo risco (BI-RADS 2 e 3) houve 13% a 19% de falsos positivos,
 o que sugere também um efeito da mudança de hospital e de aparelho.”


Curvas de aprendizado (modelos 3f e 3g). 
Nos dois modelos, a partir da época 5 a 8 a validação deixa de acompanhar o treino: 
a acurácia de validação para de subir e se estabiliza (entre aproximadamente 0,82 e 0,92), 
enquanto a de treino continua melhorando até a época 20. O mesmo aparece na perda, onde a perda de treino segue caindo e a de 
validação se estabiliza ou volta a subir, o que indica o início de overfitting. 
O fold 5 foi o de melhor desempenho: a validação se manteve estável desde a primeira época e a perda melhorou ao longo do treino. 
Já o fold 3 foi o pior nos dois modelos, com a menor acurácia de validação (cerca de 0,82) e uma perda de validação que sobe de 
aproximadamente 0,45 para 0,55. Essa diferença entre os folds parece estar mais ligada à dificuldade dos casos de cada partição
do que ao modelo em si. A validação estável desde as primeiras épocas é explicada pelo transfer learning: 
a ResNet50 já vem pré-treinada no ImageNet e, por isso, aprende rápido. Em alguns folds a validação chegou a ficar acima do treino,
o que é esperado, pois o aumento de dados (rotação, espelhamento e zoom) é aplicado só nas imagens de treino, tornando-as mais difíceis.
As curvas do 3f e do 3g são muito parecidas, mostrando que acrescentar o BI-RADS não mudou de forma relevante o aprendizado, 
o que combina com o resultado no teste externo (AUC 0,867 no 3f e 0,862 no 3g). Como melhoria, o early stopping, 
que guarda o modelo da época com menor perda de validação, evitaria usar pesos já com overfitting e reduziria o tempo de treino.

MIN E MAX
3g - fold 3	                             O seu resultado	    A minha tabela
Loss de validação	                     0,533	                0,533 (final) 
Menor acurácia de validação (época ≥ 5)	0,808	                0,808 

 ***
 no 3g, o max() acertou o pico da subida, e no 3f não. 
Por quê? No 3g, a loss da época 0 (0,501) é mais baixa que a do final (0,533). 
Então o maior valor de todos é mesmo o do final. No 3f, a época 0 começava mais alta (0,644) que o final, e o max() pegou o começo.
Ou seja, o max() acertou aqui por sorte, e não porque mede a coisa certa. É por isso que vale usar o mínimo e o valor final,
 que funcionam nos dois casos.

Comparação completa: modelos 3f e 3g
1. Desempenho: validação cruzada (BUS-BRA) X teste externo (Breast)
Métrica	        3f BUS-BRA	3f Breast	 3g BUS-BRA	3g Breast
Acurácia	    0,871	    0,754	     0,875	    0,758
Sensibilidade	0,774	    0,857 ⬆     0,797	   0,847 ⬆ 
Especificidade	0,918	    0,688 ⬇	    0,912	   0,701 ⬇
Precisão	    0,819	    0,636	    0,812	    0,643
F1	            0,796	    0,730	    0,805	    0,731
AUC	            0,922	    0,867	    0,923	    0,862

Leitura:  A  AUC cai cerca de 0,06 fora do BUS-BRA.
          A sensibilidade sobe e a especificidade cai: no Breast, o modelo chama mais lesões de malignas.

2. Matriz de confusão no Breast (252 lesões: 154 benignas e 98 malignas)
	        Benigno correto (VN)	Benigno → maligno (FP)	Maligno perdido (FN)	Maligno correto (VP)
3f	        106	                    48	                    14	                    84
3g	        108	                    46	                    15	                    83  

Leitura: o erro principal são os benignos chamados de malignos, cerca de 3 vezes mais que os malignos perdidos.

3. Onde estão os erros, por BI-RADS

a) Benignos chamados de malignos (falsos positivos)

BI-RADS	n	FP 3f	FP 3g
2	    30	13%	    17%
3	    37	19%	    14%
4a	    43	26%	    23%
4b	    30	53%	    53%
4c	    8	75%	    75%
5	    6	67%	    67%

b) Malignos detectados (sensibilidade)

BI-RADS	    n	Sens. 3f	Sens. 3g
4a	        1	0%	        0%
4b	        16	62%	        62%
4c	        41	88%	        88%
5	        40	95%	        92%

Leitura: o modelo acompanha a suspeita do radiologista. Ele erra os benignos com BI-RADS alto, que parecem malignos, e perde os malignos com BI-RADS mais baixo, que parecem benignos. O 4b é a zona mais difícil dos dois lados: metade dos benignos vira falso positivo e cerca de 40% dos malignos são perdidos.

4. Composição dos bancos (por que o Breast é mais difícil)
	Benignos com BI-RADS ≥ 4
BUS-BRA (treino)	284 de 1268, cerca de 22%
Breast (teste)	    87 de 154, cerca de 56%

5. Curvas de aprendizado (fold 3, o pior, e faixa de validação)
	Loss de validação do fold 3: mínimo →   final	Acurácia de validação, época ≥ 5 (pior → melhor fold)
3f	0,448 (época 5) → 0,551	               	0,827 (fold 3) → 0,912 (fold 5)
3g	0,441 (época 6) → 0,533          	    0,808 (fold 3) → 0,936 (fold 5)

Conclusões
Generalização: 
os dois modelos funcionam fora do BUS-BRA (AUC de cerca de 0,86), com uma perda moderada em relação à validação cruzada 
(cerca de 0,92).A queda de especificidade se explica sobretudo pela composição do Breast, que tem 56% de benignos de aparência suspeita 
contra 22% no BUS-BRA. 
Um efeito de mudança de domínio (hospital, aparelho, protocolo) é sugerido pelos falsos positivos em BI-RADS 2 e 3,
mas não pode ser isolado: o Breast não informa o equipamento, e muitas condições mudam ao mesmo tempo.
A hipótese de que o 3g erraria mais nos 4a por receber o BI-RADS não se confirmou. Ele erra igual ou menos que o 3f.
O BI-RADS quase não acrescenta nada: o 3f e o 3g são praticamente iguais nas métricas, nas curvas ROC e nas curvas de aprendizado.
O modelo reproduz a dificuldade do radiologista: os erros se concentram onde o BI-RADS é ambíguo, principalmente no 4b.
Overfitting a partir da época 5 a 8 em todos os folds, mais forte no fold 3. O early stopping é a melhoria sugerida. 
"""
# group by -groupby dos erros por BI-RADS (3a e 3b)
# Passo 1: decisão do modelo (≥ 0,5 = maligno), como colunas novas -
breast["y_real"]  = y_breast
breast["pred_3f"] = (prob_media_3f.ravel() >= 0.5).astype(int)
breast["pred_3g"] = (prob_media_3g.ravel() >= 0.5).astype(int)

# Passo 2: só os benignos
benignos = breast[breast["y_real"] == 0].copy()     
# Passo 3: taxa de falsos positivos por BI-RADS
#print(pd.Series(prob_media_3f.ravel()).describe())
# count    252.000000
# mean       0.516140
# std        0.389356
# min        0.000890
# 25%        0.090838
# 50%        0.536183
# 75%        0.931859
# max        0.998418
tabela_fp = benignos.groupby("BIRADS")[["pred_3f", "pred_3g"]].mean()
print(tabela_fp.loc[[2, 3, "4a", "4b", "4c", 5]])
# BI-RADS	3f	    3g	    No comparacao_item7.md
# 2	        0,13	0,17	13% / 17% 
# 3	        0,19	0,14	19% / 14% 
# 4a	    0,26	0,23	26% / 23% 
# 4b	    0,53	0,53	53% / 53% 
# 4c	    0,75	0,75	75% / 75% 
# 5	        0,67	0,67	67% / 67% 
#  AGORA ACHAR OS MALIGNOS
# Passo 5: só os malignos
malignos = breast[breast["y_real"] == 1].copy() 
# Passo 6: taxa de  de acerto de malignos por BI-RADS
tabela_fn = malignos.groupby("BIRADS")[["pred_3f", "pred_3g"]].mean()
print(tabela_fn)
#BI-RADS	n	3f	    3g	    No comparacao_item7.md
# 4a	    1	0,00	0,00	0% 
# 4b	    16	0,625	0,625	62% 
# 4c	    41	0,878	0,878	88% 
# 5	        40	0,950	0,925	95% / 92% 
# Calculo AUC BIRADS 

auc_birads_breast = roc_auc_score(y_breast, breast["birads_modelo"])
print("Breast – só BI-RADS (sem subcategoria):", auc_birads_breast)

ordem_birads = {2: 2, 3: 3, "4a": 4.1, "4b": 4.2, "4c": 4.3, 5: 5}     # ← você completa
breast["birads_ordem"] = breast["BIRADS"].map(ordem_birads)

print(breast["birads_ordem"].isna().sum())     # deve dar 0
auc_birads_sub = roc_auc_score(y_breast, breast["birads_ordem"])
print("Breast – BI-RADS ordenado:", auc_birads_sub)

bus = pd.read_csv("data/BUSBRA/bus_data.csv")
y_bus = (bus["Pathology"].str.lower() == "malignant").astype(int).values
print(y_bus)

auc_birads_bus = roc_auc_score(y_bus, bus["BIRADS"])                    # ← NOVA
print("BUS-BRA – só BI-RADS:", auc_birads_bus)                          # ← NOVA