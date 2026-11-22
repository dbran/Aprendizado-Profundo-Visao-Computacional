# Versão de bolso: itens 3 a 7

> Uma página para estudar e apresentar. Os detalhes e as 20 perguntas estão no `resumo_itens_3_a_7.md`.
> Validação cruzada (BUS-BRA): média ± DP dos 5 folds. Teste externo (Breast): conjunto único.

**Item 3: Treino (BUS-BRA, 1875 imagens, 5 folds por paciente)**
- Os folds são **por paciente**, para as duas vistas da mesma lesão não ficarem uma no treino e outra no teste.

| Modelo | Entrada | Arquitetura | Acurácia | AUC |
|---|---|---|---|---|
| 3a | imagem inteira, 256×256 | CNN do zero (3 blocos: 32, 64, 128 filtros) | 0,736 ± 0,030 | 0,781 ± 0,032 |
| 3b | só a máscara | CNN do zero | 0,760 ± 0,023 | 0,793 ± 0,012 |
| 3c | imagem inteira | ResNet50 congelada (ImageNet) | 0,722 ± 0,035 | 0,761 ± 0,032 |
| 3d | imagem inteira | DenseNet121 congelada | 0,698 ± 0,007 | 0,706 ± 0,045 |
| 3e | ROI (imagem × máscara) | ResNet50 + fine-tuning + class_weight | 0,859 ± 0,042 | 0,907 ± 0,045 |
| **3f** | ROI recortada, 3 canais, 224×224 | ResNet50 + fine-tuning + class_weight | 0,871 ± 0,033 | **0,929 ± 0,030** |
| 3g | 3f + BI-RADS | ResNet50 + ramo BI-RADS (fusão tardia) | **0,874 ± 0,042** | 0,927 ± 0,029 |

- **Só a máscara** (3b) já supera a CNN na imagem inteira (3a): o formato da lesão diz muito.
- As redes **congeladas** (3c e 3d) não ajudaram. O salto veio com **fine-tuning + ROI + class_weight** (3e a 3g).
- O BI-RADS **dentro** da rede (3g) não melhorou, mas **combinado por fora** com o 3f (stacking) chegou a **0,946**.
- Há overfitting depois da época 5 a 8. O early stopping é a melhoria indicada.

**Item 4: Literatura (Gómez-Flores et al.)**
- O 3f (0,929) **reproduz** a ResNet50 deles (0,920 ± 0,021), com a mesma receita de ROI.
- O artigo deles **não tem teste externo**. Este trabalho tem.

**Item 5: Grad-CAM**
- Nos exemplos, o 3a destacou **textos do aparelho**, um indício de atalho.
- Medindo as 376 imagens do fold 1, a atenção dentro da lesão ficou **igual ao acaso** (3a 8% contra 8% de área; 3f 68% contra 67%).
- Por isso, as figuras são **ilustração, não evidência**.

**Item 6: Onde o modelo erra (BUS-BRA)**
- O **BI-RADS 4** é o mais difícil, e os malignos com BI-RADS 2–3 quase sempre passam.
- O modelo **perde cânceres pequenos**: a sensibilidade sobe de 0,44 nas lesões menores para 0,89 nas maiores.
- Os malignos raros acertam cerca de 40%.
- O 3a dá mais falsos positivos no **Toshiba** (38% contra 16–20%); o 3f não varia. Isso é coerente com o atalho, mas não prova.

**Item 7: Teste externo (Breast-Lesions-USG, 252 lesões, Polônia)**
- Os 5 modelos foram aplicados **sem `fit()`**, com a mesma ROI, e a previsão é a **média** deles.
- A AUC caiu de **0,93 para 0,87**. A sensibilidade subiu (0,86) e a especificidade caiu (0,69).
- A queda vem da **composição**: **56%** dos benignos do Breast parecem suspeitos (BI-RADS ≥ 4), contra 22% no BUS-BRA. Os erros se concentram no **4b**.
- O modelo supera o BI-RADS sem subcategorias (0,813), mas perde para o BI-RADS **com 4a/4b/4c (0,930)**.
- O efeito do aparelho só é **sugerido**: o Breast não informa o equipamento.

**Em uma frase:** o modelo reproduziu a literatura no BUS-BRA (AUC 0,93), generalizou com perda moderada para outro país (0,87) e erra onde a imagem engana. O especialista continua sendo a referência, e o papel realista do modelo é o de **segunda opinião**.
