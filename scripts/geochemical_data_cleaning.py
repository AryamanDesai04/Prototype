import pandas as pd
from pathlib import Path

# -------------------------------
# BASE PROJECT PATH (AUTO-DETECTED)
# -------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent

# -------------------------------
# FILE PATHS
# -------------------------------
RAW_DATA_PATH = BASE_DIR / "data" / "raw" / "NGCM-Stream-Sediment-Analysis-Updated.xlsx"
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"
PROCESSED_DATA_DIR.mkdir(exist_ok=True)

OUTPUT_FILE_PATH = PROCESSED_DATA_DIR / "NGCM_Stream_Sediment_Cleaned.csv"

# -------------------------------
# LOAD EXCEL DATA
# -------------------------------
try:
    print("Loading geochemical dataset...")
    df = pd.read_excel(RAW_DATA_PATH)
    print("Dataset loaded successfully.")
except FileNotFoundError:
    raise FileNotFoundError(f"File not found at path:\n{RAW_DATA_PATH}")

# -------------------------------
# BASIC DATA INSPECTION
# -------------------------------
print("\nInitial Dataset Info:")
print(df.info())

# -------------------------------
# DATA CLEANING
# -------------------------------

# 1. Standardize column names
df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)

# 2. Drop completely empty rows
df.dropna(how="all", inplace=True)

# 3. Remove duplicate rows
df.drop_duplicates(inplace=True)

# 4. Handle missing values (numerical columns only)
numeric_cols = df.select_dtypes(include="number").columns
df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())

# -------------------------------
# SAVE CLEANED DATA
# -------------------------------
df.to_csv(OUTPUT_FILE_PATH, index=False)

print("\nCleaning completed successfully.")
print(f"Cleaned data saved at:\n{OUTPUT_FILE_PATH}")
