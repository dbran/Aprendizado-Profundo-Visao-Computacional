# Relatório de Treinos — Questão 3 (BUS-BRA)

## 1. Dados gerais dos treinos

### 1.1 Base de dados

O banco de imagens de ultrassom mamário BUS-BRA foi utilizado integralmente, totalizando **1.875 imagens** provenientes de **1.064 pacientes**. A distribuição de classes é desbalanceada: **1.268 imagens benignas (67,6%)** e **607 imagens malignas (32,4%)**, razão aproximada de 2:1 em favor da classe benigna. Um classificador trivial que sempre prevê "benigno" atingiria, portanto, 67,6% de acurácia — valor que serve de referência mínima para os modelos.

Em 811 pacientes (76%), o exame contém **duas vistas ortogonais da mesma lesão** (arquivos com sufixos `-l` e `-r`, que indicam o lado esquerdo e direito da tela do ultrassom, e não mamas diferentes); as 253 pacientes restantes possuem uma única vista (sufixo `-s`). As duas vistas de uma mesma paciente compartilham lesão, histologia e rótulo, o que implica **forte dependência estatística** entre amostras — fato relevante para a interpretação dos testes estatísticos (Seção 1.4).

A validação cruzada utilizou os **5 folds oficiais** definidos no arquivo `5-fold-cv.csv`, separados **por paciente** (e não por imagem), evitando que vistas da mesma lesão apareçam em treino e teste simultaneamente. Em cada rodada, um fold é usado como teste, o fold seguinte como validação e os três restantes como treino. O conjunto de validação foi usado para acompanhar as curvas de perda e acurácia durante o treino, mas **não** para selecionar a época do modelo final (foi mantida a última época).

### 1.2 Configurações de treinamento

| Modelo | Entrada | Arquitetura | Estratégia | Épocas | Balanceamento |
|:--|:--|:--|:--|:--:|:--|
| 3.a | Imagem completa | CNN do zero | Treino integral | 10 | Não |
| 3.b | Máscara binária | CNN do zero | Treino integral | 10 | Não |
| 3.c | Imagem completa | ResNet50 | Base congelada (ImageNet) | 10 | Não |
| 3.d | Imagem completa | DenseNet121 | Base congelada (ImageNet) | 10 | Não |
| 3.e | ROI (imagem × máscara) | ResNet50 | Fine-tuning (30 camadas, lr = 1e-5) | 20 | class_weight |
| 3.f | ROI recortada (bbox), 3 canais | ResNet50 | Fine-tuning (30 camadas, lr = 1e-5) | 20 | class_weight |
| 3.g | ROI recortada (bbox), 3 canais + BI-RADS | ResNet50 + ramo BI-RADS | Fine-tuning (30 camadas, lr = 1e-5) | 20 | class_weight |

Os modelos 3.f e 3.g cobrem os itens opcionais do enunciado: o 3.f é **multimodal** (imagem + máscara) e o 3.g incorpora uma **variável clínica adicional** (BI-RADS). Ambos usam recorte por *bounding box* em 224×224 com 3 canais de entrada, seguindo o protocolo de Gómez-Flores et al. (2024); o 3.g acrescenta o BI-RADS (one-hot, 4 categorias) por **fusão tardia**, com um ramo denso próprio concatenado ao ramo da imagem.

Todos os modelos recebem imagens em escala de cinza, com saída sigmoide e função de perda de entropia cruzada binária; os modelos 3.a–3.e usam 256×256, e os opcionais 3.f/3.g usam 224×224 com 3 canais (ROI, ROI × máscara e máscara). Nos modelos de Transfer Learning (3.c–3.g), aplicou-se data augmentation leve (espelhamento horizontal, rotação 0,1 e zoom 0,1), e a entrada foi reescalada para [0, 255] e normalizada com o `preprocess_input` específico de cada rede, garantindo compatibilidade com os pesos do ImageNet. A classificação usa limiar fixo de 0,5 em todos os modelos.

### 1.3 Resultados consolidados (média ± desvio padrão, 5 folds)

| Modelo | Acurácia | Sensibilidade | Especificidade | Precisão | F1 | AUC |
|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| 3.a (imagens) | 0,7356 ± 0,0299 | 0,5866 ± 0,1399 | 0,8068 ± 0,0945 | 0,6128 ± 0,0818 | 0,5834 ± 0,0605 | 0,7813 ± 0,0318 |
| 3.b (máscaras) | 0,7599 ± 0,0228 | 0,6035 ± 0,0674 | 0,8350 ± 0,0657 | 0,6471 ± 0,0659 | 0,6191 ± 0,0105 | 0,7932 ± 0,0122 |
| 3.c (ResNet50 congelada) | 0,7215 ± 0,0349 | 0,4323 ± 0,1474 | 0,8611 ± 0,1135 | 0,6394 ± 0,1042 | 0,4912 ± 0,0699 | 0,7614 ± 0,0324 |
| 3.d (DenseNet121 congelada) | 0,6981 ± 0,0071 | 0,2069 ± 0,0881 | 0,9339 ± 0,0444 | 0,6346 ± 0,1028 | 0,2975 ± 0,0927 | 0,7059 ± 0,0448 |
| 3.e (ResNet50 FT+ROI+CW) | 0,8591 ± 0,0415 | 0,7963 ± 0,0811 | 0,8897 ± 0,0595 | 0,7839 ± 0,0913 | 0,7857 ± 0,0584 | 0,9074 ± 0,0445 |
| **3.f (multimodal, bbox 3 canais)** | 0,8711 ± 0,0327 | 0,7737 ± 0,0936 | **0,9181 ± 0,0336** | **0,8222 ± 0,0621** | 0,7939 ± 0,0557 | **0,9286 ± 0,0298** |
| **3.g (multimodal + BI-RADS)** | **0,8742 ± 0,0416** | **0,7970 ± 0,0669** | 0,9114 ± 0,0521 | 0,8183 ± 0,0864 | **0,8048 ± 0,0587** | 0,9270 ± 0,0292 |
| *BI-RADS sozinho (limiar > 3)* | 0,8264 ± 0,0235 | 0,9320 ± 0,0410 | 0,7758 ± 0,0241 | 0,6659 ± 0,0284 | 0,7766 ± 0,0298 | 0,8892 ± 0,0264 |

*Em negrito, o melhor valor de cada coluna. A melhor especificidade é a do **3.d (0,934)**, que é justamente o pior modelo em AUC: esse valor alto é um artefato de ele quase nunca prever "maligno" (sensibilidade de apenas 0,21), e não um mérito. Os modelos 3.f e 3.g atingem a maior AUC, mas a diferença em relação ao 3.e não é estatisticamente significativa (Seção 1.4).*

*As métricas foram calculadas separadamente em cada fold de teste; a tabela apresenta a média e o desvio padrão desses cinco valores.*

*A linha "BI-RADS sozinho" não é um modelo treinado: é a regra determinística "BI-RADS > 3 ⇒ maligno", avaliada com a mesma divisão 5-fold dos demais (as métricas já são a média ± desvio padrão dos cinco folds). Serve como baseline clínico e é discutida na Seção 2.4.*

Três padrões se destacam. Primeiro, os modelos sem balanceamento de classes (3.a a 3.d) apresentam **sensibilidade bem inferior à especificidade**, padrão típico de um classificador que, com limiar 0,5, tende a favorecer a classe majoritária (benigna); o caso extremo é o 3.d, com sensibilidade de apenas 0,21. Segundo, o modelo 3.b, que recebe **somente a máscara** (sem nenhuma informação de textura), atinge AUC de 0,79 — indicando que o **formato e o contorno da lesão** carregam boa parte da informação diagnóstica. Terceiro, os modelos opcionais **3.f e 3.g** apresentam a maior AUC do conjunto (0,929 e 0,927), numericamente acima do 3.e (0,907), com sensibilidade e especificidade equilibradas (efeito do balanceamento de classes); como se vê na Seção 1.4, porém, essa vantagem **não é estatisticamente significativa**.

### 1.4 Teste estatístico de McNemar

Aplicou-se o teste de McNemar (com correção de continuidade) às previsões sobre as mesmas 1.875 imagens de teste, concatenadas ao longo dos 5 folds. Foram testadas 9 comparações, escolhidas para responder a três perguntas: (i) o modelo 3.e supera os demais? (ii) o Transfer Learning com base congelada supera a CNN treinada do zero? e (iii) os modelos opcionais (3.f, multimodal com recorte por *bounding box*, e 3.g, que acrescenta o BI-RADS) superam o 3.e? Os p-valores foram ajustados pela correção de Bonferroni (p × 9, limitado a 1) e comparados com α = 0,05.

| Comparação | p (bruto) | p (Bonferroni) | Interpretação |
|:--|:--:|:--:|:--|
| 3.e vs 3.b | < 0,001 | < 0,001 | 3.e significativamente melhor |
| 3.e vs 3.a | < 0,001 | < 0,001 | 3.e significativamente melhor |
| 3.e vs 3.c | < 0,001 | < 0,001 | 3.e significativamente melhor |
| 3.e vs 3.d | < 0,001 | < 0,001 | 3.e significativamente melhor |
| 3.g vs 3.e | 0,054 | 0,485 | Sem diferença significativa |
| 3.f vs 3.e | 0,134 | 1,000 | Sem diferença significativa |
| 3.a vs 3.c | 0,259 | 1,000 | Sem diferença significativa |
| 3.a vs 3.d | 0,003 | 0,030 | 3.a significativamente melhor |
| 3.g vs 3.f | 0,576 | 1,000 | Sem diferença significativa |

*Ressalvas: (1) como 76% das pacientes contribuem com duas vistas da mesma lesão, as amostras não são independentes (tamanho efetivo mais próximo de 1.064 do que de 1.875), o que torna os p-valores otimistas; (2) o McNemar compara apenas acertos e erros com limiar 0,5 e, portanto, não capta diferenças de sensibilidade entre modelos com acurácia semelhante nem diferenças de AUC; (3) as comparações 3.a vs 3.b, 3.b vs 3.c/3.d e 3.c vs 3.d não foram testadas, de modo que nenhuma conclusão estatística é feita sobre esses pares; (4) o teste indica apenas **se** existe diferença no padrão de acertos/erros, não a sua direção — a direção indicada na última coluna ("X melhor") foi atribuída a partir da acurácia global de cada modelo.*

---

## 2. Comparação com o modelo de Gómez-Flores et al. (2024)

O trabalho original do BUS-BRA utilizou ResNet18 e ResNet50 com Transfer Learning (ImageNet), recorte por bounding box da máscara verdadeira, entrada de 3 canais (imagem em cinza, imagem × máscara e a própria máscara), ponderação de classes na entropia cruzada e seleção do modelo pela menor perda de validação.

### 2.1 Comparação direta (ResNet50)

| Métrica | Gómez ResNet18 | Gómez ResNet50 | Nosso 3.e | Nosso 3.f | Nosso 3.g |
|:--|:--:|:--:|:--:|:--:|:--:|
| Acurácia | 0,865 ± 0,020 | 0,859 ± 0,016 | 0,859 ± 0,042 | 0,871 ± 0,033 | 0,874 ± 0,042 |
| Sensibilidade | 0,859 ± 0,075 | 0,808 ± 0,077 | 0,796 ± 0,081 | 0,774 ± 0,094 | 0,797 ± 0,067 |
| Especificidade | 0,868 ± 0,014 | 0,883 ± 0,043 | 0,890 ± 0,060 | 0,918 ± 0,034 | 0,911 ± 0,052 |
| AUC | 0,931 ± 0,025 | 0,920 ± 0,021 | 0,907 ± 0,045 | 0,929 ± 0,030 | 0,927 ± 0,029 |

**Conclusão:** o modelo **3.f reproduz a entrada do protocolo do artigo** (recorte por *bounding box*, 3 canais e 224×224) e alcança **AUC de 0,929 ± 0,030**. Como o 3.f também é uma ResNet50, a comparação mais justa é com o **ResNet50 do artigo (0,920 ± 0,021)**, que ele supera em 0,009; o ResNet18 (0,931 ± 0,025) fica apenas como referência secundária, por ser uma arquitetura diferente. O 3.g obtém 0,927 ± 0,029, e o 3.e (mascaramento pixel a pixel em 1 canal) fica 0,013 abaixo do ResNet50 — diferença inferior aos desvios padrão. Em todos os casos os resultados são **compatíveis com o baseline publicado** — o que não demonstra equivalência formal, apenas que não há evidência de diferença —, e restam diferenças de treinamento (otimizador, épocas e seleção do modelo), além da entrada (Seção 2.2). O desvio padrão entre folds é maior nos nossos modelos, sobretudo na acurácia (0,042 no 3.e contra 0,016 do artigo, ≈ 2,6×) e no AUC (0,045 contra 0,021, ≈ 2,1×); no 3.f, porém, o desvio do AUC cai para 0,030 (≈ 1,4×). O artigo não reporta F1 nem precisão, de modo que essas duas métricas não possuem termo de comparação.

### 2.2 Diferenças metodológicas relevantes

| Aspecto | Gómez-Flores (2024) | Nosso 3.e | Nosso 3.f / 3.g |
|:--|:--|:--|:--|
| Entrada | 3 canais (cinza + imagem×máscara + máscara) | 1 canal (imagem × máscara) | 3 canais (ROI em cinza + ROI×máscara + máscara) |
| Recorte | Bounding box da máscara | Máscara pixel a pixel (fundo zerado) | Bounding box da máscara |
| Tamanho da entrada | 224×224 | 256×256 | 224×224 |
| Variável clínica | Não | Não | BI-RADS apenas no 3.g (fusão tardia) |
| Otimizador | SGD (lr = 0,001, momentum 0,9) | Adam (lr = 1e-5 no fine-tuning) | Adam (lr = 1e-5 no fine-tuning) |
| Épocas | 100 | 20 | 20 |
| Seleção do modelo | Menor perda de validação | Última época | Última época |
| Teste estatístico | McNemar par a par | McNemar + Bonferroni | McNemar + Bonferroni |

**Diferenças remanescentes do 3.f/3.g:** embora o 3.f reproduza a entrada do artigo (recorte por *bounding box*, 3 canais, 224×224), ainda divergem em otimizador (Adam contra SGD), número de épocas (20 contra 100) e seleção do modelo (última época contra menor perda de validação); o 3.g, além disso, acrescenta o BI-RADS, que não faz parte do protocolo original.

**Limitação comum:** tanto o 3.e quanto o artigo utilizam a máscara de segmentação verdadeira **no momento do teste**, o que pressupõe que a segmentação já esteja disponível. Trata-se de uma limitação que também atinge os modelos 3.f e 3.g, já que ambos utilizam o recorte derivado da máscara verdadeira. O mesmo vale para o modelo 3.b, que classifica exclusivamente a partir da máscara. Na prática clínica, essa segmentação precisaria ser produzida por um modelo dedicado (o artigo também treina um DeepLabV3+ para essa finalidade), e erros de segmentação tenderiam a reduzir o desempenho aqui reportado.

### 2.3 Discussão

**Transfer Learning com base congelada.** O modelo 3.d foi significativamente inferior à CNN treinada do zero (3.a) e ficou apenas 2,2 pontos percentuais acima do classificador trivial (69,8% contra 67,6%). Já o 3.c **não diferiu significativamente** do 3.a (p = 1,000 após Bonferroni), e seu AUC (0,761) é próximo ao do 3.a (0,781). Portanto, não se pode afirmar que a base congelada seja, em geral, inferior ao treino do zero; o que se observa é que ela **não trouxe ganho** neste domínio.

Duas explicações, não mutuamente exclusivas, são plausíveis: (i) os atributos aprendidos no ImageNet (imagens naturais, coloridas) transferem-se mal para ultrassom (escala de cinza, textura speckle) quando nenhuma camada é ajustada; e (ii) os modelos congelados foram treinados sem balanceamento e avaliados com limiar 0,5, o que explica parte da sensibilidade muito baixa (0,43 no 3.c e 0,21 no 3.d). A diferença relativamente menor no AUC — métrica que independe do limiar — sugere que o fator (ii) tem peso relevante. Os experimentos realizados não permitem separar as duas causas.

**Modelo 3.e.** Em relação ao 3.c, o 3.e alterou **quatro fatores ao mesmo tempo**: fine-tuning das últimas 30 camadas, entrada restrita à ROI, ponderação de classes (class_weight) e número de épocas (20 contra 10). O AUC subiu de 0,761 para **0,907** e a sensibilidade de 0,43 para **0,80**, e o 3.e foi significativamente superior a todos os modelos **3.a–3.d**. Em relação aos modelos opcionais, porém, **não houve diferença significativa** (3.f e 3.g ficam no mesmo patamar, com AUC um pouco maior; Seção 1.4). Além disso, **não é possível atribuir o ganho a um fator isolado** sem um estudo de ablação (Seção 3.2). Cabe notar que a ROI depende da máscara verdadeira, de modo que parte do ganho pode decorrer de informação que não estaria disponível em um cenário real (Seção 2.2).

**Modelos opcionais 3.f e 3.g.** Adotando o recorte por *bounding box* e a entrada de 3 canais do artigo, o **3.f** alcançou a maior AUC do estudo (**0,929 ± 0,030**), e o **3.g**, ao acrescentar o BI-RADS por fusão tardia, obteve AUC equivalente (0,927 ± 0,029), mas com o melhor equilíbrio entre sensibilidade (0,797) e especificidade (0,911) e o maior F1 (0,805). Apesar da vantagem numérica sobre o 3.e (0,907), o teste de McNemar mostra que **nenhuma dessas diferenças é estatisticamente significativa** (3.g vs 3.e: p = 0,485 após Bonferroni; 3.f vs 3.e: p = 1,000). O achado é coerente com o esperado: a maior parte do ganho em relação aos modelos iniciais já havia sido capturada pelo 3.e, e as mudanças de recorte/canais trazem apenas ganhos marginais. Vale registrar que o 3.f, sendo também uma ResNet50, supera em 0,009 o ResNet50 do artigo (0,920), reproduzindo a entrada do protocolo original.

### 2.4 A variável clínica BI-RADS

Entre os itens opcionais do enunciado está o uso de **variáveis clínicas adicionais** (item d). O dataset BUS-BRA traz, para cada imagem, a categoria **BI-RADS** atribuída pelo radiologista. O modelo 3.g foi construído para explorá-la por **fusão tardia** (ramo de imagem + ramo BI-RADS), mas **não superou** o 3.f, que usa apenas a imagem (AUC 0,927 ± 0,029 contra 0,929 ± 0,030; diferença não significativa, Seção 1.4). Para entender *por que*, foram conduzidas duas análises complementares.

**a) O BI-RADS isolado já é um bom discriminador.** Usado apenas como escore (regra "BI-RADS > 3 ⇒ maligno"), sem nenhum treinamento, ele atinge AUC de **0,889 ± 0,026** — pouco abaixo do 3.e (0,907) e acima de todos os modelos 3.a–3.d. Ou seja, boa parte da informação diagnóstica está contida na própria avaliação do radiologista.

**b) O BI-RADS é complementar à imagem, mas a rede não aproveitou isso.** Para distinguir "o BI-RADS é redundante" de "a fusão dentro da rede falhou", foi feita uma análise de *stacking* fora do fold: as **probabilidades do 3.f** e o **BI-RADS** foram combinados por uma **regressão logística** treinada nos quatro folds de treino e avaliada no fold de teste. A tabela abaixo compara as AUCs.

| Modelo | AUC (média ± dp, 5 folds) | AUC por fold |
|:--|:--:|:--|
| BI-RADS sozinho | 0,889 ± 0,026 | 0,909 / 0,922 / 0,858 / 0,885 / 0,871 |
| 3.g (fusão dentro da rede) | 0,927 ± 0,029 | 0,964 / 0,943 / 0,910 / 0,889 / 0,929 |
| 3.f (só imagem) | 0,929 ± 0,030 | 0,965 / 0,946 / 0,919 / 0,886 / 0,927 |
| **3.f + BI-RADS (regressão logística)** | **0,946 ± 0,026** | 0,977 / 0,968 / 0,924 / 0,922 / 0,937 |

A combinação simples (3.f + BI-RADS) **supera o 3.f nos cinco folds**, elevando a AUC de 0,929 para 0,946. Isso tem duas consequências:

- **A leitura de "redundância pura" cai.** Se o BI-RADS fosse apenas uma releitura da mesma informação já presente na imagem, combiná-lo não traria ganho sistemático. Como traz, o BI-RADS **complementa** a imagem. A correlação de Spearman entre a probabilidade do 3.f e o BI-RADS é de **0,69** — alta, mas longe de 1, o que é coerente com informação parcialmente distinta.
- **O que falhou foi a fusão dentro da rede (3.g).** O 3.g concatena um ramo denso do BI-RADS (`Dense(16)`) a um ramo de imagem (`Dense(128)`), e **todas as camadas novas treinam com lr = 1e-5** — valor adequado ao fine-tuning de pesos pré-treinados, mas baixo demais para camadas iniciadas do zero. Em apenas 20 épocas, o ramo de imagem (que parte de pesos úteis do ImageNet) tende a dominar o treino, deixando o ramo clínico subajustado. Uma regressão logística, que não sofre desse desequilíbrio, extrai o ganho que a rede não extraiu.

**Questão clínica.** O BI-RADS é a opinião do radiologista codificada em uma escala; usá-lo como entrada significa que o 3.g é um sistema de **segunda opinião** (combina a impressão humana com a imagem), e não um sistema de diagnóstico independente. É uma limitação análoga à do uso da máscara verdadeira (Seção 2.2): em ambos os casos, o modelo consome informação produzida por um especialista no momento do teste.

**Ressalvas desta análise.** (1) A regressão logística foi treinada com previsões de teste de *outros* folds, provenientes de modelos distintos; é um procedimento padrão de *stacking*, mas constitui uma **análise complementar**, e não um novo modelo treinado pelo protocolo. (2) **Nenhum teste de significância** foi aplicado a essa comparação; o ideal seria um teste de DeLong ou um *bootstrap* por paciente.

**Sugestões:** treinar o 3.g com learning rate maior nas camadas novas (ou com um *warm-up* do ramo do BI-RADS antes de congelar o ramo de imagem), de modo que a fusão dentro da rede explore o ganho que o *stacking* demonstrou ser possível.

### 2.5 Análise de discordâncias entre o modelo e a avaliação do especialista

As seções anteriores perguntam se o modelo acerta. Esta seção pergunta outra coisa: **quando o modelo erra, a avaliação humana tinha a informação que faltou a ele?** Para isso, foram cruzados os erros do 3.f com o BI-RADS do radiologista e com o experimento de forma e textura. Todas as análises usam as previsões da validação cruzada, em que cada imagem é prevista por um modelo que não a viu no treino. Nenhum modelo foi retreinado.

**a) Falsos negativos com escore muito baixo.** Foram selecionadas as imagens **malignas** às quais o 3.f atribuiu escore **inferior a 0,1**. São os casos que ele classificou como benignos com alta confiança: **63 imagens**, de **49 pacientes** (46 delas são carcinoma ductal invasivo).

| BI-RADS do radiologista | Imagens malignas com escore do 3.f < 0,1 |
|:--|:--:|
| 2 | 7 |
| 3 | 15 |
| 4 | 36 |
| 5 | 5 |
| **Total** | **63** |

**b) Esses erros dependem da geometria da lesão.** O experimento de forma e textura (`experimento_3f_forma_textura.py`, 5 folds, sem retreino) mostrou que o 3.f decide principalmente pelo formato da lesão: usando só a silhueta, a AUC cai pouco, de 0,929 para 0,909. Cruzando esse experimento com as 63 falhas, **47 delas (74,6%)** também recebem escore abaixo de 0,5 quando o modelo vê apenas a silhueta. Entre as **470 malignas que o 3.f detecta** (escore ≥ 0,5), isso acontece com só **5,3%**. Nas benignas, acontece com **81,5%**. As lesões perdidas também são menores: a mediana da área relativa (área do retângulo da lesão dividida pela área da imagem) é **0,084**, contra **0,168** nas malignas detectadas e **0,064** nas benignas. Ou seja, **as malignas que o modelo descarta com confiança têm tamanho e contorno parecidos com os de lesões benignas**. Como o modelo depende sobretudo da forma, ele não tem como separá-las.

**c) Complementaridade entre modelo e especialista.** Das 63 falhas, **41 (65,1%)** receberam BI-RADS 4 ou 5. Nesses casos, o radiologista indicou investigação em lesões que o modelo descartou com confiança. Em **32 dessas 41**, a silhueta também parecia benigna para o modelo. Isso sugere que o radiologista usou informação que vai além do contorno, mas a análise não mostra qual. As outras **22 (34,9%)** receberam BI-RADS 2 ou 3, e nesses casos modelo e radiologista falharam juntos. No sentido contrário, a complementaridade é bem menor. Entre as **41 imagens malignas** com BI-RADS 2 ou 3, o 3.f classificou apenas **4** como malignas. **O especialista recupera muito mais erros do modelo do que o modelo recupera erros do especialista.**

**d) Relação com o ganho do *stacking*.** A combinação 3.f + BI-RADS por regressão logística superou o 3.f nos cinco folds (AUC 0,929 → 0,946; Seção 2.4). O cruzamento dos erros é **compatível** com esse ganho: há um grupo de malignas em que o modelo erra com confiança e o BI-RADS aponta suspeita. Isso mostra que existe **potencial de complementaridade**. No entanto, **não demonstra, sozinho, o mecanismo responsável pelo ganho**. A AUC depende da ordenação de todas as 1.875 imagens, e não só das 63 falhas. Além disso, a regressão logística também altera a posição das benignas com BI-RADS alto. Para atribuir o ganho a esse grupo, seria preciso medir a mudança de *ranking* imagem a imagem, antes e depois do *stacking*.

**Ressalvas.** (1) **BI-RADS 4 é uma categoria ampla.** Ela abrange desde lesões de baixa até alta suspeita, e **284 das 1.268 imagens benignas (22,4%)** também receberam BI-RADS ≥ 4. Assim, BI-RADS 4 indica que o radiologista pediu investigação, e não que ele identificou a malignidade. (2) **A versão "só silhueta" foi prevista pelo mesmo modelo, sem retreino.** Por isso, é esperado que ela concorde com o escore original. O dado informativo é a diferença entre os grupos (74,6% contra 5,3%), e não a concordância em si. A silhueta também mantém o brilho médio e a proporção do recorte (ver `resultados/experimento_3f_forma_textura.csv`). (3) **A análise é descritiva e conta imagens.** As duas vistas da mesma lesão tendem a receber escores parecidos, então os casos não são independentes, e nenhum teste de significância foi aplicado.

**Questão que fica para o artigo.** Até aqui, a pergunta era se o modelo acerta pelos motivos certos. Esta análise abre outra: **quando o modelo falha, que informação da avaliação humana pode complementar a decisão dele?** Os dados indicam que o 3.f é mais frágil nas lesões malignas pequenas e de contorno benigno, e que justamente aí o radiologista costuma pedir investigação. Isso reforça o enquadramento do sistema como **apoio ao especialista**, e não como substituto.

---

## 3. Possíveis melhorias de treino

### 3.1 Redução do desvio padrão

O desvio padrão da acurácia e do AUC é cerca de **duas a três vezes maior que o reportado no artigo no caso do 3.e** (acurácia ≈ 2,6× e AUC ≈ 2,1×); no **3.f** a razão cai para ≈ 1,4× no AUC e ≈ 2× na acurácia. Possíveis causas, ainda não verificadas experimentalmente:

- **Menor número de épocas** (20 contra 100);
- **Otimizador diferente** (Adam contra SGD com momentum);
- **Ausência de seleção do melhor modelo** (usamos a última época; o artigo usa a menor perda de validação), o que torna o resultado sensível a oscilações das últimas épocas;
- **Menos dados de treino por fold.** O nosso esquema reserva **um fold inteiro (20%)** para validação, de modo que cada modelo treina com apenas 3/5 (**60%**) das imagens. O artigo mantém os 4 folds restantes como *pool* de treino e aplica um *hold-out* **80/20 dentro desse pool** (≈ 64% treino e ≈ 16% validação do total), treinando portanto com ~4 p.p. mais dados. Menos dados de treino também elevam a variância entre folds.

### 3.2 Estudo de ablação (prioridade)

Para isolar a contribuição de cada componente, propõe-se treinar variações que alterem **um fator por vez**, todas com **20 épocas**, para que o número de épocas deixe de ser um fator de confusão. Os modelos opcionais 3.f e 3.g **não** servem para esse fim: eles alteram simultaneamente recorte, número de canais e estratégia de entrada, além de acrescentarem o BI-RADS (no caso do 3.g), de modo que seus ganhos não podem ser atribuídos a um fator isolado. Por isso a ablação é apresentada com nomes próprios (Ab1–Ab3), distintos dos modelos já treinados:

| Ablação | ROI | Fine-tuning | class_weight | Comparar com | Efeito isolado |
|:--|:--:|:--:|:--:|:--|:--|
| 3.c′ (3.c com 20 épocas) | Não | Não | Não | 3.c | Número de épocas |
| Ab1 | Sim | Não | Não | 3.c′ | ROI |
| Ab2 | Sim | Sim | Não | Ab1 / 3.e | Fine-tuning / class_weight |
| Ab3 | Não | Sim | Sim | 3.e | ROI (com fine-tuning) |

### 3.3 Melhorias de otimização

- **Agendador de learning rate** (ex.: ReduceLROnPlateau) e **early stopping** pela perda de validação;
- **Seleção do modelo pela menor perda de validação** (ex.: ModelCheckpoint), em vez da última época;
- **Aumento do número de épocas**, com paciência para convergência;
- **Ajuste do limiar de decisão** no conjunto de validação (em vez de fixo em 0,5), otimizando o compromisso entre sensibilidade e especificidade — particularmente relevante em triagem oncológica, em que um falso negativo é mais custoso que um falso positivo. Caso concreto: o 3.f tem sensibilidade **0,774**, *inferior* à do 3.e (0,796), apesar de AUC **maior** (0,929 contra 0,907). Como o AUC mede a qualidade do *ranking* independentemente do limiar, isso indica que o 3.f não está sendo usado no seu melhor ponto de corte — um limiar ajustado na validação poderia elevar a sensibilidade sem sacrificar muito a especificidade;
- **Aplicar class_weight também aos modelos 3.a–3.d**, para uma comparação justa com o 3.e.

### 3.4 Melhorias de entrada e arquitetura

- **Padronizar a entrada de todos os modelos** com o recorte por *bounding box* em 224×224 e os 3 canais (protocolo do artigo), hoje usados apenas no 3.f/3.g — isto é, estender esse pré-processamento à linhagem 3.a–3.d, que ainda usa 256×256 com fundo zerado;
- Avaliação de **EfficientNet, DenseNet com fine-tuning e ViT**, uma vez que a DenseNet congelada foi a pior e não se pode concluir sobre seu potencial com fine-tuning;
- **Ensemble** das previsões dos melhores modelos;
- Para um cenário realista, substituir a máscara verdadeira por uma **máscara predita** por um modelo de segmentação.

### 3.5 Validação estatística

- Completar as **comparações par a par não testadas** (3.a vs 3.b, 3.b vs 3.c/3.d e 3.c vs 3.d), ajustando a correção de Bonferroni ao novo número de comparações;
- Tratar a **dependência entre vistas da mesma lesão**: agregar as previsões por paciente (ex.: média das probabilidades das duas vistas) antes do McNemar, ou estimar a variabilidade por **bootstrap por paciente**;
- Comparar AUCs com o **teste de DeLong**, que considera a curva ROC inteira e não apenas o limiar 0,5;
- Reportar **intervalos de confiança de 95%** das métricas, além da média ± desvio padrão.
