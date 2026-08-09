from pathlib import Path
from zipfile import ZipFile
import pandas as pd
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
print("Script directory:", SCRIPT_DIR)
print("Project directory:", PROJECT_DIR)
DATA_DIR = PROJECT_DIR / "data"
print("Data directory:", DATA_DIR)
BUS_BRA_ARCHIVE = DATA_DIR / "BUSBRA.zip"
print("BUS-BRA archive:", BUS_BRA_ARCHIVE)
print("BUS-BRA archive exists:", BUS_BRA_ARCHIVE.exists())
if not BUS_BRA_ARCHIVE.exists():
    raise FileNotFoundError("BUS-BRA archive was not found in the data folder.")
BUS_BRA_DIR = DATA_DIR / "BUSBRA"
if not BUS_BRA_DIR.exists():
    with ZipFile(BUS_BRA_ARCHIVE, "r") as zip_file:
        zip_file.extractall(DATA_DIR)
BUS_DATA_CSV = BUS_BRA_DIR / "bus_data.csv"
if not BUS_DATA_CSV.exists():
    raise FileNotFoundError("BUS-BRA metadata file was not found.")
print("Metadata CSV:", BUS_DATA_CSV)
bus_data = pd.read_csv(BUS_DATA_CSV)
print("Columns:", bus_data.columns.tolist())
# BUS-BRA metadata columns:
# ID, Case, Histology, Pathology, BIRADS, Device, Width, Height, Side, BBOX
REQUIRED_COLUMNS = ["ID", "Case", "Histology", "Pathology", "BIRADS", "Device", "Width", "Height", "Side", "BBOX"]
ALLOWED_BIRADS = {2, 3, 4, 5}
missing_columns = [column for column in REQUIRED_COLUMNS if column not in bus_data.columns]
if missing_columns:
    raise ValueError(f"Missing required columns: {missing_columns}")
print("Required columns check: passed")
print("Number of rows:", len(bus_data))
print("Missing values by column:")
print(bus_data.isna().sum())
print("Duplicate rows:", bus_data.duplicated().sum())
print("Unique BIRADS values:", sorted(bus_data["BIRADS"].dropna().unique().tolist()))
print("Unique Pathology values:", sorted(bus_data["Pathology"].dropna().unique().tolist()))
print("Unique Side values:", sorted(bus_data["Side"].dropna().unique().tolist()))
