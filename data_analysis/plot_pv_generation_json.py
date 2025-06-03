import json
import matplotlib.pyplot as plt
import pandas as pd
import os

# Constants for filtering time range
TIME_FROM = "2023-10-28T00:00:00Z"
TIME_TO   = "2023-10-29T06:00:00Z"

# Resample interval: '1h' for hourly, '1d' for daily (or '7d'), or None to leave as-is
AGG_INTERVAL = '15min'

JSON_FILE_PATH = os.path.join(
    os.path.dirname(__file__),
    "ingest_api_generation_output.json"
)

def load_and_plot_generation_json(file_path):
    with open(file_path, 'r') as f:
        data = json.load(f)

    # Handle two different data formats
    if isinstance(data, dict) and 'data' in data:
        # Format 1 (ingest): {"data": [{"time": ..., "household_id": ..., "generation_kwh": ...}]}
        df = pd.DataFrame(data['data'])
        df['time'] = pd.to_datetime(df['time'])
        generation_col = 'generation_kwh'
    elif isinstance(data, list):
        # Format 2 (api output): [{"timestamp": ..., "pv_generation_kwh": ..., "load_consumption_kwh": ...}]
        df = pd.DataFrame(data)
        df['time'] = pd.to_datetime(df['timestamp'])
        df['household_id'] = 1  # Assign a default household_id since none provided
        generation_col = 'pv_generation_kwh'
    else:
        raise ValueError("Unsupported data format")

    # Filter by time
    tf = pd.to_datetime(TIME_FROM)
    tt = pd.to_datetime(TIME_TO)
    filtered_df = df[(df['time'] >= tf) & (df['time'] <= tt)]

    # Aggregate if requested
    if AGG_INTERVAL:
        agg_df = (
            filtered_df
            .groupby([
                'household_id',
                pd.Grouper(key='time', freq=AGG_INTERVAL)
            ])[generation_col]
            .sum()
            .reset_index()
        )
        plot_df = agg_df
    else:
        plot_df = filtered_df

    plt.figure(figsize=(12, 6))
    for hid in plot_df['household_id'].unique():
        sub = plot_df[plot_df['household_id'] == hid]
        plt.plot(
            sub['time'],
            sub[generation_col],
            marker='o',
            label=f'Household {hid}'
        )

    plt.title('Household Energy Generation Over Time')
    plt.xlabel('Time')
    plt.ylabel('Generation (kWh)')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    load_and_plot_generation_json(JSON_FILE_PATH)