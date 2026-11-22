# Comparação completa — modelos 3f e 3g (item 7: teste externo no Breast-Lesions-USG)

> Gerado em 23/10/2026. Fontes: `resultados/probs_breast_3f.npy`, `resultados/probs_breast_3g.npy`
> (média dos 5 folds, limiar 0,5), `resultados/3f_previsoes_10.pkl`, `resultados/3g_previsoes_10.pkl`
> (validação cruzada: **média ± desvio padrão dos 5 folds**, mesmo critério do Gómez-Flores e do
> `relatorio_treinos_parte3.md`), `resultados/3f_historicos_10.pkl`, `resultados/3g_historicos_10.pkl`.
> O teste externo no Breast é um conjunto único (sem folds), por isso aparece sem desvio padrão.
>
> **Atenção:** as tabelas 3a, 3b, 4 e 5 foram calculadas fora do `treino_Breast_7.py`.
> Se entrarem no artigo, reproduzir o cálculo no script (ex.: `groupby` por BI-RADS).

## 1. Desempenho: validação cruzada (BUS-BRA) × teste externo (Breast)

| Métrica | 3f BUS-BRA | **3f Breast** | 3g BUS-BRA | **3g Breast** |
|---|---|---|---|---|
| Acurácia | 0,871 ± 0,033 | **0,754** | 0,874 ± 0,042 | **0,758** |
| Sensibilidade | 0,774 ± 0,094 | **0,857** ⬆ | 0,797 ± 0,067 | **0,847** ⬆ |
| Especificidade | 0,918 ± 0,034 | **0,688** ⬇ | 0,911 ± 0,052 | **0,701** ⬇ |
| Precisão | 0,822 ± 0,062 | **0,636** | 0,818 ± 0,086 | **0,643** |
| F1 | 0,794 ± 0,056 | **0,730** | 0,805 ± 0,059 | **0,731** |
| AUC | 0,929 ± 0,030 | **0,867** | 0,927 ± 0,029 | **0,862** |

**Leitura:** a AUC cai cerca de 0,06 fora do BUS-BRA. A sensibilidade sobe e a especificidade cai:
no Breast, o modelo chama mais lesões de malignas.

## 2. Matriz de confusão no Breast (252 lesões: 154 benignas e 98 malignas)

| | Benigno correto (VN) | Benigno → maligno (FP) | Maligno perdido (FN) | Maligno correto (VP) |
|---|---|---|---|---|
| 3f | 106 | **48** | 14 | 84 |
| 3g | 108 | **46** | 15 | 83 |

**Leitura:** o erro principal são os benignos chamados de malignos, cerca de 3 vezes mais que os malignos perdidos.

Figuras: `resultados/graficos/matriz_breast_3f_3g.png`, `resultados/graficos/curva_roc_3f_3g.png`
(na legenda da ROC, "Fold 1" = 3f e "Fold 2" = 3g; corrigir antes de usar no artigo).

## 3. Onde estão os erros, por BI-RADS

### a) Benignos chamados de malignos (falsos positivos)

| BI-RADS | n | FP 3f | FP 3g |
|---|---|---|---|
| 2 | 30 | 13% | 17% |
| 3 | 37 | 19% | 14% |
| 4a | 43 | 26% | 23% |
| 4b | 30 | **53%** | **53%** |
| 4c | 8 | **75%** | **75%** |
| 5 | 6 | **67%** | **67%** |

### b) Malignos detectados (sensibilidade)

| BI-RADS | n | Sens. 3f | Sens. 3g |
|---|---|---|---|
| 4a | 1* | 0% | 0% |
| 4b | 16 | **62%** | **62%** |
| 4c | 41 | 88% | 88% |
| 5 | 40 | 95% | 92% |

\* Só 1 caso maligno em 4a: esse 0% não permite conclusão.

**Leitura:** o modelo acompanha a suspeita do radiologista. Ele erra os benignos com BI-RADS alto, que
parecem malignos, e perde os malignos com BI-RADS mais baixo, que parecem benignos. O **4b** é a zona
mais difícil dos dois lados: metade dos benignos vira falso positivo e cerca de 40% dos malignos são perdidos.

## 4. Composição dos bancos (por que o Breast é mais difícil)

| | Benignos com BI-RADS ≥ 4 |
|---|---|
| BUS-BRA (treino) | 284 de 1268, cerca de **22%** |
| Breast (teste) | 87 de 154, cerca de **56%** |

## 5. Curvas de aprendizado (fold 3, o pior, e faixa de validação)

| | Loss de validação do fold 3: mínimo → final | Acurácia de validação, época ≥ 5 (pior → melhor fold) |
|---|---|---|
| 3f | 0,448 (época 5) → 0,551 | 0,827 (fold 3) → 0,912 (fold 5) |
| 3g | 0,441 (época 6) → 0,533 | 0,808 (fold 3) → 0,936 (fold 5) |

Figuras: `resultados/graficos/historico_3f.png`, `resultados/graficos/historico_3g.png`.

## 6. Baseline: só o BI-RADS do especialista (AUC)

Calculado no `treino_Breast_7.py` com `roc_auc_score(y, BI-RADS)`: a AUC só precisa de uma nota
que ordene a suspeita, e o BI-RADS já é essa nota. Com subcategorias: 2 < 3 < 4a (4,1) < 4b (4,2) < 4c (4,3) < 5.

| | Só BI-RADS (especialista) | 3f | 3g |
|---|---|---|---|
| BUS-BRA, validação cruzada | 0,889 ± 0,026 | 0,929 ± 0,030 | 0,927 ± 0,029 |
| Breast, sem subcategoria | 0,813 | 0,867 | 0,862 |
| Breast, com subcategoria (4a/4b/4c) | **0,930** | — | — |

**Leitura:** os modelos ficam acima do BI-RADS sem subcategoria, mas abaixo do BI-RADS com 4a/4b/4c no Breast.
A subdivisão separa, dentro da categoria 4 (139 de 252 lesões), as de baixo risco (4a, ~2% malignas) das de
alto risco (4c, ~84%); ao juntar tudo em "4", essa ordem se perde. Os modelos, treinados no BUS-BRA (sem
subcategorias), nunca aprenderam essa distinção. Ressalva: o especialista viu o exame completo; o modelo, uma imagem.

**Combinação 3f + BI-RADS (relatório, seção 2.4):** um *stacking* fora do fold (regressão logística sobre a
probabilidade do 3f e o BI-RADS) chega a AUC **0,946 ± 0,026**, acima do 3f nos 5 folds. O BI-RADS **complementa**
a imagem; o que falhou foi a fusão dentro da rede (3g).

**Referência (Gómez-Flores et al., 2023, BUS-BRA, validação cruzada 5-fold, média ± DP):** ResNet18 AUC 0,931 ± 0,025;
ResNet50 AUC 0,920 ± 0,021 (acurácia 0,859, sensibilidade 0,808, especificidade 0,883). O 3f (0,929 ± 0,030) é
compatível com a ResNet50 deles. O artigo não faz teste externo.

## Conclusões

1. **Generalização:** os dois modelos funcionam fora do BUS-BRA (AUC de cerca de 0,86), com uma perda
   moderada em relação à validação cruzada (0,93 ± 0,03).
2. **A queda de especificidade** se explica sobretudo pela **composição** do Breast, que tem 56% de benignos
   de aparência suspeita contra 22% no BUS-BRA. Um efeito de **mudança de domínio** (hospital, aparelho,
   protocolo) é **sugerido** pelos falsos positivos em BI-RADS 2 e 3, mas **não pode ser isolado**: o
   Breast não informa o equipamento, e muitas condições mudam ao mesmo tempo (limitação).
3. **A hipótese de que o 3g erraria mais nos 4a** por receber o BI-RADS **não se confirmou**. Ele erra
   igual ou menos que o 3f.
4. **A fusão do BI-RADS dentro da rede (3g) não trouxe ganho:** o 3f e o 3g são praticamente iguais nas
   métricas, nas curvas ROC e nas curvas de aprendizado. Mas o BI-RADS **complementa** a imagem: combinado
   por regressão logística com o 3f, a AUC sobe para 0,946 ± 0,026 (seção 6).
5. **O modelo reproduz a dificuldade do radiologista:** os erros se concentram onde o BI-RADS é ambíguo,
   principalmente no 4b.
6. **Overfitting a partir da época 5 a 8** em todos os folds, mais forte no fold 3. O *early stopping*
   (guardar o modelo da época de menor loss de validação) é a melhoria sugerida.
