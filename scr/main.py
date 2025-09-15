import pandas as pd
from fastapi import FastAPI
from pathlib import Path

# --- Configuration ---
DATA_PATH = Path(__file__).parent.parent / "data" / "raw"

# --- FastAPI App Initialization ---
app = FastAPI(
    title="Logistics Control Tower API",
    description="API for serving logistics data for the control tower dashboard.",
    version="0.1.0"
)

# --- Data Loading ---
print("Loading data...")
try:
    warehouses_df = pd.read_csv(DATA_PATH / "warehouses.csv")
    trucks_df = pd.read_csv(DATA_PATH / "trucks.csv")
    shipments_df = pd.read_csv(DATA_PATH / "shipments.csv")

    # --- FIX ADDED HERE ---
    # Ensure latitude and longitude are treated as numbers (floats)
    print("Converting coordinate columns to numeric type...")
    warehouses_df['latitude'] = warehouses_df['latitude'].astype(float)
    warehouses_df['longitude'] = warehouses_df['longitude'].astype(float)
    trucks_df['latitude'] = trucks_df['latitude'].astype(float)
    trucks_df['longitude'] = trucks_df['longitude'].astype(float)
    # --- END OF FIX ---

    print("✅ Data loaded and prepared successfully!")

except FileNotFoundError as e:
    print(f"❌ Error loading data: {e}. Make sure your CSV files are in the data/raw/ directory.")
    exit()

# --- API Endpoints ---

@app.get("/")
def read_root():
    """A welcome message to confirm the API is running."""
    return {"message": "Welcome to the Logistics Control Tower API!"}

@app.get("/warehouses")
def get_warehouses():
    """Returns a list of all warehouses in JSON format."""
    return warehouses_df.to_dict(orient="records")

@app.get("/trucks")
def get_trucks():
    """Returns a list of all trucks in JSON format."""
    return trucks_df.to_dict(orient="records")

@app.get("/shipments")
def get_shipments():
    """Returns a list of all shipments in JSON format."""
    return shipments_df.to_dict(orient="records")