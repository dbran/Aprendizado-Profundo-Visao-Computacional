# Item 1f — Aplicação e avaliação do pré-processamento

## 1. Objetivo do item 1f

O item 1f do trabalho solicita **aplicar e avaliar um pré-processamento, caso ele seja considerado necessário**. No notebook enxuto, o pré-processamento foi tratado como um experimento comparativo, e não como uma decisão assumida antecipadamente.

Foram avaliadas duas alternativas:

1. **Baseline:** conversão para escala de cinza, redimensionamento proporcional e preenchimento (*padding*) até 256 × 256 pixels.
2. **Variante com realce:** aplicação de CLAHE, seguida pelo mesmo redimensionamento proporcional e *padding* até 256 × 256 pixels.

O objetivo da comparação é verificar se o CLAHE aumenta o contraste das imagens. A decisão final sobre usá-lo nos modelos deverá ser baseada no desempenho obtido posteriormente durante a validação cruzada.

## 2. Por que o pré-processamento é necessário

Os dois bancos apresentam resoluções diferentes e também variação de resolução dentro de cada banco:

| Banco | Imagens com tumor | Largura mediana | Altura mediana | Resoluções distintas |
|---|---:|---:|---:|---:|
| BUS-BRA | 1.875 | 286 px | 383 px | 713 |
| Breast-Lesions-USG | 252 | 545 px | 537 px | 52 |

Redes neurais normalmente recebem tensores com dimensões fixas. Por isso, todas as imagens precisam ser convertidas para uma dimensão comum. Foi escolhida a resolução de **256 × 256 pixels**, que reduz o custo computacional sem exigir um redimensionamento excessivamente pequeno.

O redimensionamento preserva a proporção original. O espaço restante é preenchido com pixels pretos. Essa estratégia evita deformar a anatomia da imagem, o que ocorreria se largura e altura fossem forçadas diretamente para 256 × 256.

## 3. Decisão de não usar a máscara para recortar a imagem

O notebook anterior recortava a imagem ao redor da lesão utilizando a máscara manual. Essa operação não foi utilizada no baseline enxuto.

A máscara é uma anotação de referência produzida por um especialista. Se ela for usada para localizar e recortar a lesão antes do treinamento do modelo de “imagem completa”, o modelo passa a depender de uma informação que provavelmente não estará disponível durante o uso real. Isso também deixa o experimento de imagem completa metodologicamente próximo do experimento que utiliza as máscaras.

Portanto:

- o modelo de **imagem completa** deve receber a imagem completa, após redimensionamento e *padding*;
- a máscara deve ser usada separadamente no modelo solicitado para **apenas máscaras**;
- um recorte guiado pela máscara pode ser testado futuramente, mas deve ser descrito como uma variante experimental independente.

## 4. Bibliotecas utilizadas

As bibliotecas necessárias são importadas na primeira célula de código do notebook:

```python
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from PIL import Image
```

Função de cada biblioteca:

- `PIL.Image`: abertura das imagens e conversão para escala de cinza;
- `NumPy`: manipulação dos pixels, criação do *padding* e cálculo dos percentis;
- `OpenCV (cv2)`: redimensionamento e aplicação do CLAHE;
- `pandas`: organização e resumo das métricas;
- `Matplotlib` e `Seaborn`: gráficos e comparação visual.

## 5. Leitura das imagens em escala de cinza

Foi utilizada a função abaixo:

```python
def read_gray(path):
    if path is None or not Path(path).exists():
        return None
    try:
        with Image.open(path) as image:
            return np.asarray(image.convert("L"), dtype=np.uint8)
    except Exception:
        return None
```

Comandos principais:

- `Path(path).exists()`: verifica se o arquivo existe;
- `Image.open(path)`: abre a imagem;
- `image.convert("L")`: converte a imagem para um único canal em escala de cinza;
- `np.asarray(..., dtype=np.uint8)`: converte a imagem em uma matriz com valores inteiros entre 0 e 255.

O retorno `None` permite identificar arquivos ausentes ou corrompidos sem interromper a análise completa.

## 6. Redimensionamento proporcional e padding

A função usada foi:

```python
TARGET_SIZE = 256

def resize_with_padding(image, target=TARGET_SIZE):
    h, w = image.shape
    scale = target / max(h, w)
    new_h = max(1, round(h * scale))
    new_w = max(1, round(w * scale))

    interpolation = cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR
    resized = cv2.resize(
        image,
        (new_w, new_h),
        interpolation=interpolation,
    )

    canvas = np.zeros((target, target), dtype=np.uint8)
    top = (target - new_h) // 2
    left = (target - new_w) // 2
    canvas[top:top + new_h, left:left + new_w] = resized
    return canvas
```

Etapas executadas:

1. `h, w = image.shape` obtém a altura e a largura originais.
2. `scale = target / max(h, w)` calcula uma única escala para os dois eixos.
3. `new_h` e `new_w` calculam as novas dimensões sem alterar a proporção.
4. `cv2.resize(...)` redimensiona a imagem.
5. `np.zeros((256, 256))` cria uma imagem preta com a dimensão final.
6. Os valores de `top` e `left` centralizam a imagem redimensionada no quadro.
7. A atribuição ao `canvas` insere a imagem no centro do quadro preto.

Foram usados dois métodos de interpolação:

- `cv2.INTER_AREA` ao reduzir a imagem, por ser apropriado para diminuição;
- `cv2.INTER_LINEAR` ao ampliar a imagem.

## 7. Aplicação do CLAHE

CLAHE significa *Contrast Limited Adaptive Histogram Equalization*. Ele aumenta o contraste local da imagem, mas limita o realce para evitar amplificação excessiva de ruído.

A função de pré-processamento foi:

```python
def preprocess(image, use_clahe=False):
    work = image
    if use_clahe:
        work = cv2.createCLAHE(
            clipLimit=2.0,
            tileGridSize=(8, 8),
        ).apply(work)
    return resize_with_padding(work)
```

Comandos e parâmetros:

- `cv2.createCLAHE(...)`: cria o operador CLAHE;
- `clipLimit=2.0`: limita a intensidade do realce de contraste;
- `tileGridSize=(8, 8)`: divide a imagem em regiões locais de 8 × 8;
- `.apply(work)`: aplica o realce à imagem;
- `use_clahe=False`: produz o baseline sem CLAHE;
- `use_clahe=True`: produz a variante com CLAHE.

Exemplos de uso:

```python
baseline = preprocess(image, use_clahe=False)
clahe = preprocess(image, use_clahe=True)
```

## 8. Métrica utilizada para avaliar o contraste

O contraste foi resumido pelo intervalo interquartil das intensidades, ou IQR:

```python
def iqr(image):
    q1, q3 = np.percentile(image, [25, 75])
    return float(q3 - q1)
```

O comando `np.percentile(image, [25, 75])` calcula:

- `q1`: percentil 25 das intensidades;
- `q3`: percentil 75 das intensidades.

O IQR é calculado como:

```text
IQR = Q3 − Q1
```

Um IQR maior indica maior separação entre os níveis de intensidade da região central da distribuição. Essa é uma medida simples de contraste; não representa, isoladamente, melhora diagnóstica.

## 9. Aplicação a todas as imagens

O processamento foi aplicado às 2.127 imagens com tumor:

```python
prep_rows = []

for df in (bus, breast):
    for row in df.itertuples(index=False):
        image = read_gray(row.image_path)
        if image is None:
            continue

        baseline = preprocess(image, use_clahe=False)
        clahe = preprocess(image, use_clahe=True)

        prep_rows.append({
            "dataset": row.dataset,
            "image_id": row.image_id,
            "iqr_original": iqr(image),
            "iqr_resize_pad": iqr(baseline),
            "iqr_clahe_resize_pad": iqr(clahe),
            "saida_256x256": baseline.shape == (256, 256),
        })

preprocessing = pd.DataFrame(prep_rows)
```

Comandos importantes:

- `for df in (bus, breast)`: percorre os dois bancos separadamente;
- `df.itertuples(index=False)`: percorre as linhas do DataFrame;
- `preprocess(..., False)`: executa o baseline;
- `preprocess(..., True)`: executa a variante com CLAHE;
- `baseline.shape == (256, 256)`: valida a dimensão final;
- `pd.DataFrame(prep_rows)`: reúne as métricas em uma tabela.

## 10. Resumo dos resultados

Os resultados obtidos no notebook executado foram:

| Banco | n | IQR original mediano | IQR após resize/pad | IQR após CLAHE + resize/pad | Saídas 256 × 256 |
|---|---:|---:|---:|---:|---:|
| BUS-BRA | 1.875 | 51,0 | 65,0 | 86,0 | 100% |
| Breast-Lesions-USG | 252 | 42,0 | 47,0 | 73,5 | 100% |

O redimensionamento com *padding* gerou corretamente imagens de 256 × 256 em todos os casos. O CLAHE aumentou o IQR mediano nos dois bancos, indicando maior contraste de intensidade.

Esse resultado não prova que o CLAHE melhora a classificação de malignidade. O realce pode destacar a lesão, mas também pode amplificar ruído e características específicas dos equipamentos. Por isso, o efeito diagnóstico deverá ser comparado durante o treinamento dos modelos.

## 11. Geração da tabela-resumo

O resumo foi calculado com:

```python
prep_summary = (
    preprocessing.groupby("dataset")
    .agg(
        n=("image_id", "size"),
        iqr_original_mediano=("iqr_original", "median"),
        iqr_resize_pad_mediano=("iqr_resize_pad", "median"),
        iqr_clahe_mediano=("iqr_clahe_resize_pad", "median"),
        saidas_256x256_pct=(
            "saida_256x256",
            lambda x: 100 * x.mean(),
        ),
    )
    .reset_index()
)
```

Comandos usados:

- `.groupby("dataset")`: separa os resultados por banco;
- `.agg(...)`: calcula tamanho, medianas e percentual de saídas válidas;
- `.reset_index()`: transforma o agrupamento novamente em uma tabela comum.

## 12. Gráfico de comparação

As métricas foram convertidas para formato longo e exibidas em um boxplot:

```python
long_prep = preprocessing.melt(
    id_vars=["dataset", "image_id"],
    value_vars=[
        "iqr_original",
        "iqr_resize_pad",
        "iqr_clahe_resize_pad",
    ],
    var_name="etapa",
    value_name="iqr",
)

sns.boxplot(
    data=long_prep,
    x="etapa",
    y="iqr",
    hue="dataset",
    showfliers=False,
)
plt.show()
```

- `DataFrame.melt(...)` reorganiza as três medições de IQR em uma única coluna;
- `sns.boxplot(...)` compara as distribuições;
- `hue="dataset"` separa visualmente os dois bancos;
- `showfliers=False` evita que valores extremos prejudiquem a leitura da região principal do gráfico;
- `plt.show()` exibe o gráfico no notebook.

Além do gráfico quantitativo, foram exibidas imagens originais, imagens com *resize/pad* e imagens com CLAHE para inspeção visual.

## 13. Normalização para o treinamento

As imagens abertas são matrizes `uint8` no intervalo de 0 a 255. Para o treinamento, recomenda-se fazer a normalização no carregador de dados:

```python
image = image.astype("float32") / 255.0
```

O resultado fica no intervalo `[0, 1]`. Essa operação não precisa criar outra cópia permanente de todas as imagens. Ela pode ser executada dinamicamente a cada lote de treinamento.

Se for utilizada uma rede pré-treinada, deve-se verificar se sua implementação requer uma normalização específica. Nesse caso, a transformação recomendada para aquela arquitetura substitui a divisão simples por 255.

## 14. Arquivos opcionais de métricas

Por padrão, o notebook mantém os resultados dentro dele e não cria milhares de arquivos processados. Para gravar as tabelas de métricas, deve-se alterar:

```python
SAVE_TABLES = False
```

para:

```python
SAVE_TABLES = True
```

Ao executar novamente o notebook, serão gerados:

```text
data/processed_enxuto/quality_metrics.csv
data/processed_enxuto/preprocessing_comparison.csv
```

Esses arquivos guardam as métricas. As imagens originais permanecem intactas.

## 15. Conclusão do item 1f

O item 1f foi atendido por meio da aplicação e avaliação de duas alternativas de pré-processamento sobre todas as imagens válidas dos dois bancos.

A recomendação para o início da modelagem é:

1. utilizar **escala de cinza + resize proporcional + padding 256 × 256** como baseline;
2. normalizar os pixels no carregador do modelo;
3. treinar uma segunda configuração com **CLAHE + resize/pad**;
4. comparar as duas configurações usando os mesmos folds, sementes, modelos e métricas;
5. adotar CLAHE somente se ele produzir melhora consistente na validação cruzada e não prejudicar o teste externo no Breast-Lesions-USG.

Essa estratégia permite avaliar o pré-processamento de forma controlada, reproduzível e sem utilizar indevidamente as máscaras para localizar previamente a lesão.
