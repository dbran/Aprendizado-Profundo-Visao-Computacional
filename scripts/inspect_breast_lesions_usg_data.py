from pathlib import Path
from zipfile import ZipFile

import pandas as pd


SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
DATA_DIR = PROJECT_DIR / "data"

print("Script directory:", SCRIPT_DIR)
print("Project directory:", PROJECT_DIR)
print("Data directory:", DATA_DIR)

BREAST_LESION_ARCHIVE = DATA_DIR / "Breast-Lesion.zip"
print("Breast-LesionsUSG archive:", BREAST_LESION_ARCHIVE)
print("Breast-LesionsUSG archive exists:", BREAST_LESION_ARCHIVE.exists())
if not BREAST_LESION_ARCHIVE.exists():
    raise FileNotFoundError("Breast-LesionsUSG archive was not found in the data folder.")

BREAST_LESION_DIR = DATA_DIR / "Breast-Lesion"
if not BREAST_LESION_DIR.exists():
    with ZipFile(BREAST_LESION_ARCHIVE, "r") as zip_file:
        zip_file.extractall(DATA_DIR)

BREAST_CLINICAL_XLSX = BREAST_LESION_DIR / "BrEaST-Lesions-USG-clinical-data-Dec-15-2023.xlsx"
if not BREAST_CLINICAL_XLSX.exists():
    raise FileNotFoundError("Breast-LesionsUSG clinical workbook was not found.")
print("Clinical workbook:", BREAST_CLINICAL_XLSX)
clinical_data = pd.read_excel(BREAST_CLINICAL_XLSX)
print("Columns:", clinical_data.columns.tolist())
# Breast-LesionsUSG clinical columns:
# CaseID, Image_filename, Mask_tumor_filename, Mask_other_filename, Pixel_size, Age, Tissue_composition, Signs, Symptoms, Shape, Margin
# Echogenicity, Posterior_features, Halo, Calcifications, Skin_thickening, Interpretation, BIRADS, Verification, Diagnosis, Classification
