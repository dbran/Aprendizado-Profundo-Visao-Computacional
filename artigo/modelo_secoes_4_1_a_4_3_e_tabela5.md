# Versão modelo — Discussão 4.1 a 4.3 (com Tabela 5)

> 06/12/2026. Atende ao **item 4 do enunciado** (comparar com a literatura, Tabela 5) e ao **item 5**
> (explicabilidade, 4.3). Os números vêm das seções de Resultados já conferidas (3.1 a 3.6) e da
> literatura da 1.2. Não há número novo do nosso lado, exceto a acurácia do 3f no teste externo
> (190 de 252 = 0,754), calculada a partir da Tabela 4 (84 VP + 106 VN).
>
> **Regra da Discussão:** aqui é o lugar de interpretar, mas sempre com o verbo do tamanho da evidência:
> "sugere", "é compatível com", "indica". "Prova" e "demonstra" só para o que foi medido com controle.

---

## 4.1 Principais achados

**[§1 — Resposta curta às três perguntas]**
Este trabalho perguntou se modelos treinados no BUS-BRA mantêm o desempenho em outro banco, como seus
erros se relacionam com a avaliação do especialista e se eles acertam pelo motivo certo. O modelo principal, o 3f, alcançou AUC de 0,922 na validação cruzada e de 0,867 no teste externo, acima da categoria BI-RADS
agrupada nos dois bancos. Seus erros se concentraram nas lesões em que o próprio especialista tem mais
dúvida (BI-RADS 4 e, no teste externo, 4b). E o motivo do acerto difere entre os modelos: o 3a, que vê a imagem inteira, não mostrou depender especificamente da lesão e carrega um sinal do
aparelho; o 3f decide em boa
parte pela forma da lesão, que é um critério do BI-RADS, mas que chega a ele pelo contorno desenhado pelo
especialista.

**[§2 — A queda no teste externo tem duas partes]**
A queda do 3f no teste externo (−0,055) foi menor que a do BI-RADS agrupado (−0,076). Isso sugere que
parte da queda não vem do modelo, e sim de o Breast-Lesions-USG ser um banco mais difícil, com mais lesões
na faixa intermediária de suspeita (BI-RADS 4: 55% contra 37% no BUS-BRA). A outra parte é uma mudança no
ponto de operação: no limiar de 0,5, a especificidade do 3f caiu de 0,918 para 0,688, e o aumento de falsos
positivos apareceu até nas lesões BI-RADS 2 e 3 (de 3,2% para 16,4%), que são claramente benignas. Esse
padrão é compatível com uma diferença de aquisição entre os bancos (aparelho, ajustes, estilo de
anotação), e não só com lesões mais difíceis. Na prática, o limiar escolhido em um banco não deveria ser
levado a outro sem recalibração.

**[§3 — Imagem e especialista se complementam]**
O 3g, que recebe o BI-RADS dentro da rede, não superou o 3f, mas a combinação externa das duas fontes
(*stacking*) alcançou 0,941 na validação cruzada e 0,911 no teste externo, com a menor queda entre os bancos entre as abordagens avaliadas nos dois. Isso sugere que o BI-RADS
traz informação que a rede não extrai da imagem, e que a limitação do 3g esteve na forma de juntar as
duas fontes, e não na falta de informação. Como o *stacking* foi proposto depois do
resultado do 3g, esse achado é exploratório. A comparação com o especialista no teste externo também deve
ser lida com cuidado, porque no Breast-Lesions-USG o próprio BI-RADS decidiu quem foi biopsiado, o que pode favorecer o
especialista (Seção 4.5).

---

## 4.2 Comparação com a literatura

**[§1 — Validação cruzada no BUS-BRA]**
No BUS-BRA, o 3f, que reproduz a entrada em três canais de Gómez-Flores et al. (2024), teve AUC de 0,929
± 0,030 na média dos folds, compatível com a da ResNet50 dos autores (0,920 ± 0,021) e com a da ResNet18
(0,931 ± 0,025) (Tabela 5). As diferenças são menores que o desvio entre folds, e os treinamentos não são
idênticos (otimizador, número de épocas e escolha do modelo final), de modo que o resultado deve ser lido
como reprodução, e não como superioridade.

**[§2 — Teste externo: o trabalho mais próximo]**
Wang (2026) treinou no BUS-BRA e testou no Breast-Lesions-USG, como nós. Nessa direção, a rede
convolucional com recorte da lesão teve AUC de cerca de 0,79, e com a imagem inteira, de cerca de 0,72. O
nosso 3f teve 0,867, e o 3a, 0,668. Os dois estudos concordam no principal: o recorte da lesão
generaliza melhor que a imagem inteira. A diferença de valores não permite dizer que um método é melhor,
porque o pré-processamento, a arquitetura, o uso da máscara como canal e a média dos cinco modelos de
fold diferem. Há também uma diferença de desenho que favorece a nossa estimativa interna como mais
conservadora: Wang tratou cada imagem do BUS-BRA como uma paciente diferente, enquanto aqui as duas vistas
da mesma paciente ficaram sempre no mesmo fold.

**[§3 — No próprio banco externo]**
Bianconi et al. (2025) relataram acurácia de 87,5% no Breast-Lesions-USG, mas treinando e testando no
próprio banco, com validação cruzada em três folds. O 3f teve acurácia de 75,4% nesse banco **sem ter
visto nenhuma imagem dele**. Os dois números respondem a perguntas diferentes (desempenho dentro do banco
× transferência para um banco novo) e não devem ser comparados diretamente; juntos, indicam quanto se
perde ao levar um modelo para outro serviço sem ajuste.

### Tabela 5 — Comparação com trabalhos que usaram os mesmos bancos

| Estudo | Treino → teste | Entrada / modelo | Métrica relatada | Nosso resultado comparável |
|---|---|---|---|---|
| Gómez-Flores et al. (2024) | BUS-BRA, 5 folds oficiais | ROI em 3 canais, ResNet18 | AUC 0,931 ± 0,025 | 3f: 0,929 ± 0,030 |
| Gómez-Flores et al. (2024) | BUS-BRA, 5 folds oficiais | ROI em 3 canais, ResNet50 | AUC 0,920 ± 0,021 | 3f: 0,929 ± 0,030 |
| Wang (2026) | BUS-BRA → Breast-Lesions-USG | ROI, CNN | AUC ≈ 0,79* | 3f: 0,867 (0,819–0,911) |
| Wang (2026) | BUS-BRA → Breast-Lesions-USG | Imagem inteira, CNN | AUC ≈ 0,72* | 3a: 0,668 (0,594–0,734) |
| Wang (2026) | BUS-BRA → Breast-Lesions-USG | ROI, ViT | AUC ≈ 0,85* | — |
| Bianconi et al. (2025) | Breast-Lesions-USG → ele mesmo (3 folds) | Atributos de textura + CNN, *ensemble* | Acurácia 87,5%† | 3f, sem treino no banco: 75,4% |

\* Valores lidos no mapa de calor da Figura 4 de Wang (2026); média de cinco sementes. † Treino e teste no
mesmo banco; não é comparável a um teste externo. Nossos valores: média ± DP dos folds (BUS-BRA) e AUC com
IC 95% por *bootstrap* (teste externo), como nas Tabelas 3 e 4.

---

## 4.3 Atalhos, explicabilidade e o papel da máscara

**[§1 — O mapa de calor não basta]**
O Grad-CAM do 3a pôs dentro da lesão a mesma fração de ativação que se esperaria ao acaso (8,2% contra
8,2% da área), e o do 3f, cuja entrada já é quase só a lesão, não conseguiu separar "olhar a lesão" de
"olhar o recorte". Isso reforça a advertência de que mapas de calor mostram onde o modelo olha, mas não o
que ele usa (GEIRHOS et al., 2020). Por isso, as conclusões desta seção vêm das intervenções na imagem
(Pistas 2 a 4), em que se retira uma informação e se mede o efeito, sempre com uma condição de comparação.

**[§2 — O 3a não depende da lesão e reconhece o aparelho]**
Apagar a lesão reduziu a AUC do 3a tanto quanto apagar uma região de controle do mesmo tamanho, nos dois
bancos, e a lesão sozinha ficou perto do acaso. O 3a, portanto, não mostrou depender especificamente da lesão: ele parece se apoiar no conjunto da
imagem. Parte desse conjunto é o aparelho. No BUS-BRA, as benignas do Toshiba
receberam o dobro de falsos positivos das do GE; um terço dessa diferença se explica por elas serem casos
mais suspeitos (mais BI-RADS 4), mas o restante, junto com o fato de a representação interna do 3a
distinguir os aparelhos (AUC 0,83) e de o excesso persistir sem a lesão, é compatível com um atalho do
tipo "aparelho com mais câncer → maligno". Com poucas benignas no Toshiba (71), esse resultado é um
indício, e não uma prova. Isso ajuda a explicar por que o 3a foi o modelo que mais caiu no teste externo
(−0,104), onde esse atalho não vale.

**[§3 — O 3f usa um critério clínico, mas desenhado por alguém]**
No 3f, a silhueta da lesão sozinha manteve quase toda a discriminação no BUS-BRA, e trocar o contorno do
especialista por uma elipse lisa fez o modelo chamar quase todos os cânceres de benignos. Isso sugere que o 3f lê a irregularidade da margem como sinal de malignidade, como o BI-RADS, e é
coerente com a AUC de 0,793 do 3b, que recebe só a máscara. O ponto delicado é a
origem dessa margem: ela não vem da imagem, e sim da máscara desenhada à mão. Contornos um pouco mais
justos, como os que outro anotador poderia fazer, já custaram sensibilidade, que é o erro mais grave. No
teste externo, o 3f dependeu menos do contorno e mais da textura. Uma hipótese, não testada aqui, é que
parte da força da forma no BUS-BRA venha do estilo de desenho das anotações desse banco, que o modelo
aprendeu junto com a anatomia.

**[§4 — Síntese]**
Restringir a entrada à lesão (3f) trocou um atalho sem sentido clínico (o aparelho) por um critério com
sentido clínico (a forma e a margem), e a taxa geral de falsos positivos deixou de diferir entre os
aparelhos. Mas esse critério depende de uma informação humana, a máscara, da mesma forma que o 3g e o
*stacking* dependem do BI-RADS. Um sistema para uso real precisaria de uma segmentação automática robusta,
e o desempenho aqui relatado deve ser entendido como o de um sistema de segunda opinião que recebe a lesão
já delimitada pelo especialista.

---

## Por que assim

1. **4.1 começa respondendo às perguntas da Introdução, na mesma ordem.** Quem lê só a Discussão sabe o
   resultado no primeiro parágrafo. Confira se as três perguntas do §1 batem com os objetivos da 1.3.
2. **4.2 compara só com quem usou os mesmos bancos.** Wen, Koshy e outros relatam AUC de 0,93 a 0,96 em
   outros bancos (BUSI, BUS-UCLM). Comparar com eles seria comparar provas diferentes. Eles ficam no
   Quadro 1 (1.2), que organiza a literatura, e não na Tabela 5, que compara números.
3. **"Reprodução, e não superioridade" (4.2 §1).** O 3f fica 0,009 acima da ResNet50 deles, mas o desvio
   entre folds é 0,030. Escrever "superou" seria um erro que a professora vai notar.
4. **4.2 §2 explica a diferença com o Wang sem atacar.** Cinco diferenças de método são listadas; nenhuma
   é declarada "a causa".
5. **4.3 sobe do mais fraco ao mais forte.** Grad-CAM (não decide) → Pista 2 (3a) → Pistas 3 e 4 (3f) →
   síntese. É a mesma ordem da 3.5 e da 3.6.
6. **A síntese da 4.3 liga com a 4.4.** "Sistema de segunda opinião" é a ponte para Implicações clínicas.

## ⚠ Para conferir antes de usar

- **Wang, Figura 4 (≈ 0,79, 0,72, 0,85):** lidos no gráfico, não no texto. Se quiser número exato, o
  texto só traz as **médias entre todos os pares de bancos** (CNN ROI 0,735 e imagem inteira 0,672,
  Tabela 3 e p. 11). Nesse caso, troque as linhas de Wang da Tabela 5 por essas médias e diga "média entre
  12 pares de bancos".
- **Bianconi 87,5%:** ainda falta confirmar no PDF (o `TODO.md` registra dúvida com 80,2%). Se não der
  tempo, tire a linha da Tabela 5 e o §3 da 4.2.
- **Acurácia do 3f no externo (75,4%)** é número novo: 84 VP + 106 VN = 190 de 252, da Tabela 4
  (sensibilidade 0,857 de 98; especificidade 0,688 de 154). Se usar, ponha também na Tabela 4.
- **"O 3a foi o que mais caiu (−0,105)"** vem da Tabela 4. Confira se a 3.2 cita o mesmo valor (lá está
  0,772 → 0,668).
- **4.1 §2, "recalibração":** é uma recomendação. Se a 4.4 já falar de limiar, deixe só em um dos dois
  lugares.
- **4.3 §4, "a taxa geral de falsos positivos deixou de diferir":** está na forma fraca de propósito
  (ver ⚠ da 3.5). Não troque por "eliminou o atalho".
- **4.4 e 4.5 (Implicações e Limitações)** ficam para o próximo arquivo. A 4.5 recebe: viés de
  verificação no Breast, duas vistas por paciente nos IC de Wilson, entradas fora da distribuição nas
  Pistas 3 e 4, máscaras do BUS-BRA desenhadas por uma única especialista (Tabela 1, Seção 2.2), sem parada antecipada, n pequeno do Toshiba, Grad-CAM só
  no fold 1, *stacking* exploratório.
