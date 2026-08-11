# Documentation - Organização dos Dados do Trabalho

Data de atualização: 2026-08-08

## Objetivo do trabalho

Desenvolver modelos binários para determinação da malignidade de tumores a partir de imagens de ultrassom de mama usando os bancos `BUS-BRA` e `Breast-LesionsUSG`.

## O que foi implementado

- Leitura e padronização de metadados dos dois bancos em formato tabular único.
- Mapeamento entre metadados e arquivos reais de imagens e máscaras em disco.
- Criação de arquivos CSV por banco e de uma base unificada.
- Geração de arquivos específicos com casos com tumor e com imagens válidas.
- Integração do `BUS-BRA` com `bus_data.csv`, `5-fold-cv.csv` e `10-fold-cv.csv`.
- Identificação e exclusão lógica de casos sem tumor do `Breast-LesionsUSG`.
- EDA bivariado completo (variáveis × saída malignidade) para os dois bancos e conjunto.
- Avaliação de balanceamento por banco e conjunto.
- Relatório de qualidade de imagem por banco e conjunto (resolução, intensidade, gradiente, 10 flags de artefato).
- Pipeline de pré-processamento aplicado e avaliado em ambos os bancos: crop quadrado por máscara, CLAHE, resize/pad 256x256 e normalização 0-255.

## Scripts principais

### Organização (1a, 1b)
- `scripts/organizar_bus_bras.py`: organização do `BUS-BRA` + integração com `bus_data.csv`, folds e geração das bases `organized`, `tumor_only` e `valid_images`.
- `scripts/organizar_breast_lesions.py`: organização do `Breast-LesionsUSG` + mapeamento de imagens/máscaras, exclusão de casos normais (sem tumor) e geração das mesmas bases.
- As bases unificadas e dicionários de dados são geradas como efeito colateral destes dois scripts (veja `*_data_dictionary.csv` em `data/processed/`).

### EDA (1c)
- `scripts/eda_utils.py`: utilitários compartilhados de EDA (crosstabs, qui-quadrado, Mann-Whitney, plots de taxa e boxplot, salvamento de relatórios).
- `scripts/eda_bus_bra.py`: EDA 1c BUS-BRA (1875 registros tumor_only).
- `scripts/eda_breast_lesions_usg.py`: EDA 1c Breast-LesionsUSG (252 registros tumor_only).
- `scripts/eda_combined.py`: EDA 1c conjunto (harmoniza BI-RADS ex: 4a→4).

### Qualidade (1e)
- `scripts/quality_utils.py`: utilitários de qualidade de imagem (métricas por imagem, densidade de gradientes, 10 flags, plots).
- `scripts/quality_bus_bra.py`: relatório de qualidade BUS-BRA.
- `scripts/quality_breast_lesions_usg.py`: relatório de qualidade Breast-LesionsUSG.
- `scripts/quality_combined.py`: relatório de qualidade conjunto.

### Pré-processamento (1f)
- `scripts/preprocess_utils.py`: módulo com config, pipeline completo (crop por máscara com margem, CLAHE, resize/pad quadrado, normalização, métricas antes/depois).
- `scripts/preprocess_bus_bra.py`: aplica pipeline no BUS-BRA e salva imagens/máscaras/CSVs em `data/preprocessed/bus_bra/`.
- `scripts/preprocess_breast_lesions_usg.py`: aplica pipeline no Breast-LesionsUSG e salva em `data/preprocessed/breast_lesions_usg/`.
- `scripts/preprocess_combined_eval.py`: avaliação agregada antes/depois, gráficos e relatório conjunto.

## Localização atual dos dados brutos

- `BUS-BRA`: `data/BUSBRA/` com subpastas `Images/` (imagens) e `Masks/` (máscaras) + arquivos `bus_data.csv`, `5-fold-cv.csv`, `10-fold-cv.csv`.
- `Breast-LesionsUSG`: `data/Breast-Lesion/` com subpasta `Images/` (imagens E máscaras NO MESMO diretório — não existe uma pasta `Masks/` separada; as máscaras usam sufixo `*_tumor.png` e `*_other*.png`, ex.: `case001.png` → imagem, `case001_tumor.png` → máscara) + arquivo clínico XLSX e `Dataset_Breast_lesions_information.csv`.

## Critério usado para imagem válida

- `has_tumor == True`
- `image_exists == True`
- `tumor_mask_exists == True`

## Resumo - Breast-LesionsUSG

- Total de casos organizados: `256`
- Casos com tumor: `252`
- Benignos: `154` (61,1%)
- Malignos: `98` (38,9%)
- Normais: `4`
- Imagens localizadas: `256`
- Máscaras tumorais localizadas: `252`
- Imagens válidas finais: `252`
- Resolução mediana (validação qualidade): `545 × 537 px`
- Fração mediana de lesão (imagem original): `4,9%`
- Imagens com flags de qualidade: `0`

### Pré-processamento Breast-LesionsUSG
- Imagens e máscaras geradas: `252` de 252
- Tamanho final: `256 × 256 px` quadrado
- Métricas medianas (antes → depois):
  - IQR de intensidade: `42 → 72` (+30)
  - Faixa dinâmica P90: `103 → 169` (+66)
  - Desvio padrão: `32,71 → 51,65`
  - Fração de lesão: `4,9% → 27,8%`

## Resumo - BUS-BRA

- Total de casos organizados: `1875`
- Casos com tumor: `1875`
- Benignos: `1268` (67,6%)
- Malignos: `607` (32,4%)
- Normais: `0`
- Imagens localizadas: `1875`
- Máscaras tumorais localizadas: `1875`
- Imagens válidas finais: `1875`
- Resolução mediana (validação qualidade): `286 × 383 px`
- Fração mediana de lesão (imagem original): `6,2%`
- Imagens com flags de qualidade: `41` baixo contraste (2,2%); 0 demais flags

### Pré-processamento BUS-BRA
- Imagens e máscaras geradas: `1875` de 1875
- Tamanho final: `256 × 256 px` quadrado
- Métricas medianas (antes → depois):
  - IQR de intensidade: `51 → 78` (+27)
  - Faixa dinâmica P90: `120 → 176` (+56)
  - Desvio padrão: `38,70 → 54,28`
  - Fração de lesão: `6,2% → 26,0%`

## Resumo - Base unificada

- Total de linhas: `2131`
- Total com tumor: `2127`
- Total de imagens válidas: `2127`
- Benignos válidos: `1422` (66,9%)
- Malignos válidos: `705` (33,1%)

### Destaques EDA conjunto (1c)
- BI-RADS × malignidade (qui-quadrado): `chi2 ≈ 1007`, `p ≈ 4,58e-218`
- Taxa de malignidade por BI-RADS: `2=1,7%`, `3=6,2%`, `4=59,6%`, `5=95,1%`
- Dataset × malignidade: `p ≈ 0,046` (Breast-LesionsUSG com taxa levemente maior)
- Age × malignidade: associação significativa no Breast-LesionsUSG; não no BUS-BRA
- Associações contínuas (Mann-Whitney U): `size`, `pixel_size`

### Destaques qualidade conjunto (1e)
- 0 missing/corrupt, 0 máscaras vazias, 0 tiny/huge.
- BUS-BRA resolução menor, Breast-LesionsUSG maior e com menos variabilidade de contraste.

### Destaques pré-processamento conjunto (1f)
- ΔIQRmédio: `+24,0`; Δdyn(P90)médio: `+50,7`; Δstdmédio: `+14,4`; Δmask_fractionmédio: `+18 pp`

## Arquivos processados gerados

### Dados tabulares organizados (`data/processed/`)
- `data/processed/breast_lesions_usg_clinical_organized.csv`
- `data/processed/breast_lesions_usg_clinical_tumor_only.csv`
- `data/processed/breast_lesions_usg_data_dictionary.csv`
- `data/processed/breast_lesions_usg_organized.csv`
- `data/processed/breast_lesions_usg_tumor_only.csv`
- `data/processed/breast_lesions_usg_valid_images.csv`
- `data/processed/bus_bra_data_dictionary.csv`
- `data/processed/bus_bra_organized.csv`
- `data/processed/bus_bra_tumor_only.csv`
- `data/processed/bus_bra_valid_images.csv`
- `data/processed/trabalho_dados_organizados.csv`
- `data/processed/trabalho_dados_tumor_only.csv`
- `data/processed/trabalho_dados_valid_images.csv`

### Imagens e máscaras pré-processadas (`data/preprocessed/`)
- `data/preprocessed/bus_bra/images/*.png` (1875 arquivos)
- `data/preprocessed/bus_bra/masks/*_mask.png` (1875 arquivos)
- `data/preprocessed/bus_bra/preprocessing_metrics.csv`
- `data/preprocessed/bus_bra/preprocessing_metadata.csv`
- `data/preprocessed/bus_bra/preprocess_config.json`
- `data/preprocessed/breast_lesions_usg/images/*.png` (252 arquivos)
- `data/preprocessed/breast_lesions_usg/masks/*_mask.png` (252 arquivos)
- `data/preprocessed/breast_lesions_usg/preprocessing_metrics.csv`
- `data/preprocessed/breast_lesions_usg/preprocessing_metadata.csv`
- `data/preprocessed/breast_lesions_usg/preprocess_config.json`

### Relatórios e figuras (`reports/`)
#### EDA (`reports/eda/`)
- `reports/eda/bus_bra/bus_bra_eda_report.txt`, tabelas `.csv` e figuras `.png`
- `reports/eda/breast_lesions_usg/breast_lesions_usg_eda_report.txt`, tabelas `.csv` e figuras `.png`
- `reports/eda/combined/combined_eda_report.txt`, tabelas `.csv` e figuras `.png`

#### Qualidade (`reports/quality/`)
- `reports/quality/bus_bra/bus_bra_quality_report.txt`, `*_quality_per_image.csv`, `*_quality_flag_summary.csv`, figuras `.png`
- `reports/quality/breast_lesions_usg/breast_lesions_usg_quality_report.txt`, `*_quality_per_image.csv`, `*_quality_flag_summary.csv`, figuras `.png`
- `reports/quality/combined/combined_quality_report.txt`, `combined_quality_summary.csv`, `combined_quality_per_image.csv`, figuras `.png`

#### Pré-processamento (`reports/preprocessing/`)
- `reports/preprocessing/bus_bra/bus_bra_preprocessing_report.txt`, figuras de comparação de histogramas `.png`
- `reports/preprocessing/breast_lesions_usg/breast_lesions_usg_preprocessing_report.txt`, figuras `.png`
- `reports/preprocessing/combined/combined_preprocessing_report.txt`, `combined_preprocessing_metrics.csv`, figuras `.png`

## Arquivos mais importantes para treino

- `data/processed/breast_lesions_usg_valid_images.csv`
- `data/processed/bus_bra_valid_images.csv`
- `data/processed/trabalho_dados_valid_images.csv`
- Para modelos de imagem usar preferencialmente as versões pré-processadas:
  - `data/preprocessed/bus_bra/images/` + `masks/`
  - `data/preprocessed/breast_lesions_usg/images/` + `masks/`

## Como reproduzir (completo item 1)

```bash
source .venv/bin/activate
# (no Google Colab veja passo_a_passo_colab.md: basta montar o Drive e rodar os mesmos comandos com !python)

# 1a + 1b - organizar e filtrar por tumor
python scripts/organizar_bus_bras.py
python scripts/organizar_breast_lesions.py

# 1c - EDA por banco e conjunto (base unificada gerada internamente em eda_combined.py)
python scripts/eda_bus_bra.py
python scripts/eda_breast_lesions_usg.py
python scripts/eda_combined.py

# 1d - balanceamento: já calculado nos arquivos tumor_only, também disponível nos reports de EDA
# (associações_continuous e balance_by_dataset.csv em reports/eda/combined/)

# 1e - qualidade de imagem
python scripts/quality_bus_bra.py
python scripts/quality_breast_lesions_usg.py
python scripts/quality_combined.py

# 1f - pré-processar + avaliar
python scripts/preprocess_bus_bra.py
python scripts/preprocess_breast_lesions_usg.py
python scripts/preprocess_combined_eval.py
```

## Detalhe do pipeline de pré-processamento (1f)

1. **Crop quadrado por máscara com margem**: bbox da lesão → lado maior + margem de 15% ao redor → corte quadrado centrado.
2. **CLAHE**: `clip_limit=2.0`, `tile_grid_size=(8,8)` em canal de luminância.
3. **Resize + pad quadrado 256×256**:
   - Imagem: `cv2.INTER_AREA` + padding preto (`0`) centralizado.
   - Máscara: `cv2.INTER_NEAREST` + padding `0` (fundo) centralizado.
4. **Normalização por imagem**: `0–255 uint8` com mínimo e máximo da imagem.
5. **Binarização final da máscara após resize**: `>0 → 255 uint8`.

## Observações

- O `Breast-LesionsUSG` contém `4` casos normais, que ficam fora do arquivo de imagens válidas.
- O `BUS-BRA` não possui casos normais nesta versão usada no projeto; todos os `1875` registros possuem imagem e máscara.
- Este arquivo `.md` substitui a documentação anterior em `.docx` e é mais fácil de versionar e editar.
- Convenções de nomenclatura: estado neutro = `no_move`; utilitários compartilhados em `scripts/*_utils.py`.
