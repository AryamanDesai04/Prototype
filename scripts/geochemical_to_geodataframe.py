import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from pathlib import Path

print("Starting geospatial transformation...")

# -----------------------------------
# PROJECT ROOT DETECTION
# -----------------------------------
CURRENT_FILE = Path(__file__).resolve()

PROJECT_ROOT = None
for parent in CURRENT_FILE.parents:
    if (parent / "data" / "processed").exists():
        PROJECT_ROOT = parent
        break

if PROJECT_ROOT is None:
    raise RuntimeError("Project root not found.")

print(f"Project Root:\n{PROJECT_ROOT}")

# -----------------------------------
# LOAD CLEANED DATA
# -----------------------------------
CLEANED_DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "NGCM_Stream_Sediment_Cleaned.csv"
)

df = pd.read_csv(CLEANED_DATA_PATH)
print("Cleaned dataset loaded.")

# -----------------------------------
# CONFIRM COORDINATE COLUMNS
# -----------------------------------
df.columns = df.columns.str.lower()

if not {"x", "y"}.issubset(df.columns):
    raise ValueError("Required coordinate columns X and Y not found.")

# -----------------------------------
# CREATE GEOMETRY
# -----------------------------------
geometry = [Point(xy) for xy in zip(df["x"], df["y"])]

gdf = gpd.GeoDataFrame(df, geometry=geometry)

# -----------------------------------
# ASSIGN CRS (IMPORTANT)
# -----------------------------------
# Assumption: Indian UTM Zone 43N (common for Karnataka)
gdf.set_crs(epsg=32643, inplace=True)

print("CRS assigned: EPSG 32643 (UTM Zone 43N)")

# -----------------------------------
# SAVE GEOSPATIAL FILE
# -----------------------------------
OUTPUT_DIR = PROJECT_ROOT / "data" / "geospatial"
OUTPUT_DIR.mkdir(exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "NGCM_Stream_Sediment_Geo.gpkg"
gdf.to_file(OUTPUT_FILE, driver="GPKG")

print("GeoSpatial dataset created successfully.")
print(f"Saved at:\n{OUTPUT_FILE}")
