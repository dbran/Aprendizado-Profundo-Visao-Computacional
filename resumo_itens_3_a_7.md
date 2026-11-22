# Resumo do trabalho: itens 3 a 7

> Atualizado em 25/10/2026. Use este arquivo para **treinar a explicação para a professora**.
> Números da validação cruzada: **média ± desvio padrão dos 5 folds** (com n − 1, como o pandas).
> Números do teste externo: um conjunto único, sem desvio.
> Fontes: `relatorio_treinos_parte3.md`, `resultados/comparacao_item7.md`, `trabalho_itens_6_7.ipynb`,
> `treino_Breast_7.py`, `grad_cam.py`.

---

## Item 3: Treinamento dos modelos (BUS-BRA)

**O que foi feito:** foram treinados **7 modelos** de classificação benigno × maligno no BUS-BRA (1875 imagens,
1064 pacientes), com os **5 folds oficiais divididos por paciente**. Assim, as duas vistas da mesma lesão
nunca ficam uma no treino e outra no teste. Em cada rodada, um fold é teste, o seguinte é validação e os três
restantes são treino. O limiar de decisão é 0,5, e o modelo final é o da última época.

| Modelo | Entrada | Arquitetura | Acurácia | AUC |
|---|---|---|---|---|
| 3a | imagem inteira, 256×256 | CNN do zero (32, 64 e 128 filtros) | 0,736 ± 0,030 | 0,781 ± 0,032 |
| 3b | só a máscara | CNN do zero | 0,760 ± 0,023 | 0,793 ± 0,012 |
| 3c | imagem inteira | ResNet50 congelada (ImageNet) | 0,722 ± 0,035 | 0,761 ± 0,032 |
| 3d | imagem inteira | DenseNet121 congelada | 0,698 ± 0,007 | 0,706 ± 0,045 |
| 3e | ROI (imagem × máscara) | ResNet50 com fine-tuning e class_weight | 0,859 ± 0,042 | 0,907 ± 0,045 |
| **3f** | ROI recortada, 3 canais, 224×224 | ResNet50 com fine-tuning e class_weight | 0,871 ± 0,033 | **0,929 ± 0,030** |
| 3g | 3f + BI-RADS | ResNet50 + ramo BI-RADS (fusão tardia) | **0,874 ± 0,042** | 0,927 ± 0,029 |

**Principais achados:**
- O **3b**, que vê **só o formato** da lesão, chega a AUC 0,79: o contorno carrega muita informação diagnóstica.
- O **transfer learning congelado** (3c e 3d) **não trouxe ganho**. O salto veio com **fine-tuning, ROI e
  balanceamento de classes** (3e a 3g).
- **McNemar com Bonferroni:** o 3e é significativamente melhor que o 3a ao 3d. O 3e, o 3f e o 3g **não diferem** entre si.
- **O BI-RADS:** sozinho, ele já chega a AUC **0,889 ± 0,026**. Combinado com o 3f por regressão logística
  (*stacking*), chega a **0,946 ± 0,026**. Ele **complementa** a imagem, mas a fusão **dentro** da rede (3g)
  não aproveitou isso.
- **Curvas de aprendizado** (3f e 3g): a validação estabiliza por volta da época 5 a 8, e depois aparece
  **overfitting**, mais forte no fold 3. O *early stopping* é a melhoria indicada.

---

## Item 4: Comparação com a literatura

**O que foi feito:** os resultados foram comparados com o artigo original do BUS-BRA (**Gómez-Flores et al.**),
que usou ResNet18 e ResNet50 com a mesma receita: recorte pela máscara, 3 canais e 224×224.

| | Gómez ResNet18 | Gómez ResNet50 | Nosso 3f |
|---|---|---|---|
| AUC | 0,931 ± 0,025 | 0,920 ± 0,021 | **0,929 ± 0,030** |

**Principais achados:**
- O 3f **reproduz** o resultado da ResNet50 do artigo. Ainda há diferenças de treino: 20 épocas contra 100,
  Adam contra SGD, e a última época contra a época de menor perda.
- O artigo de referência **não faz teste externo**. É aí que este trabalho acrescenta.

---

## Item 5: Explicabilidade (Grad-CAM)

**O que foi feito:** o Grad-CAM foi aplicado ao 3a (mapa de 64×64) e ao 3f (mapa de 7×7) em 4 casos do fold 1
(VP, VN, FN e FP), cada modelo com o seu próprio resultado. Depois, a fração da atenção **dentro da lesão** foi
**medida** nas 376 imagens desse fold e comparada com a **área** da lesão, que é o valor esperado ao acaso.
Figura: `resultados/graficos/gradcam_3a_3f.png`.

**Principais achados:**
- **Nos exemplos**, o 3a destacou **textos do aparelho** ("MAMA DIREITA", "QSE"), um indício de **atalho**.
  Num caso, ele acertou uma lesão benigna com só 10% da atenção nela.
- **Na medida quantitativa**, a atenção dentro da lesão ficou **igual ao acaso** nos dois modelos: 3a com 8,2%
  contra 8,2% de área, e 3f com 68,2% contra 66,6%. A impressão de que "o 3f olha a lesão" vinha da
  **geometria do recorte**.
- Conclusão: os exemplos são **ilustrativos**, e não evidência. A baixa resolução do mapa do 3f também é uma limitação.

---

## Item 6: Avaliação por outras variáveis (BUS-BRA)

**O que foi feito:** as previsões da validação cruzada do 3a, do 3f e do 3g foram analisadas por **BI-RADS**,
**histologia**, **tamanho** e **aparelho**, com o IC 95% de Wilson. Usou-se acerto, sensibilidade e
especificidade, e não a AUC, porque dentro de uma histologia só existe uma classe.
Arquivos: `trabalho_itens_6_7.ipynb`, `resultados/item6_desempenho_por_grupo.csv`,
`resultados/graficos/item6_desempenho_por_grupo.png`.

| Variável | Achado |
|---|---|
| **BI-RADS** | O **BI-RADS 4** é o mais difícil (acerto de 0,77 no 3f e no 3g), e o 3g não supera o 3f ali. Os **41 malignos com BI-RADS 2 ou 3** quase sempre passam despercebidos: o 3f acerta cerca de 10%. |
| **Histologia** | Fibroadenoma e cisto: cerca de 0,94. Carcinoma ductal invasivo: **0,80** no 3f contra **0,59** no 3a. Os **malignos raros** (n = 45): cerca de **40%** em todos os modelos. |
| **Tamanho** | No 3f, a sensibilidade sobe de **0,44** nas lesões menores para **0,89** nas maiores: os modelos **perdem cânceres pequenos**. |
| **Aparelho** | O 3a chama de maligno **38%** dos benignos do **Toshiba**, contra 16% a 20% nos GE. No 3f, a taxa fica em cerca de 8% a 9% em todos. É coerente com o atalho do Grad-CAM, mas **não prova**. |

---

## Item 7: Teste externo (Breast-Lesions-USG)

**O que foi feito:** os 5 modelos de fold do 3f e do 3g foram aplicados, **sem retreino**, às **252 lesões** do
Breast-Lesions-USG (Polônia), com o mesmo pré-processamento. A previsão final é a **média** dos 5 modelos.
No 3g, o BI-RADS 4a/4b/4c foi convertido para 4. Código: `treino_Breast_7.py`.

| Métrica | 3f BUS-BRA | **3f Breast** | 3g BUS-BRA | **3g Breast** |
|---|---|---|---|---|
| AUC | 0,929 ± 0,030 | **0,867** | 0,927 ± 0,029 | **0,862** |
| Sensibilidade | 0,774 ± 0,094 | **0,857** ⬆ | 0,797 ± 0,067 | **0,847** ⬆ |
| Especificidade | 0,918 ± 0,034 | **0,688** ⬇ | 0,911 ± 0,052 | **0,701** ⬇ |

**Principais achados:**
- A AUC cai **cerca de 0,06**, uma perda moderada fora do banco de treino.
- A **especificidade cai muito**: 48 benignos são chamados de malignos. A explicação principal é a
  **composição** do Breast: **56%** dos benignos têm BI-RADS ≥ 4, ou seja, aparência suspeita, contra **22%** no BUS-BRA.
- Os erros se concentram no **4b**, a mesma zona de dúvida do radiologista: 53% dos benignos viram falso
  positivo e 38% dos malignos são perdidos.
- **Contra o especialista:** o modelo supera o BI-RADS **sem** subcategorias (0,813), mas fica abaixo do
  BI-RADS **com** 4a/4b/4c (**0,930**). As subcategorias separam o 4a (2% malignos) do 4c (84%), algo que o
  modelo nunca aprendeu, porque o BUS-BRA não tem essa divisão.
- Um efeito da troca de **hospital e aparelho** é apenas **sugerido**: o Breast não informa o aparelho, e
  muitas condições mudam ao mesmo tempo.

---

## O fio que liga tudo

1. **O modelo reproduz a literatura** no BUS-BRA (item 4) e **generaliza com perda moderada** para outro país (item 7).
2. **Ele erra onde a imagem engana**: nos benignos de aparência suspeita, nos malignos de aparência inocente e
   nas lesões pequenas. São os mesmos casos que o BI-RADS indica como difíceis (itens 6 e 7).
3. **O recorte da ROI protege contra atalhos**: só o 3a, que vê a imagem inteira, varia com o aparelho e destaca
   textos (itens 5 e 6). Mas **não há evidência** de que o 3f concentre a atenção na lesão (item 5).
4. **O especialista continua sendo referência**: o BI-RADS com subcategorias supera o modelo no Breast, e o
   BI-RADS **combinado** com o modelo supera os dois isolados no BUS-BRA. O papel mais realista do modelo é o de
   **segunda opinião**.

**Em uma frase:** o trabalho reproduziu o desempenho do artigo de referência no BUS-BRA (AUC 0,93), validou o
modelo externamente num banco de outro país (AUC 0,87) e mostrou **onde e por que** ele falha, sem exagerar o
que ele "enxerga".

---

## Perguntas para treinar a explicação

Tente responder **em voz alta, com as suas palavras**, sem olhar o texto acima. Depois confira.

**Item 3**
1. Por que dividir os folds **por paciente**, e não por imagem? O que aconteceria se não fizesse isso?
2. Por que o 3b, que só vê a máscara, já acerta bastante?
3. O que mudou do 3c para o 3e para a AUC subir de 0,76 para 0,91?
4. O que é *overfitting*, e onde ele aparece nas suas curvas?
5. Se o BI-RADS sozinho já dá 0,889, por que o 3g não ficou melhor que o 3f?

**Item 4**
6. O seu 3f é "melhor" que o Gómez-Flores? Como você responderia isso com honestidade?
7. O que o seu trabalho tem que o artigo deles não tem?

**Item 5**
8. O que o Grad-CAM mostra, e o que é o "dentro"?
9. Por que 68% "dentro" no 3f **não** quer dizer que ele olha a lesão?
10. O que é um "atalho" (*shortcut*), e qual o exemplo na sua figura?

**Item 6**
11. Por que você não usou AUC por histologia?
12. Por que, no aparelho, você olhou a **especificidade** e não a acurácia?
13. Que tipo de câncer o modelo mais perde?

**Item 7**
14. Por que não pode ter `fit()` no teste externo?
15. Por que as imagens do Breast passam pela mesma ROI do treino?
16. Por que tirar a **média** dos 5 modelos de fold?
17. Por que a especificidade caiu tanto no Breast? (resposta em duas frases)
18. Por que o BI-RADS com subcategorias (0,930) é tão melhor que sem elas (0,813)?
19. Dá para provar que o aparelho causou parte da queda? Por quê?

**Geral**
20. O modelo precisa ser melhor que o radiologista? Qual é o objetivo real de um sistema como esse?
