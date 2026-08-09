# Project to-do

## BUS-BRA

- [x] Inspect metadata quality (missing values, duplicates, BIRADS range, pathology labels)
- [x] Define validation rules (dataset schema + field normalization + fold flags + file/existence checks)
- [x] Review flagged rows (rows with missing/invalid image/mask paths are excluded from `*_valid_images.csv`)
- [x] Create the organized dataset (`bus_bra_organized.csv`, `bus_bra_tumor_only.csv`, `bus_bra_valid_images.csv`, `bus_bra_data_dictionary.csv`)
- [x] Create the binary pathology-derived target (`target_malignant`)
- [x] Exploratory analysis 1c (BI-RADS × target; device × target; side × target; histology × classification; width/height by outcome; report + tables + figures)
- [x] Quality report 1e (per-image quality metrics with `quality_utils.py`; 10 flags; reports + plots; summary resolution/contraste/lesao vaziarias)
- [x] Preprocessing 1f (mask crop + CLAHE + resize/pad 256 + normalize; images + masks + metrics + report)

## Breast-LesionsUSG

- [x] Repeat the same workflow
- [x] Inspect metadata quality (inventory columns; flags `tumor_mask_exists`, `other_mask_exists`, `image_exists`, `age_missing`)
- [x] Define validation rules (dataset schema + null normalization + row-level fields)
- [x] Review flagged rows (4 `normal` rows excluded from `*_tumor_only.csv`)
- [x] Create the organized dataset (`breast_lesions_usg_organized.csv`, `breast_lesions_usg_tumor_only.csv`, `breast_lesions_usg_valid_images.csv`, `breast_lesions_usg_data_dictionary.csv`)
- [x] Create the binary pathology-derived target (`target_malignant`)
- [x] Exploratory analysis 1c (BI-RADS × target; descritores BI-RADS × target; interpretation/diagnosis × classification; age/pixel_size by outcome; report + tables + figures)
- [x] Quality report 1e (per-image quality with `quality_utils.py`; 10 flags; reports + plots + summary resolution/contrast/tumor fraction)
- [x] Preprocessing 1f (mask crop + CLAHE + resize/pad 256 + normalize; images + masks + metrics + report)

## Conjunto (ambos os bancos)

- [x] Criar base unificada organizada (`trabalho_dados_organizados.csv`)
- [x] Criar base unificada só com tumor (`trabalho_dados_tumor_only.csv`)
- [x] Criar base unificada de imagens válidas (`trabalho_dados_valid_images.csv`)
- [x] Exploratory analysis 1c (BI-RADS harmonizado × target; dataset × target; width/height by dataset; relatórios e figuras combinados)
- [x] Quality report 1e (combined summary; combined quality per image; plots by dataset)
- [x] Preprocessing 1f (combined metrics + reports + histograms antes/depois)

## Later

- [ ] Literature review (busca e citações formais por afirmação em texto acadêmico)