#!/usr/bin/env python3
"""Script 1a + 1b - Organiza os dados clínicos + imagens do dataset Breast-LesionsUSG.

Passo a passo:
  1. Lê a planilha XLSX BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx.
  2. Constrói uma linha por lesão com campos padronizados:
     - nomes de imagem / máscara (tumor e other) e flags se existem em disco.
     - clínicos (tissue_composition, signs, symptoms, BI-RADS descritores:
       shape, margin, echogenicity, posterior_features, halo, calcifications,
       skin_thickening, interpretation, verification, diagnosis, classification).
     - alvo binário target_malignant derivado de classification.
     - pixel_size_cm e age_years numéricos.
  3. Gera 4 arquivos principais + 2 clínicos (compatibilidade):
     - `breast_lesions_usg_organized.csv`     = todos os registros (256).
     - `breast_lesions_usg_tumor_only.csv`  = só lesões (252 - remove 4 normais).
     - `breast_lesions_usg_valid_images.csv` = imagens válidas (img + mask existem).
     - `breast_lesions_usg_data_dictionary.csv` = descrição das colunas.
     - `breast_lesions_usg_clinical_organized.csv` e `_tumor_only.csv` (cópias
       mantidas por compatibilidade).
  4. GERAÇÃO DOS CSVs UNIFICADOS (passo 6 interno): concatena as colunas
     comuns com `bus_bra_organized.csv`, `bus_bra_tumor_only.csv` e
     `bus_bra_valid_images.csv` para produzir:
       - `trabalho_dados_organizados.csv`
       - `trabalho_dados_tumor_only.csv`   <- entrada de eda_combined.py
       - `trabalho_dados_valid_images.csv`
     Se o BUS-BRA ainda não tiver sido rodado, funciona mesmo assim (grava
     apenas o Breast-LesionsUSG no combinado).
"""

from __future__ import annotations

import csv
import re
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

from common_utils import clean_text, normalize_number_text, target_from_classification


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "Breast-Lesion"
IMAGE_DIR = DATA_DIR / "Images"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

INPUT_XLSX = DATA_DIR / "BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx"

ORGANIZED_OUTPUT = PROCESSED_DIR / "breast_lesions_usg_organized.csv"
CLINICAL_ORGANIZED_OUTPUT = PROCESSED_DIR / "breast_lesions_usg_clinical_organized.csv"
TUMOR_ONLY_OUTPUT = PROCESSED_DIR / "breast_lesions_usg_tumor_only.csv"
CLINICAL_TUMOR_ONLY_OUTPUT = PROCESSED_DIR / "breast_lesions_usg_clinical_tumor_only.csv"
VALID_IMAGES_OUTPUT = PROCESSED_DIR / "breast_lesions_usg_valid_images.csv"
DICTIONARY_OUTPUT = PROCESSED_DIR / "breast_lesions_usg_data_dictionary.csv"

OUTPUT_FIELDS = [
    "dataset",
    "case_id",
    "image_file",
    "tumor_mask_file",
    "other_mask_file",
    "pixel_size_cm",
    "tissue_composition",
    "signs",
    "symptoms",
    "shape",
    "margin",
    "echogenicity",
    "posterior_features",
    "halo",
    "calcifications",
    "skin_thickening",
    "interpretation",
    "birads",
    "verification",
    "diagnosis",
    "classification",
    "image_id",
    "age_years",
    "age_missing",
    "has_tumor",
    "target_malignant",
    "image_path",
    "tumor_mask_path",
    "other_mask_paths",
    "image_exists",
    "tumor_mask_exists",
    "other_mask_exists",
]

FIELD_DESCRIPTIONS = {
    "dataset": "Nome do dataset de origem.",
    "case_id": "Identificador numerico do caso clinico.",
    "image_file": "Nome do arquivo principal de imagem de ultrassom.",
    "tumor_mask_file": "Nome do arquivo de mascara tumoral.",
    "other_mask_file": "Nome(s) de mascaras extras separadas por &.",
    "pixel_size_cm": "Tamanho de pixel em centimetros informado na planilha clinica.",
    "tissue_composition": "Composicao do tecido mamario observada no exame.",
    "signs": "Sinais clinicos observaveis pelo profissional.",
    "symptoms": "Sintomas relatados pela paciente.",
    "shape": "Descritor BI-RADS para forma da lesao.",
    "margin": "Descritor BI-RADS para margem da lesao.",
    "echogenicity": "Ecogenicidade descrita para a lesao.",
    "posterior_features": "Achados posteriores da lesao no ultrassom.",
    "halo": "Indicador da presenca de halo.",
    "calcifications": "Indicador da presenca de calcificacoes.",
    "skin_thickening": "Indicador de espessamento da pele.",
    "interpretation": "Interpretacao clinica resumida do caso.",
    "birads": "Categoria BI-RADS do exame.",
    "verification": "Metodo de confirmacao do caso.",
    "diagnosis": "Diagnostico histologico ou clinico do caso.",
    "classification": "Classe da lesao: benign, malignant ou normal.",
    "image_id": "Identificador base da imagem sem a extensao.",
    "age_years": "Idade da paciente em anos quando disponivel.",
    "age_missing": "Indica se a idade nao estava disponivel na planilha.",
    "has_tumor": "Indica se existe mascara tumoral associada ao caso.",
    "target_malignant": "Alvo binario do projeto: 0 para benign e 1 para malignant.",
    "image_path": "Caminho relativo da imagem dentro do projeto.",
    "tumor_mask_path": "Caminho relativo da mascara tumoral.",
    "other_mask_paths": "Caminhos relativos das mascaras extras separados por &.",
    "image_exists": "Indica se o arquivo de imagem foi encontrado em disco.",
    "tumor_mask_exists": "Indica se a mascara tumoral foi encontrada em disco.",
    "other_mask_exists": "Indica se todas as mascaras extras foram encontradas em disco.",
}

XML_NS = {"a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}

BUS_BRA_ORGANIZED = PROCESSED_DIR / "bus_bra_organized.csv"
BUS_BRA_TUMOR_ONLY = PROCESSED_DIR / "bus_bra_tumor_only.csv"
BUS_BRA_VALID = PROCESSED_DIR / "bus_bra_valid_images.csv"

COMBINED_ORGANIZED = PROCESSED_DIR / "trabalho_dados_organizados.csv"
COMBINED_TUMOR_ONLY = PROCESSED_DIR / "trabalho_dados_tumor_only.csv"
COMBINED_VALID = PROCESSED_DIR / "trabalho_dados_valid_images.csv"


def concat_csv_preserve_common_cols(
    left_csv: Path, right_rows: list[dict[str, object]], right_fields: list[str], output_csv: Path
) -> None:
    """Concatena um CSV existente (left) com uma lista de linhas (right).

    Usa a UNIAO das colunas dos dois bancos (preenchendo com "" onde a coluna
    nao existe no outro banco). Isso preserva colunas exclusivas de cada banco
    (ex.: width/height do BUS-BRA, age_years do Breast-LesionsUSG) para que a
    EDA 1c do conjunto ainda consiga testar essas variaveis continuas.
    """
    import csv as _csv

    if not left_csv.exists():
        # Caso o bus_bra ainda nao tenha sido rodado (ordem invertida), grava
        # apenas as linhas do breast. Nao quebra o pipeline.
        with output_csv.open("w", encoding="utf-8", newline="") as file:
            writer = _csv.DictWriter(file, fieldnames=right_fields)
            writer.writeheader()
            writer.writerows(right_rows)
        return

    with left_csv.open("r", encoding="utf-8", newline="") as file:
        reader = _csv.DictReader(file)
        left_fields = reader.fieldnames or []
        left_rows = list(reader)

    all_cols = list(left_fields) + [c for c in right_fields if c not in left_fields]
    merged_rows = [{c: row.get(c, "") for c in all_cols} for row in left_rows] + [
        {c: row.get(c, "") for c in all_cols} for row in right_rows
    ]
    with output_csv.open("w", encoding="utf-8", newline="") as file:
        writer = _csv.DictWriter(file, fieldnames=all_cols)
        writer.writeheader()
        writer.writerows(merged_rows)

def column_index_from_ref(cell_ref: str) -> int:
    letters = "".join(char for char in cell_ref if char.isalpha())
    index = 0
    for char in letters:
        index = (index * 26) + (ord(char.upper()) - ord("A") + 1)
    return index - 1


def load_shared_strings(xlsx_path: Path) -> list[str]:
    with ZipFile(xlsx_path) as workbook:
        root = ET.fromstring(workbook.read("xl/sharedStrings.xml"))
    shared_strings: list[str] = []
    for string_item in root.findall("a:si", XML_NS):
        text = "".join(node.text or "" for node in string_item.iterfind(".//a:t", XML_NS))
        shared_strings.append(text)
    return shared_strings


def read_cell_value(cell: ET.Element, shared_strings: list[str]) -> str:
    cell_type = cell.attrib.get("t")
    if cell_type == "inlineStr":
        return "".join(node.text or "" for node in cell.iterfind(".//a:t", XML_NS))

    value_node = cell.find("a:v", XML_NS)
    if value_node is None:
        return ""

    value = value_node.text or ""
    if cell_type == "s":
        return shared_strings[int(value)]
    return value


def read_sheet_rows(xlsx_path: Path, sheet_xml_path: str = "xl/worksheets/sheet1.xml") -> list[dict[str, str]]:
    if not xlsx_path.exists():
        raise FileNotFoundError(f"Arquivo nao encontrado: {xlsx_path}")

    shared_strings = load_shared_strings(xlsx_path)
    with ZipFile(xlsx_path) as workbook:
        sheet_root = ET.fromstring(workbook.read(sheet_xml_path))

    sheet_rows = sheet_root.findall(".//a:sheetData/a:row", XML_NS)
    dense_rows: list[list[str]] = []

    for row in sheet_rows:
        row_values: list[str] = []
        for cell in row.findall("a:c", XML_NS):
            column_index = column_index_from_ref(cell.attrib["r"])
            while len(row_values) <= column_index:
                row_values.append("")
            row_values[column_index] = read_cell_value(cell, shared_strings)
        dense_rows.append(row_values)

    if not dense_rows:
        return []

    headers = [clean_text(header) for header in dense_rows[0]]
    records: list[dict[str, str]] = []
    for row_values in dense_rows[1:]:
        padded = row_values + [""] * (len(headers) - len(row_values))
        record = {
            headers[index]: clean_text(padded[index])
            for index in range(len(headers))
            if headers[index]
        }
        records.append(record)
    return records


def split_mask_names(value: str | None) -> list[str]:
    text = clean_text(value)
    if not text:
        return []
    return [part.strip() for part in re.split(r"[&;,|]+", text) if part.strip()]


def join_relative_paths(file_names: list[str]) -> str:
    return "&".join((Path("data") / "Breast-Lesion" / "Images" / name).as_posix() for name in file_names)


def build_breast_row(raw_row: dict[str, str]) -> dict[str, object]:
    image_file = clean_text(raw_row.get("Image_filename"))
    tumor_mask_file = clean_text(raw_row.get("Mask_tumor_filename"))
    other_mask_files = split_mask_names(raw_row.get("Mask_other_filename"))
    classification = clean_text(raw_row.get("Classification")).lower()

    image_id = Path(image_file).stem if image_file else ""
    age_years = normalize_number_text(raw_row.get("Age"))
    age_missing = age_years == ""

    image_path_abs = IMAGE_DIR / image_file if image_file else None
    tumor_mask_abs = IMAGE_DIR / tumor_mask_file if tumor_mask_file else None
    other_mask_abs = [IMAGE_DIR / name for name in other_mask_files]

    image_path_rel = join_relative_paths([image_file]) if image_file else ""
    tumor_mask_path_rel = join_relative_paths([tumor_mask_file]) if tumor_mask_file else ""
    other_mask_paths_rel = join_relative_paths(other_mask_files)

    has_tumor = bool(tumor_mask_file)
    other_mask_exists = all(path.exists() for path in other_mask_abs)

    return {
        "dataset": "Breast-LesionsUSG",
        "case_id": normalize_number_text(raw_row.get("CaseID")),
        "image_file": image_file,
        "tumor_mask_file": tumor_mask_file,
        "other_mask_file": "&".join(other_mask_files),
        "pixel_size_cm": normalize_number_text(raw_row.get("Pixel_size")),
        "tissue_composition": clean_text(raw_row.get("Tissue_composition")),
        "signs": clean_text(raw_row.get("Signs")),
        "symptoms": clean_text(raw_row.get("Symptoms")),
        "shape": clean_text(raw_row.get("Shape")),
        "margin": clean_text(raw_row.get("Margin")),
        "echogenicity": clean_text(raw_row.get("Echogenicity")),
        "posterior_features": clean_text(raw_row.get("Posterior_features")),
        "halo": clean_text(raw_row.get("Halo")),
        "calcifications": clean_text(raw_row.get("Calcifications")),
        "skin_thickening": clean_text(raw_row.get("Skin_thickening")),
        "interpretation": clean_text(raw_row.get("Interpretation")),
        "birads": clean_text(raw_row.get("BIRADS")).lower(),
        "verification": clean_text(raw_row.get("Verification")),
        "diagnosis": clean_text(raw_row.get("Diagnosis")),
        "classification": classification,
        "image_id": image_id,
        "age_years": age_years,
        "age_missing": age_missing,
        "has_tumor": has_tumor,
        "target_malignant": target_from_classification(classification) if has_tumor else "",
        "image_path": image_path_rel,
        "tumor_mask_path": tumor_mask_path_rel,
        "other_mask_paths": other_mask_paths_rel,
        "image_exists": bool(image_path_abs and image_path_abs.exists()),
        "tumor_mask_exists": bool(tumor_mask_abs and tumor_mask_abs.exists()),
        "other_mask_exists": other_mask_exists,
    }


def build_dictionary_rows() -> list[dict[str, str]]:
    return [
        {
            "dataset": "Breast-LesionsUSG",
            "type": field,
            "description": FIELD_DESCRIPTIONS.get(field, "Coluna gerada no processamento do Breast-LesionsUSG."),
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
    # PASSO 1: Lê cada linha da planilha e constrói a estrutura padronizada.
    organized_rows = [build_breast_row(raw_row) for raw_row in read_sheet_rows(INPUT_XLSX)]
    # PASSO 2: Filtro 1b - apenas lesões (exclui 4 casos "normal" que não são laudo sem tumor).
    tumor_only_rows = [row for row in organized_rows if row["has_tumor"]]
    # PASSO 3: Filtro final - só imagens e máscaras existentes em disco.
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

    # PASSO 5: Cópias de compatibilidade (arquivo clínico organizado.
    shutil.copyfile(ORGANIZED_OUTPUT, CLINICAL_ORGANIZED_OUTPUT)
    shutil.copyfile(TUMOR_ONLY_OUTPUT, CLINICAL_TUMOR_ONLY_OUTPUT)

    print(f"Organized: {len(organized_rows)} linhas -> {ORGANIZED_OUTPUT}")
    print(f"Tumor only: {len(tumor_only_rows)} linhas -> {TUMOR_ONLY_OUTPUT}")
    print(f"Valid images: {len(valid_rows)} linhas -> {VALID_IMAGES_OUTPUT}")
    print(f"Data dictionary: {DICTIONARY_OUTPUT}")

    # PASSO 6: Monta os 3 CSVs unificados (trabalho_dados_*) concatenando com
    #   os arquivos correspondentes do BUS-BRA (colunas comuns apenas).
    concat_csv_preserve_common_cols(BUS_BRA_ORGANIZED, organized_rows, OUTPUT_FIELDS, COMBINED_ORGANIZED)
    concat_csv_preserve_common_cols(BUS_BRA_TUMOR_ONLY, tumor_only_rows, OUTPUT_FIELDS, COMBINED_TUMOR_ONLY)
    concat_csv_preserve_common_cols(BUS_BRA_VALID, valid_rows, OUTPUT_FIELDS, COMBINED_VALID)
    print(f"[OK] CSVs unificados (trabalho_dados_*) salvos em {PROCESSED_DIR}")


if __name__ == "__main__":
    main()
