# Passo a Passo – Executar o Projeto no Google Colab (com Drive)

Este guia explica como:
1. Preparar a estrutura de arquivos no seu Google Drive.
2. Subir scripts, metadados e imagens brutas dos bancos BUS-BRA e Breast-LesionsUSG.
3. Rodar todos os scripts do item 1 (organização → EDA → qualidade → pré-processamento) na ordem correta, usando uma única sessão do Colab.

---

## 1. Estrutura de pastas para criar no Google Drive

No seu Google Drive, crie uma pasta (ex.: `MyDrive/projeto_bus/`) com a seguinte estrutura:

```
Meu Drive/
└── projeto_bus/
    ├── scripts/                           ← todos os .py do projeto
    │   ├── common_utils.py
    │   ├── eda_utils.py
    │   ├── quality_utils.py
    │   ├── preprocess_utils.py
    │   ├── organizar_bus_bras.py
    │   ├── organizar_breast_lesions.py
    │   ├── eda_bus_bra.py
    │   ├── eda_breast_lesions_usg.py
    │   ├── eda_combined.py
    │   ├── quality_bus_bra.py
    │   ├── quality_breast_lesions_usg.py
    │   ├── quality_combined.py
    │   ├── preprocess_bus_bra.py
    │   ├── preprocess_breast_lesions_usg.py
    │   └── preprocess_combined_eval.py
    │
    └── data/
        ├── BUSBRA/                        ← banco BUS-BRA bruto
        │   ├── bus_data.csv
        │   ├── 5-fold-cv.csv
        │   ├── 10-fold-cv.csv
        │   ├── Images/                    ← imagens originais (PNG/JPG)
        │   └── Masks/                     ← máscaras binárias (conforme dataset)
        │
        └── Breast-Lesion/                 ← banco Breast-LesionsUSG bruto
            ├── BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx   ← planilha clínica (nome real do dataset)
            ├── Dataset_Breast_lesions_information.csv
            └── Images/                                ← imagens + máscaras (conforme dataset)
```

> Observação: mantenha os nomes de arquivos CSV/XLSX e de subpastas exatamente como você baixou os bancos. Os scripts organizadores (`organizar_bus_bras.py`, `organizar_breast_lesions.py`) já estão ajustados para a estrutura padrão de cada dataset.

---

## 2. Células do Colab – cole este código na ordem

Abra um notebook novo no Colab e adicione as células abaixo.

### Célula 1 – Montar o Google Drive e apontar para a pasta do projeto

```python
from google.colab import drive
drive.mount('/content/drive')

# Caminho ABSOLUTO para a pasta do projeto (ajuste se necessário)
PROJ = "/content/drive/MyDrive/projeto_bus"

import os
assert os.path.isdir(PROJ), f"Pasta do projeto não encontrada: {PROJ}"
print("OK – pasta do projeto localizada em:", PROJ)
```

### Célula 2 – Instalar dependências do Python

```bash
!pip install -q pandas numpy matplotlib seaborn scipy opencv-python Pillow openpyxl
```

### Célula 3 – Ir para a pasta do projeto e listar os scripts

```python
import os
os.chdir(PROJ)
print("Diretório atual:", os.getcwd())
print("\nScripts disponíveis em scripts/:")
for f in sorted(os.listdir("scripts")):
    print(" -", f)
```

### Célula 4 – Verificar se os dados brutos existem

```python
import os
from pathlib import Path

pasta_busbra = Path(PROJ) / "data" / "BUSBRA"
pasta_breast = Path(PROJ) / "data" / "Breast-Lesion"

print("=" * 60)
print("BUS-BRA")
print("=" * 60)
print("Existe:", pasta_busbra.exists())
print("  - bus_data.csv:", (pasta_busbra / "bus_data.csv").exists())
print("  - pasta Images (imagens):", (pasta_busbra / "Images").exists())
print("  - pasta Masks (máscaras):", (pasta_busbra / "Masks").exists())
# Contagem rapida de arquivos PNG/JPG nas pastas de imagem e mascara do BUS-BRA
if (pasta_busbra / "Images").exists():
    arqs_img_bus = list((pasta_busbra / "Images").glob("*"))
    print(f"       (qtde imagens): {len(arqs_img_bus)}")
if (pasta_busbra / "Masks").exists():
    arqs_mask_bus = list((pasta_busbra / "Masks").glob("*"))
    print(f"       (qtde mascaras): {len(arqs_mask_bus)}")

print()
print("=" * 60)
print("Breast-LesionsUSG")
print("=" * 60)
print("Existe:", pasta_breast.exists())
print("  - pasta Images (imagens + mascaras):", (pasta_breast / "Images").exists())
# Verifica o arquivo clinico XLSX (nome oficial do dataset)
arq_xlsx = None
for candidato in [
    "BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx",
    "Breast_lesions_USG_data_FINAL.xlsx",
]:
    if (pasta_breast / candidato).exists():
        arq_xlsx = candidato
        break
if arq_xlsx:
    print(f"  - arquivo clinico XLSX: True ({arq_xlsx})")
else:
    print(f"  - arquivo clinico XLSX: False (coloque BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx em {pasta_breast})")
print("  - arquivo Dataset CSV:", (pasta_breast / "Dataset_Breast_lesions_information.csv").exists())
# Contagem de arquivos dentro de Images (imagens e mascaras NO MESMO diretorio).
# Obs.: o dataset oficial Breast-LesionsUSG NAO tem uma pasta "Masks/" separada.
# As mascaras sao identificadas pelos sufixos "_tumor.png" e "_other*.png", ao lado
# da imagem original "caseXXX.png".
if (pasta_breast / "Images").exists():
    arqs_img = sorted((pasta_breast / "Images").glob("*"))
    mascaras_tumor = [f for f in arqs_img if f.stem.lower().endswith("_tumor")]
    mascaras_other = [f for f in arqs_img if "_other" in f.stem.lower()]
    # Imagens base: arquivos que NAO sao mascaras (terminacao incomum no dataset).
    imagens_base = [
        f for f in arqs_img
        if not f.stem.lower().endswith("_tumor") and "_other" not in f.stem.lower()
    ]
    print(f"       (qtde imagens base [caseXXX.png]): {len(imagens_base)}")
    print(f"       (qtde mascaras de tumor  *_tumor.png): {len(mascaras_tumor)}")
    print(f"       (qtde mascaras outras    *_other*.png): {len(mascaras_other)}")
    print(f"       (total de arquivos na pasta Images):   {len(arqs_img)}")
    if len(arqs_img):
        print("       (exemplos):", [f.name for f in arqs_img[:6]])
```

---

## 3. Ordem de execução dos scripts (rodar UM por vez na célula seguinte)

Cada script abaixo deve ser executado em uma célula separada. Usamos **caminho ABSOLUTO**
`!python $PROJ/scripts/<nome>.py` para NÃO depender do diretório atual (evita erro
`[Errno 2] No such file or directory` mesmo que você esqueça do `cd`).

Se preferir pode usar caminhos relativos, mas certifique-se antes de rodar:
`%cd /content/drive/MyDrive/projeto_bus && !pwd`

### 3a. Organização e remoção de casos sem tumor (1a + 1b)

```bash
!python $PROJ/scripts/organizar_bus_bras.py
```

```bash
!python $PROJ/scripts/organizar_breast_lesions.py
```

> Ao final você deve ver a pasta `data/processed/` com:
>  - Por banco: `bus_bra_*.csv` e `breast_lesions_usg_*.csv` (organized / tumor_only / valid_images / data_dictionary).
>  - **Unificado (gerado automaticamente pelo `organizar_breast_lesions.py`):** `trabalho_dados_organizados.csv`, `trabalho_dados_tumor_only.csv` e `trabalho_dados_valid_images.csv`.
>
> ⚠️ **IMPORTANTE:** sempre rode os dois scripts de organização **ANTES** de qualquer script `*_combined.py` (EDA, qualidade ou pré-processamento). O `eda_combined.py` até consegue se recuperar se faltar o CSV unificado (monta a partir dos dois individuais), mas os demais dependem de artefatos produzidos na etapa 1a+1b.

### 3b. Análise exploratória bivariada (1c) – por banco e conjunto

```bash
!python $PROJ/scripts/eda_bus_bra.py
```

```bash
!python $PROJ/scripts/eda_breast_lesions_usg.py
```

```bash
!python $PROJ/scripts/eda_combined.py
```

> Os relatórios são gerados em `reports/eda/{bus_bra,breast_lesions_usg,combined}/`.

### 3c. Balanceamento (1d)
Já calculado automaticamente durante o EDA. Você pode conferir no arquivo:
```bash
!grep -A 5 "malignant" $PROJ/reports/eda/combined/*.txt | head -60
```

### 3d. Qualidade de imagem (1e) – por banco e conjunto

```bash
!python $PROJ/scripts/quality_bus_bra.py
```

```bash
!python $PROJ/scripts/quality_breast_lesions_usg.py
```

```bash
!python $PROJ/scripts/quality_combined.py
```

> Os relatórios de qualidade vão para `reports/quality/`.
> - Você verá **progresso a cada 100/50 imagens** para não parecer travado.
> - Se UMA imagem der problema de leitura (ex.: Drive lento, arquivo corrompido), o script **NÃO quebra**: marca como `flag_corrupt_image` e continua. As imagens com problema são listadas no log com `[ERRO] quality_row falhou em image_id=...`
> - Flags conhecidas: BUS-BRA pode ter ~41 imagens com `low_contrast` (baixo contraste) — isso é esperado e não impede o treino.

### 3e. Pré-processamento + avaliação (1f)

```bash
!python $PROJ/scripts/preprocess_bus_bra.py
```

```bash
!python $PROJ/scripts/preprocess_breast_lesions_usg.py
```

```bash
!python $PROJ/scripts/preprocess_combined_eval.py
```

> Pipeline executado:
> 1. Crop quadrado centrado na lesão (margem 15%).
> 2. CLAHE (clip=2, grade 8×8).
> 3. Resize + padding para 256×256 (INTER_AREA imagem, NEAREST máscara).
> 4. Normalização 0–255 uint8 por imagem.
>
> Saídas (todas vão para o seu Drive):
> - Imagens e máscaras PNG em `data/preprocessed/bus_bra/{images,masks}/` e `data/preprocessed/breast_lesions_usg/{images,masks}/`.
> - CSVs de métricas e metadados em `data/preprocessed/*/`.
> - Histogramas e relatórios em `reports/preprocessing/*/`.

---

## 4. Check-list de verificação no final

Depois de rodar todos os scripts, execute esta célula para confirmar que as saídas foram criadas:

```python
import os
from pathlib import Path
P = Path(PROJ)

checks = [
    ("CSV organizado BUS-BRA",  P / "data/processed/bus_bra_tumor_only.csv"),
    ("CSV organizado Breast",   P / "data/processed/breast_lesions_usg_tumor_only.csv"),
    ("EDA BUS-BRA",             P / "reports/eda/bus_bra/bus_bra_eda_report.txt"),
    ("EDA Breast",              P / "reports/eda/breast_lesions_usg/breast_lesions_usg_eda_report.txt"),
    ("EDA conjunto",            P / "reports/eda/combined/combined_eda_report.txt"),
    ("Qualidade BUS-BRA",       P / "reports/quality/bus_bra/bus_bra_quality_report.txt"),
    ("Qualidade Breast",        P / "reports/quality/breast_lesions_usg/breast_lesions_usg_quality_report.txt"),
    ("Qualidade conjunto",      P / "reports/quality/combined/combined_quality_report.txt"),
    ("Metricas preproc BUS",    P / "data/preprocessed/bus_bra/bus_bra_preprocessing_metrics.csv"),
    ("Metricas preproc Breast", P / "data/preprocessed/breast_lesions_usg/breast_lesions_usg_preprocessing_metrics.csv"),
    ("Relatorio preproc conj.", P / "reports/preprocessing/combined/combined_preprocessing_report.txt"),
]

print("CHECKLIST:\n")
tudo_ok = True
for rotulo, caminho in checks:
    ok = caminho.exists()
    tudo_ok = tudo_ok and ok
    print(f"[{'OK' if ok else 'FALTA'}] {rotulo}")
print("\nTodos os artefatos criados?", "SIM" if tudo_ok else "NÃO")
```

---

## 5. Dicas úteis

1. **Sessão expirou?** O Colab desconecta após inatividade. Se acontecer, re-ranque as células 1 a 3 para remontar o Drive — os arquivos permanecem salvos no Drive, então você não precisa reprocessar tudo, a menos que queira refazer.
2. **Dados já processados?** Se a pasta `data/preprocessed/` e `reports/` já existirem no Drive, os scripts sobrescrevem os arquivos (comportamento padrão).
3. **Mudar parâmetros do pré-processamento?** Edite a classe `PreprocessConfig` em `scripts/preprocess_utils.py` diretamente no Drive antes de rodar os scripts `preprocess_*.py`.
4. **Copiar para pasta local do Colab (opcional):** Para acelerar leitura/escrita, copie `data/` e `scripts/` da montagem do Drive para `/content/projeto_bus/` e rode a partir de lá. No final, copie `data/preprocessed/` e `reports/` de volta para o Drive.
