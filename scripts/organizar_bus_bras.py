#!/usr/bin/env python3
"""Script 1a + 1b - Organiza os dados do dataset BUS-BRA.

Passo a passo:
  1. Carrega bus_data.csv (metadados) + 5-fold-cv.csv + 10-fold-cv.csv.
  2. Constrói uma linha por imagem com campos padronizados:
     - caminho da imagem e da máscara + flags se existem em disco.
     - alvo binário target_malignant (0 benigno / 1 maligno) derivado de Pathology.
     - BI-RADS, histologia, device, largura/altura, lado e bbox original.
     - folds de validação cruzada (5 e 10 folds) integrados por image_id.
  3. Gera 3 arquivos principais:
     - `bus_bra_organized.csv`     = todos os registros (1875).
     - `bus_bra_tumor_only.csv`    = só registros com lesão (1875, todos têm tumor no BUS-BRA).
     - `bus_bra_valid_images.csv`  = subset com imagem e máscara existentes em disco.
  4. Salva também `bus_bra_data_dictionary.csv` com descrição das colunas.
"""

from __future__ import annotations

import csv
from pathlib import Path

from common_utils import clean_text, normalize_number_text, target_from_classification


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "BUSBRA"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

BUS_DATA_PATH = DATA_DIR / "bus_data.csv"
FOLD5_PATH = DATA_DIR / "5-fold-cv.csv"
FOLD10_PATH = DATA_DIR / "10-fold-cv.csv"

ORGANIZED_OUTPUT = PROCESSED_DIR / "bus_bra_organized.csv"
TUMOR_ONLY_OUTPUT = PROCESSED_DIR / "bus_bra_tumor_only.csv"
VALID_IMAGES_OUTPUT = PROCESSED_DIR / "bus_bra_valid_images.csv"
DICTIONARY_OUTPUT = PROCESSED_DIR / "bus_bra_data_dictionary.csv"

OUTPUT_FIELDS = [
    "case_id",
    "image_file",
    "image_id",
    "dataset",
    "classification",
    "target_malignant",
    "has_tumor",
    "birads",
    "image_path",
    "image_exists",
    "tumor_mask_file",
    "tumor_mask_path",
    "tumor_mask_exists",
    "histology",
    "device",
    "width",
    "height",
    "side",
    "bbox",
    "kfold_5",
    "valid_1",
    "valid_2",
    "valid_3",
    "valid_4",
    "valid_5",
    "kfold_10",
    "valid_1_10",
    "valid_2_10",
    "valid_3_10",
    "valid_4_10",
    "valid_5_10",
    "valid_6",
    "valid_7",
    "valid_8",
    "valid_9",
    "valid_10",
]

FOLD5_FIELD_MAP = {
    "kFold": "kfold_5",
    "valid_1": "valid_1",
    "valid_2": "valid_2",
    "valid_3": "valid_3",
    "valid_4": "valid_4",
    "valid_5": "valid_5",
}

FOLD10_FIELD_MAP = {
    "kFold": "kfold_10",
    "valid_1": "valid_1_10",
    "valid_2": "valid_2_10",
    "valid_3": "valid_3_10",
    "valid_4": "valid_4_10",
    "valid_5": "valid_5_10",
    "valid_6": "valid_6",
    "valid_7": "valid_7",
    "valid_8": "valid_8",
    "valid_9": "valid_9",
    "valid_10": "valid_10",
}

FIELD_DESCRIPTIONS = {
    "case_id": "Identificador numerico do caso clinico.",
    "image_file": "Nome do arquivo de imagem de ultrassom.",
    "image_id": "Identificador base da imagem no BUS-BRA.",
    "dataset": "Nome do dataset de origem.",
    "classification": "Classe da lesao: benign ou malignant.",
    "target_malignant": "Alvo binario do projeto: 0 para benign e 1 para malignant.",
    "has_tumor": "Indica se o registro possui lesao tumoral.",
    "birads": "Categoria BI-RADS informada no metadata.",
    "image_path": "Caminho relativo da imagem dentro do projeto.",
    "image_exists": "Indica se o arquivo de imagem foi encontrado em disco.",
    "tumor_mask_file": "Nome do arquivo de mascara tumoral.",
    "tumor_mask_path": "Caminho relativo da mascara tumoral.",
    "tumor_mask_exists": "Indica se a mascara tumoral foi encontrada em disco.",
    "histology": "Diagnostico histologico associado ao caso.",
    "device": "Equipamento de ultrassom usado na aquisicao.",
    "width": "Largura da imagem em pixels.",
    "height": "Altura da imagem em pixels.",
    "side": "Lado da mama observado no exame.",
    "bbox": "Bounding box original da lesao no BUS-BRA.",
    "kfold_5": "Fold principal do esquema de validacao cruzada em 5 folds.",
    "valid_1": "Marcador de validacao para o fold 1 do split 5-fold.",
    "valid_2": "Marcador de validacao para o fold 2 do split 5-fold.",
    "valid_3": "Marcador de validacao para o fold 3 do split 5-fold.",
    "valid_4": "Marcador de validacao para o fold 4 do split 5-fold.",
    "valid_5": "Marcador de validacao para o fold 5 do split 5-fold.",
    "kfold_10": "Fold principal do esquema de validacao cruzada em 10 folds.",
    "valid_1_10": "Marcador de validacao para o fold 1 do split 10-fold.",
    "valid_2_10": "Marcador de validacao para o fold 2 do split 10-fold.",
    "valid_3_10": "Marcador de validacao para o fold 3 do split 10-fold.",
    "valid_4_10": "Marcador de validacao para o fold 4 do split 10-fold.",
    "valid_5_10": "Marcador de validacao para o fold 5 do split 10-fold.",
    "valid_6": "Marcador de validacao para o fold 6 do split 10-fold.",
    "valid_7": "Marcador de validacao para o fold 7 do split 10-fold.",
    "valid_8": "Marcador de validacao para o fold 8 do split 10-fold.",
    "valid_9": "Marcador de validacao para o fold 9 do split 10-fold.",
    "valid_10": "Marcador de validacao para o fold 10 do split 10-fold.",
}

def read_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise FileNotFoundError(f"Arquivo nao encontrado: {path}")

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

def normalize_fold_value(value: str | None) -> str:
    text = clean_text(value)
    if not text:
        return ""
    return normalize_number_text(text)


def build_fold_lookup(path: Path, field_map: dict[str, str]) -> dict[str, dict[str, str]]:
    lookup: dict[str, dict[str, str]] = {}
    for row in read_csv_rows(path):
        image_id = clean_text(row.get("ID"))
        normalized: dict[str, str] = {}
        for source_field, output_field in field_map.items():
            if source_field == "kFold":
                normalized[output_field] = normalize_number_text(row.get(source_field))
            else:
                normalized[output_field] = normalize_fold_value(row.get(source_field))
        lookup[image_id] = normalized
    return lookup


def build_bus_row(
    raw_row: dict[str, str],
    fold5_lookup: dict[str, dict[str, str]],
    fold10_lookup: dict[str, dict[str, str]],
) -> dict[str, object]:
    image_id = clean_text(raw_row.get("ID"))
    image_file = f"{image_id}.png"
    mask_file = image_file.replace("bus_", "mask_", 1)
    classification = clean_text(raw_row.get("Pathology")).lower()

    image_rel = Path("data") / "BUSBRA" / "Images" / image_file
    mask_rel = Path("data") / "BUSBRA" / "Masks" / mask_file
    image_abs = PROJECT_ROOT / image_rel
    mask_abs = PROJECT_ROOT / mask_rel
    has_tumor = classification in {"benign", "malignant"}

    row: dict[str, object] = {
        "case_id": normalize_number_text(raw_row.get("Case")),
        "image_file": image_file,
        "image_id": image_id,
        "dataset": "BUS-BRA",
        "classification": classification,
        "target_malignant": target_from_classification(classification) if has_tumor else "",
        "has_tumor": has_tumor,
        "birads": normalize_number_text(raw_row.get("BIRADS")),
        "image_path": image_rel.as_posix(),
        "image_exists": image_abs.exists(),
        "tumor_mask_file": mask_file,
        "tumor_mask_path": mask_rel.as_posix(),
        "tumor_mask_exists": mask_abs.exists(),
        "histology": clean_text(raw_row.get("Histology")),
        "device": clean_text(raw_row.get("Device")),
        "width": normalize_number_text(raw_row.get("Width")),
        "height": normalize_number_text(raw_row.get("Height")),
        "side": clean_text(raw_row.get("Side")).lower(),
        "bbox": clean_text(raw_row.get("BBOX")),
    }

    row.update({field: "" for field in OUTPUT_FIELDS if field not in row})
    row.update(fold5_lookup.get(image_id, {}))
    row.update(fold10_lookup.get(image_id, {}))
    return row


def build_dictionary_rows() -> list[dict[str, str]]:
    return [
        {
            "dataset": "BUS-BRA",
            "type": field,
            "description": FIELD_DESCRIPTIONS.get(field, "Coluna gerada no processamento do BUS-BRA."),
        }
        for field in OUTPUT_FIELDS
    ]


def write_csv(path: Path, rows: list[dict[str, object]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    # PASSO 1: Monta lookup {image_id -> campos de fold} para 5 e 10 folds.
    fold5_lookup = build_fold_lookup(FOLD5_PATH, FOLD5_FIELD_MAP)
    fold10_lookup = build_fold_lookup(FOLD10_PATH, FOLD10_FIELD_MAP)

    # PASSO 2: Constrói uma linha organizada por imagem, unindo metadados + folds.
    organized_rows = [
        build_bus_row(raw_row, fold5_lookup, fold10_lookup)
        for raw_row in read_csv_rows(BUS_DATA_PATH)
    ]
    # PASSO 3: Filtro 1b - mantém apenas linhas com lesão.
    tumor_only_rows = [row for row in organized_rows if row["has_tumor"]]
    # PASSO 3b: Filtro final de imagens válidas (imagem e máscara existem em disco).
    valid_rows = [
        row
        for row in tumor_only_rows
        if row["image_exists"] and row["tumor_mask_exists"]
    ]

    # PASSO 4: Salva os 4 arquivos processados.
    write_csv(ORGANIZED_OUTPUT, organized_rows, OUTPUT_FIELDS)
    write_csv(TUMOR_ONLY_OUTPUT, tumor_only_rows, OUTPUT_FIELDS)
    write_csv(VALID_IMAGES_OUTPUT, valid_rows, OUTPUT_FIELDS)
    write_csv(DICTIONARY_OUTPUT, build_dictionary_rows(), ["dataset", "type", "description"])

    print(f"Organized: {len(organized_rows)} linhas -> {ORGANIZED_OUTPUT}")
    print(f"Tumor only: {len(tumor_only_rows)} linhas -> {TUMOR_ONLY_OUTPUT}")
    print(f"Valid images: {len(valid_rows)} linhas -> {VALID_IMAGES_OUTPUT}")
    print(f"Data dictionary: {DICTIONARY_OUTPUT}")


if __name__ == "__main__":
    main()
