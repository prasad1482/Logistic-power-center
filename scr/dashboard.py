import dash
from dash import dcc, html, dash_table, Input, Output
import plotly.express as px
import pandas as pd
import requests

# --- Configuration ---
API_URL = "http://127.0.0.1:8000"
REFRESH_INTERVAL_SECONDS = 10 # How often to refresh data (in seconds)

# --- Data Fetching ---
def fetch_data(endpoint):
    """Fetches data from a specific API endpoint and returns a DataFrame."""
    try:
        response = requests.get(f"{API_URL}/{endpoint}")
        response.raise_for_status()
        data = response.json()
        return pd.DataFrame(data)
    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching data from /{endpoint}: {e}")
        return pd.DataFrame()

# --- Initialize the Dash App ---
app = dash.Dash(__name__, title="Logistics Control Tower", suppress_callback_exceptions=True)
# --- App Layout ---
app.layout = html.Div(children=[
    html.H1(children='Logistics Control Tower'),
    html.Div(id='update-status', children='Fetching latest data...'),

    # This component will trigger our auto-refresh callback
    dcc.Interval(
        id='interval-component',
        interval=REFRESH_INTERVAL_SECONDS * 1000,  # in milliseconds
        n_intervals=0
    ),

    dcc.Graph(id='asset-map'),
    
    html.H2(children='Shipments Overview'),
    html.Div(id='shipments-table-container') # We'll put the table inside this Div
])

# --- Callbacks ---

# Callback 1: Auto-refresh data and update the entire dashboard
@app.callback(
    [Output('asset-map', 'figure'),
     Output('shipments-table-container', 'children'),
     Output('update-status', 'children')],
    [Input('interval-component', 'n_intervals')]
)
def update_dashboard(n):
    """Periodically fetches data and updates the map and table."""
    print(f"Auto-refreshing data (Interval {n})...")
    
    # Fetch all data
    warehouses_df = fetch_data("warehouses")
    trucks_df = fetch_data("trucks")
    shipments_df = fetch_data("shipments")

    if warehouses_df.empty or trucks_df.empty:
        return dash.no_update, dash.no_update, "Error: Failed to fetch asset data."

    # Create the map figure
    map_center = {"lat": 20.5937, "lon": 78.9629}
    fig = px.scatter_mapbox(
        warehouses_df, lat="latitude", lon="longitude", hover_name="city",
        color_discrete_sequence=["purple"], zoom=4, center=map_center, height=600,
        custom_data=['warehouse_id'] # Add warehouse_id to the data for click events
    )
    fig.add_trace(px.scatter_mapbox(
        trucks_df, lat="latitude", lon="longitude", hover_name="truck_id",
        color_discrete_sequence=["blue"]
    ).data[0])
    fig.update_layout(mapbox_style="open-street-map", margin={"r":0,"t":0,"l":0,"b":0})

    # Create the shipments table
    shipments_table = dash_table.DataTable(
        id='shipments-table',
        columns=[{"name": i, "id": i} for i in shipments_df.columns],
        data=shipments_df.to_dict('records'),
        page_size=10,
        style_table={'overflowX': 'auto'}
    )
    
    status_message = f"Last updated: {pd.Timestamp.now(tz='Asia/Kolkata').strftime('%Y-%m-%d %H:%M:%S')}"
    
    return fig, shipments_table, status_message

# Callback 2: Filter the table when a warehouse on the map is clicked
@app.callback(
    Output('shipments-table', 'data'),
    Input('asset-map', 'clickData')
)
def filter_table_on_map_click(clickData):
    """Filters the shipments table based on the selected warehouse on the map."""
    # This prevents the callback from firing when the app first loads
    if clickData is None:
        return dash.no_update

    # Get the warehouse_id from the clicked point
    # We added 'warehouse_id' to `custom_data` in the map figure
    clicked_point_data = clickData['points'][0]
    if 'customdata' not in clicked_point_data:
        return dash.no_update # Exit if a truck or empty space was clicked
        
    warehouse_id = clicked_point_data['customdata'][0]
    print(f"Map clicked! Filtering for warehouse: {warehouse_id}")

    # Fetch all shipments again to ensure we have the full list to filter
    all_shipments_df = fetch_data("shipments")
    
    # Filter the DataFrame
    filtered_df = all_shipments_df[
        (all_shipments_df['origin_warehouse_id'] == warehouse_id) |
        (all_shipments_df['destination_warehouse_id'] == warehouse_id)
    ]

    return filtered_df.to_dict('records')

# --- Main Execution Block ---
if __name__ == '__main__':
    app.run(debug=True)