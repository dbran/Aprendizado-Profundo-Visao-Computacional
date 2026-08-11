from pathlib import Path
import pandas as pd
# Organization checklist:
# 1. Load inspected BUS-BRA metadata.
# 2. Create image and mask paths.
# 3. Standardize pathology labels and create target_malignant.
# 4. Preserve BI-RADS and clinical/image metadata.
# 5. Save the organized Python-ready table.
# BI-RADS reference (breast ultrasound):
# 2: Benign — essentially 0% likelihood of malignancy.
# 3: Probably benign — <= 2% likelihood of malignancy.
# 4: Suspicious — > 2% to < 95% likelihood of malignancy.
# 5: Highly suggestive of malignancy — >= 95% likelihood of malignancy.
# Use Pathology/Histology as the binary ground-truth target (benign=0, malignant=1).
# Keep BIRADS for exploratory analysis; category 4 is not automatically malignant.

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BUS_DATA_CSV = PROJECT_ROOT / "data" / "BUSBRA" / "bus_data.csv"

bus_data = pd.read_csv(BUS_DATA_CSV)
print("Columns:", bus_data.columns.tolist())
# BUS-BRA metadata columns:
# ID, Case, Histology, Pathology, BIRADS, Device, Width, Height, Side, BBOX
organized_data = bus_data.copy()
organized_data["image_file"] = organized_data["ID"] + ".png"
organized_data["tumor_mask_file"] = organized_data["ID"].str.replace(r"^bus_", "mask_", regex=True) + ".png"
organized_data["image_path"] = organized_data["image_file"].map(lambda name: (Path("data") / "BUSBRA" / "Images" / name).as_posix())
organized_data["tumor_mask_path"] = organized_data["tumor_mask_file"].map(lambda name: (Path("data") / "BUSBRA" / "Masks" / name).as_posix())
organized_data["image_exists"] = organized_data["image_path"].map(lambda path: (PROJECT_ROOT / path).exists())
organized_data["tumor_mask_exists"] = organized_data["tumor_mask_path"].map(lambda path: (PROJECT_ROOT / path).exists())
