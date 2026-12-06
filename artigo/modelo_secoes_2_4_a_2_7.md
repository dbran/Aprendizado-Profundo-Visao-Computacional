# Versão modelo — 2.4 Pré-processamento, 2.5 Partição, 2.6 Modelos e 2.7 Treinamento

> Mesmo formato dos outros modelos. **Tudo aqui foi conferido no código em 01/12/2026**:
> `bus_bra_funcoes.py`, `trabalho_parte_3.ipynb` (células 3, 4 e 6), `treino_3f_3g.py`,
> `treino_Breast_7.py`, `resultados/log_treino_3e.txt`, os `.pkl` de históricos (número de épocas) e
> `resultados/dados.csv` (tamanho dos folds). No fim do arquivo estão as **diferenças em relação ao
> esqueleto e aos slides**: leia essa parte primeiro.

---

## 2.4 Pré-processamento

**[§1 — Modelos com a imagem inteira e com a máscara (3a a 3e)]**
Para os modelos 3a a 3e, cada imagem foi convertida para escala de cinza, redimensionada diretamente
para 256 × 256 pixels e normalizada para valores entre 0 e 1. O redimensionamento direto não preserva a
proporção original, de modo que lesões de imagens retangulares ficam levemente achatadas ou alongadas.
As máscaras passaram pelo mesmo redimensionamento e foram binarizadas com limiar de 0,5. No modelo 3e,
a entrada foi a imagem multiplicada pela máscara: os pixels da lesão foram preservados e todo o tecido
ao redor foi zerado, em um único canal. Não foi aplicada equalização de contraste (CLAHE), porque a
análise de qualidade (item 1f) mostrou que o contraste das imagens já era adequado.

**[§2 — Protocolo de Gómez-Flores (3f e 3g)]**
Para os modelos 3f e 3g, reproduzimos o pré-processamento de Gómez-Flores et al. (2024). A imagem foi
recortada pelo retângulo que envolve a máscara (*bounding box*); o contraste do recorte foi esticado
entre os percentis 5 e 95 das intensidades; o maior lado foi redimensionado para 224 pixels por
interpolação bicúbica, preservando a proporção, e o lado menor foi completado por preenchimento
circular (repetição da própria imagem). A entrada final tem três canais: o recorte em cinza, o recorte
multiplicado pela máscara e a própria máscara (método de Moon et al., citado por Gómez-Flores et al.).
⚠ Conferir a referência de Moon et al. no artigo de Gómez-Flores e incluí-la nas Referências.

**[§3 — Mesmo tratamento no teste externo]**
As imagens do Breast-Lesions-USG passaram exatamente pelo mesmo pré-processamento do 3f, usando apenas a
máscara da lesão principal (`_tumor`); as máscaras de "outra lesão" presentes em sete exames não foram
usadas. Nenhum parâmetro foi recalculado com dados desse banco: os percentis do contraste são
calculados imagem a imagem, e não a partir do conjunto.

**[§4 — Ajuste para cada rede pré-treinada]**
Nos modelos com redes pré-treinadas (3c a 3g), a entrada foi reescalada para 0–255 e normalizada pela
função `preprocess_input` de cada rede, a mesma usada no treino original com o ImageNet. Nos modelos de
um canal (3c a 3e), o canal de cinza foi replicado nos três canais esperados pela rede.

> **Por que assim:** o §1 diz com franqueza que o resize deforma. É melhor você dizer do que o revisor
> descobrir. E o contraste com o §2 fica didático: o 3f preserva a proporção, o 3a não. Isso pode até
> entrar na Discussão como uma das diferenças entre os dois modelos.

---

## 2.5 Partição dos dados

**[§1 — Validação cruzada por paciente]**
O BUS-BRA foi dividido pelos cinco *folds* oficiais fornecidos pelos autores do banco, que separam os
dados por paciente: as duas imagens de uma mesma paciente (o caso de 811 das 1.064 pacientes) ficam
sempre no mesmo *fold*. Conferimos que nenhuma paciente aparece em mais de um *fold*. Cada *fold* tem
entre 365 e 385 imagens (212 a 214 pacientes).

**[§2 — Papel de cada fold em cada rodada]**
Em cada uma das cinco rodadas, um *fold* foi usado como teste, o *fold* seguinte como conjunto
de ajuste (monitoramento da perda durante o treino) e os três restantes como treino, com 1.114 a 1.144
imagens de treino por rodada. Assim, cada imagem do BUS-BRA foi avaliada exatamente uma vez como teste,
por um modelo que nunca a viu. A semente aleatória foi fixada (`set_random_seed(20)`).

**[§3 — Teste externo]**
O Breast-Lesions-USG foi usado inteiro (252 lesões) como teste externo e nunca participou do treino, do
ajuste nem de nenhuma escolha de parâmetro. Não houve cálculo prévio de tamanho amostral: o tamanho do
teste externo é o do banco disponível.

> **Por que assim:** o §1 tem a frase que o revisor mais procura ("separados por paciente") e um número
> que prova que você conferiu. O §2 resolve o ⚠ do esqueleto: a composição é teste = fold k, ajuste =
> fold k+1, treino = os outros três.

---

## 2.6 Modelos

**[§1 — Visão geral]**
Foram treinados sete modelos, organizados para responder ao enunciado e para isolar o efeito da entrada
(Tabela 2). Os modelos 3a e 3b usam a mesma rede convolucional simples, treinada do zero, uma com a
imagem inteira e outra apenas com a máscara. Os modelos 3c e 3d usam redes pré-treinadas no ImageNet
(ResNet50 e DenseNet121) com a base congelada, e apenas o classificador final é treinado. Os modelos 3e,
3f e 3g fazem ajuste fino (*fine-tuning*) das últimas 30 camadas da ResNet50 e diferem na entrada: a
lesão isolada em um canal (3e), o protocolo de três canais de Gómez-Flores (3f) e esse mesmo protocolo
somado à categoria BI-RADS (3g).

**[§2 — Arquiteturas]**
A rede simples dos modelos 3a e 3b tem três camadas convolucionais (32, 64 e 128 filtros 3 × 3, ativação
ReLU), cada uma seguida de *max pooling* 2 × 2, mais um *max pooling* adicional antes de uma camada densa
de 64 neurônios e da saída sigmoide. Nos modelos com rede pré-treinada, a base é seguida de *global
average pooling*, uma camada densa de 128 neurônios, *dropout* de 0,5 e saída sigmoide. No 3g, a
categoria BI-RADS (2, 3, 4 ou 5, em codificação *one-hot*) passa por uma camada densa de 16 neurônios e
é concatenada às 128 características da imagem; segue-se uma camada densa de 64 neurônios, *dropout* de
0,5 e a saída (fusão tardia). No teste externo, as subcategorias 4a, 4b e 4c foram agrupadas em 4.

**[§3 — Software e hardware]**
Os modelos foram implementados em Python 3.11.15 com TensorFlow 2.21.0 (Keras 3.15.1); as análises usaram
scikit-learn 1.9.1, NumPy 2.4.6, pandas 3.0.5, SciPy 1.17.1 e Pillow 12.3.0. O treino foi feito em um
computador Apple M4 Pro.

### Tabela 2 — Modelos treinados (conferida no código)

| Modelo | Entrada | Rede | Pesos iniciais | Parte treinada | Otimizador (taxa) | Épocas | Balanceamento |
|---|---|---|---|---|---|---|---|
| 3a | Imagem inteira, 256×256, 1 canal | CNN simples | Aleatórios | Toda | RMSprop (0,001)* | 10 | Não |
| 3b | Só a máscara, 256×256, 1 canal | CNN simples | Aleatórios | Toda | RMSprop (0,001)* | 10 | Não |
| 3c | Imagem inteira, 256×256 | ResNet50 | ImageNet | Só o classificador | Adam (0,001) | 10 | Não |
| 3d | Imagem inteira, 256×256 | DenseNet121 | ImageNet | Só o classificador | Adam (0,001) | 10 | Não |
| 3e | Imagem × máscara, 256×256, 1 canal | ResNet50 | ImageNet | Últimas 30 camadas + classificador | Adam (0,00001) | 20 | Pesos de classe |
| 3f | Recorte da lesão, 224×224, 3 canais | ResNet50 | ImageNet | Últimas 30 camadas + classificador | Adam (0,00001) | 20 | Pesos de classe |
| 3g | Recorte do 3f + BI-RADS | ResNet50 + ramo BI-RADS | ImageNet | Últimas 30 camadas + classificador | Adam (0,00001) | 20 | Pesos de classe |

\* O 3a e o 3b foram compilados sem otimizador explícito, e o Keras usa o RMSprop com taxa 0,001 por
padrão. Todos os modelos usam entropia cruzada binária, lote de 32 imagens e saída sigmoide.

---

## 2.7 Treinamento

**[§1 — Hiperparâmetros e aumento de dados]**
Todos os modelos foram treinados com entropia cruzada binária e lotes de 32 imagens. O número de épocas,
o otimizador e a taxa de aprendizado de cada modelo estão na Tabela 2; nos modelos com ajuste fino,
usamos taxa baixa (10⁻⁵) para não destruir os pesos aprendidos no ImageNet. Nos modelos com rede
pré-treinada (3c a 3g), aplicamos aumento de dados apenas durante o treino: espelhamento horizontal,
rotação aleatória de até ±36° e zoom de até ±10%. Os modelos 3a e 3b foram treinados sem aumento de
dados.

**[§2 — Desbalanceamento]**
Nos modelos 3e a 3g, compensamos o desbalanceamento entre benignas e malignas com pesos de classe
inversamente proporcionais à frequência de cada classe no treino de cada rodada (cerca de 0,74 para
benignas e 1,55 para malignas). Os modelos 3a a 3d foram treinados sem essa compensação.

**[§3 — Modelo final, limiar e combinação]**
Não foi usada parada antecipada: em cada rodada, o modelo avaliado é o da última época. A classificação
usa limiar fixo de 0,5 em todos os modelos, sem nenhum ajuste. No teste externo, cada imagem recebeu a
média das probabilidades dos cinco modelos treinados nas cinco rodadas (combinação simples por média).
⚠ Falta conferir no código: a regressão logística que combina o 3f com o BI-RADS (slide 14) foi
treinada fora do fold? Se essa análise entrar no artigo, ela precisa de um parágrafo aqui.

> **Por que assim:** o §3 assume, sem rodeio, que não houve parada antecipada. Isso volta nas
> Limitações e nos Trabalhos futuros, onde a sua análise de 11/11 já explica por que só aumentar as
> épocas não resolveria.

---

## ⚠ Diferenças em relação ao esqueleto e aos slides (encontradas no código)

1. **Rotação do aumento de dados: ±36°, e não ±10%.** No Keras, `RandomRotation(0.1)` significa 0,1 de
   uma volta completa (0,1 × 360° = ±36°). O zoom `RandomZoom(0.1)` é mesmo ±10%. O esqueleto, o
   `relatorio_treinos_parte3.md` e talvez os slides dizem "rotação 0,1" ou "±10%": corrigir.
2. **3a e 3b não usam Adam.** O `criar_modelo()` chama `compile()` sem otimizador, e o Keras usa RMSprop
   por padrão. Também não têm aumento de dados (ele só existe nas funções das redes pré-treinadas).
3. **A CNN simples tem quatro *max pooling*, não três.** Há dois seguidos depois da terceira
   convolução. Pode ter sido sem querer, mas o artigo descreve o que foi treinado.
4. **O 3a deforma a imagem.** A função `carregar_256()`, que preserva a proporção com bordas pretas,
   existe no código, mas o `x_3a.npy` foi gerado com `resize((256, 256))` direto (célula 3). O slide 5
   está errado, e o texto acima descreve o que aconteceu. Vale corrigir o slide se ele for reaproveitado.
5. **Épocas:** 10 no 3a a 3d e 20 no 3e a 3g (conferido no tamanho dos históricos salvos). Os arquivos
   `3c_..._10.pkl` têm "_10" no nome mesmo para modelos de 20 épocas: o nome não indica as épocas.
6. **O código de treino do 3c, 3d e 3e não está no repositório.** Só os resultados estão (o 3e tem o
   log). A Tabela 2 usa as funções de `bus_bra_funcoes.py` e o log; se você treinou com outra versão
   (no Colab, por exemplo), confira.

---

## Figura 2 — legenda sugerida (feita em 06/12, `scripts/figura2_entradas.py`)

**Figura 2.** Entrada de cada modelo para uma mesma lesão maligna do BUS-BRA (carcinoma ductal invasivo,
BI-RADS 4). (A) 3a, 3c e 3d: imagem inteira, 256 × 256 (nos modelos 3c e 3d, o canal único é replicado em
três dentro da rede). (B) 3b: só a máscara da lesão. (C) 3e: imagem multiplicada pela máscara. (D–F) 3f e
3g: uma única entrada de 224 × 224 com três canais, formada pelo recorte da lesão com contraste ajustado
(D), o recorte multiplicado pela máscara (E) e a máscara do recorte (F); o recorte é redimensionado
preservando a proporção e completado por repetição circular, por isso partes da lesão se repetem nas
bordas. O 3g recebe também a categoria BI-RADS em codificação one-hot.

Arquivo: `resultados/graficos/fig2_entradas_modelos.png`. As imagens são os próprios arrays de entrada
salvos no treino (`x_3a.npy`, `x_3b.npy`, `x_3f.npy`, `x_birads.npy`); a lesão é a mesma da Figura 9A.
Citar na 2.4 ou na 2.6 ("Figura 2").
