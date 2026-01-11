import geopandas as gpd
import pandas as pd
import os

# ---------- CONFIG ---------- #
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DATA_FILE = os.path.join(PROJECT_ROOT, "data", "processed", "NGCM_Stream_Sediment_Cleaned.csv")
OUTPUT_FILE = os.path.join(PROJECT_ROOT, "data", "geospatial", "NGCM_Stream_Sediment_Overlay_25K.gpkg")

LAYER_PATHS = {
    "lithology": os.path.join(PROJECT_ROOT, "data", "geospatial_reference", "25K", 
                              "lithology_25k_ngdr_20250224140917945", "lithology_25k_ngdr.shp"),
    "fault": os.path.join(PROJECT_ROOT, "data", "geospatial_reference", "25K", 
                          "fault_25k_ngdr_20250224140917945", "fault_25k_ngdr_20250224140917945.shp"),
    "fold": os.path.join(PROJECT_ROOT, "data", "geospatial_reference", "25K", 
                         "fold_25k_ngdr_20250224140917945", "fold_25k_ngdr_20250224140917945.shp"),
    "dyke_line": os.path.join(PROJECT_ROOT, "data", "geospatial_reference", "25K", 
                              "dyke_line_25k_ngdr_20250224140917945", "dyke_line_25k_ngdr.shp"),
    "mine_quarry": os.path.join(PROJECT_ROOT, "data", "geospatial_reference", "25K", 
                                "mine_quarry_25k_ngdr_20250224140917945", "mine_quarry_25k_ngdr_20250224140917945.shp"),
    "mineralization": os.path.join(PROJECT_ROOT, "data", "geospatial_reference", "25K", 
                                   "mineralization_25k_ngdr_20250224141143411", "mineralization_25k_ngdr_20250224141143411.shp"),
    "oriented_structure_line": os.path.join(PROJECT_ROOT, "data", "geospatial_reference", "25K",
                                            "oriented_structure_line_25k_ngdr_20250224141143411", 
                                            "oriented_structure_line_25k_ngdr_20250224141143411.shp"),
    "oriented_structure_plane": os.path.join(PROJECT_ROOT, "data", "geospatial_reference", "25K",
                                             "oriented_structure_plane_25k_ngdr_20250224141143411",
                                             "oriented_structure_plane_25k_ngdr.shp"),
    "shear_zone": os.path.join(PROJECT_ROOT, "data", "geospatial_reference", "25K",
                               "shear_zone_25k_ngdr_20250224141143411", 
                               "shear_zone_25k_ngdr_20250224141143411.shp")
}
# ----------------------------- #

# --- Load NGCM CSV --- #
print("Loading NGCM dataset...")
ngcm_df = pd.read_csv(RAW_DATA_FILE)
print("Columns in CSV:", ngcm_df.columns)

# Adjust column names here based on your CSV
geometry = gpd.points_from_xy(ngcm_df.x, ngcm_df.y)
ngcm_gdf = gpd.GeoDataFrame(ngcm_df, geometry=geometry, crs="EPSG:32643")
print(f"NGCM dataset converted to GeoDataFrame: {ngcm_gdf.shape}\n")

# Initialize final GeoDataFrame
final_gdf = ngcm_gdf.copy()

# --- Process each layer --- #
for layer_name, layer_path in LAYER_PATHS.items():
    print(f"Loading '{layer_name}' layer from: {layer_path}")
    
    if not os.path.exists(layer_path):
        print(f"WARNING: Layer file does not exist: {layer_path}")
        continue
    
    gdf_layer = gpd.read_file(layer_path)
    
    # Reproject
    if gdf_layer.crs != final_gdf.crs:
        gdf_layer = gdf_layer.to_crs(final_gdf.crs)
    
    # Prefix all columns except geometry
    cols_to_keep = [c for c in gdf_layer.columns if c != "geometry"]
    rename_dict = {col: f"{layer_name}_{col}" for col in cols_to_keep}
    gdf_layer = gdf_layer.rename(columns=rename_dict)
    
    # Spatial join
    joined = gpd.sjoin(final_gdf, gdf_layer[list(rename_dict.values()) + ["geometry"]],
                       how="left", predicate="intersects")
    
    # Drop index_right
    if "index_right" in joined.columns:
        joined = joined.drop(columns=["index_right"])
    
    # Remove any duplicate columns
    final_gdf = joined.loc[:, ~joined.columns.duplicated()]
    
    print(f"'{layer_name}' merged successfully.\n")

# --- Save final GeoPackage --- #
os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
final_gdf.to_file(OUTPUT_FILE, driver="GPKG")
print(f"Final GeoPackage saved at: {OUTPUT_FILE}")

# ==============================
# SAVE FINAL OUTPUTS
# ==============================

OUTPUT_GPKG = r"C:\Users\Aryaman Deepak Desai\OneDrive\Documents\Projects\MiningProjectDatasets\Prototype\data\geospatial\NGCM_Stream_Sediment_Overlay_25K.gpkg"

OUTPUT_GEOJSON = r"C:\Users\Aryaman Deepak Desai\OneDrive\Documents\Projects\MiningProjectDatasets\Prototype\data\geospatial\NGCM_Stream_Sediment_Overlay_25K.geojson"

# Ensure no duplicate columns before saving
final_gdf = final_gdf.loc[:, ~final_gdf.columns.duplicated()]

# Save as GeoPackage (master file)
final_gdf.to_file(OUTPUT_GPKG, driver="GPKG")
print(f"GeoPackage saved at: {OUTPUT_GPKG}")

# Save as GeoJSON (for visualization & sharing)
final_gdf.to_file(OUTPUT_GEOJSON, driver="GeoJSON")
print(f"GeoJSON saved at: {OUTPUT_GEOJSON}")
