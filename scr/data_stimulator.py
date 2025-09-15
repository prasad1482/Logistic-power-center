import pandas as pd
import numpy as np
from faker import Faker
import os

# --- Configuration ---
# You can easily change these numbers to generate more or less data.
NUM_WAREHOUSES = 10
NUM_TRUCKS = 50
NUM_SHIPMENTS = 200
OUTPUT_DIR = "data/raw"

# Initialize Faker to generate realistic fake data
fake = Faker('en_IN') # Using Indian locale for city names

# --- Data Generation Functions ---

def generate_warehouses(num_warehouses):
    """Generates a DataFrame of warehouse data with realistic coordinates for India."""
    print("Generating warehouse data...")
    data = []
    cities = ['Ludhiana', 'Delhi', 'Mumbai', 'Chennai', 'Kolkata', 'Bengaluru', 'Hyderabad', 'Ahmedabad', 'Pune', 'Jaipur']

    for i in range(num_warehouses):
        city = cities[i % len(cities)]
        data.append({
            'warehouse_id': f'WH-{city.upper()[:3]}-{i+1:02}',
            # --- FIX: Generate coordinates within India's bounds ---
            'latitude': round(np.random.uniform(8.4, 37.6), 4), # Latitude range for India
            'longitude': round(np.random.uniform(68.7, 97.25), 4), # Longitude range for India
            'city': city,
            'capacity': np.random.randint(1000, 5000)
        })
    return pd.DataFrame(data)

def generate_trucks(num_trucks):
    """Generates a DataFrame of truck data with realistic coordinates for India."""
    print("Generating truck data...")
    data = []
    statuses = ['Idle', 'Driving', 'Maintenance']
    for i in range(num_trucks):
        data.append({
            'truck_id': f'TRUCK-{i+1:03}',
            # --- FIX: Generate coordinates within India's bounds ---
            'latitude': round(np.random.uniform(8.4, 37.6), 4), # Latitude range for India
            'longitude': round(np.random.uniform(68.7, 97.25), 4), # Longitude range for India
            'status': np.random.choice(statuses, p=[0.2, 0.7, 0.1]) 
        })
    return pd.DataFrame(data)

def generate_shipments(num_shipments, warehouses_df, trucks_df):
    """Generates a DataFrame of shipment data using existing warehouses and trucks."""
    print("Generating shipment data...")
    data = []
    statuses = ['In Transit', 'Pending', 'Delivered']
    warehouse_ids = warehouses_df['warehouse_id'].tolist()
    truck_ids = trucks_df['truck_id'].tolist()

    for i in range(num_shipments):
        origin = np.random.choice(warehouse_ids)
        destination = np.random.choice(warehouse_ids)
        # Ensure origin and destination are not the same
        while origin == destination:
            destination = np.random.choice(warehouse_ids)
            
        data.append({
            'shipment_id': f'SHIP-{1001+i}',
            'origin_warehouse_id': origin,
            'destination_warehouse_id': destination,
            'truck_id': np.random.choice(truck_ids),
            # Randomly pick a status
            'status': np.random.choice(statuses, p=[0.6, 0.3, 0.1]),
            'estimated_delivery_date': fake.future_date(end_date="+30d")
        })
    return pd.DataFrame(data)

# --- Main Execution Block ---

if __name__ == "__main__":
    # This block of code runs only when you execute the script directly
    print("Starting data simulation process...")

    # Ensure the output directory exists. If not, create it.
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Generate the data by calling our functions
    warehouses = generate_warehouses(NUM_WAREHOUSES)
    trucks = generate_trucks(NUM_TRUCKS)
    shipments = generate_shipments(NUM_SHIPMENTS, warehouses, trucks)
    
    # Define the full path for each output file
    warehouses_path = os.path.join(OUTPUT_DIR, "warehouses.csv")
    trucks_path = os.path.join(OUTPUT_DIR, "trucks.csv")
    shipments_path = os.path.join(OUTPUT_DIR, "shipments.csv")

    # Save the DataFrames to CSV files
    # index=False means we don't write the DataFrame index number into the file
    warehouses.to_csv(warehouses_path, index=False)
    trucks.to_csv(trucks_path, index=False)
    shipments.to_csv(shipments_path, index=False)
    
    print("\nSimulation complete!")
    print(f"✅ Warehouses data saved to {warehouses_path}")
    print(f"✅ Trucks data saved to {trucks_path}")
    print(f"✅ Shipments data saved to {shipments_path}")