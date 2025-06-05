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

def analyze_dataset_statistics(file_path):
    """
    Analyze and print general statistics about the PV generation dataset.
    """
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

    print("=" * 60)
    print("PV GENERATION DATASET STATISTICS")
    print("=" * 60)
    
    # Basic dataset info
    print(f"Dataset file: {os.path.basename(file_path)}")
    print(f"Time range: {TIME_FROM} to {TIME_TO}")
    print(f"Total records: {len(filtered_df):,}")
    print(f"Number of households: {filtered_df['household_id'].nunique()}")
    
    # Time range in data
    print(f"Actual data range: {filtered_df['time'].min()} to {filtered_df['time'].max()}")
    time_span = filtered_df['time'].max() - filtered_df['time'].min()
    print(f"Data span: {time_span.days} days")
    
    print("\n" + "-" * 40)
    print("PV GENERATION STATISTICS")
    print("-" * 40)
    
    # Overall generation statistics
    total_generation = filtered_df[generation_col].sum()
    print(f"Total generation: {total_generation:,.2f} kWh")
    print(f"Average generation per record: {filtered_df[generation_col].mean():.4f} kWh")
    print(f"Median generation per record: {filtered_df[generation_col].median():.4f} kWh")
    print(f"Standard deviation: {filtered_df[generation_col].std():.4f} kWh")
    print(f"Minimum generation: {filtered_df[generation_col].min():.4f} kWh")
    print(f"Maximum generation: {filtered_df[generation_col].max():.4f} kWh")
    
    # Percentiles
    print(f"25th percentile: {filtered_df[generation_col].quantile(0.25):.4f} kWh")
    print(f"75th percentile: {filtered_df[generation_col].quantile(0.75):.4f} kWh")
    print(f"95th percentile: {filtered_df[generation_col].quantile(0.95):.4f} kWh")
    print(f"99th percentile: {filtered_df[generation_col].quantile(0.99):.4f} kWh")
    
    # Per household statistics if multiple households
    if filtered_df['household_id'].nunique() > 1:
        print("\n" + "-" * 40)
        print("PER HOUSEHOLD STATISTICS")
        print("-" * 40)
        
        household_stats = filtered_df.groupby('household_id')[generation_col].agg([
            'count', 'sum', 'mean', 'median', 'std', 'min', 'max'
        ]).round(4)
        
        for hid in household_stats.index:
            print(f"\nHousehold {hid}:")
            print(f"  Records: {household_stats.loc[hid, 'count']:,}")
            print(f"  Total generation: {household_stats.loc[hid, 'sum']:,.2f} kWh")
            print(f"  Average: {household_stats.loc[hid, 'mean']:.4f} kWh")
            print(f"  Median: {household_stats.loc[hid, 'median']:.4f} kWh")
            print(f"  Std dev: {household_stats.loc[hid, 'std']:.4f} kWh")
            print(f"  Min: {household_stats.loc[hid, 'min']:.4f} kWh")
            print(f"  Max: {household_stats.loc[hid, 'max']:.4f} kWh")
    
    # Check for missing or zero values
    print("\n" + "-" * 40)
    print("DATA QUALITY CHECKS")
    print("-" * 40)
    
    missing_values = filtered_df[generation_col].isna().sum()
    zero_values = (filtered_df[generation_col] == 0).sum()
    negative_values = (filtered_df[generation_col] < 0).sum()
    
    print(f"Missing values: {missing_values} ({missing_values/len(filtered_df)*100:.2f}%)")
    print(f"Zero values: {zero_values} ({zero_values/len(filtered_df)*100:.2f}%)")
    print(f"Negative values: {negative_values} ({negative_values/len(filtered_df)*100:.2f}%)")
    
    # Time series info
    time_diffs = filtered_df['time'].diff().dropna()
    if len(time_diffs) > 0:
        most_common_interval = time_diffs.mode().iloc[0] if len(time_diffs.mode()) > 0 else time_diffs.median()
        print(f"Most common time interval: {most_common_interval}")
        print(f"Time intervals range: {time_diffs.min()} to {time_diffs.max()}")
    
    # PV-specific statistics
    print("\n" + "-" * 40)
    print("PV-SPECIFIC ANALYSIS")
    print("-" * 40)
    
    # Calculate capacity factor if we have enough data
    if len(filtered_df) > 0:
        max_generation = filtered_df[generation_col].max()
        avg_generation = filtered_df[generation_col].mean()
        if max_generation > 0:
            capacity_factor = (avg_generation / max_generation) * 100
            print(f"Estimated capacity factor: {capacity_factor:.2f}%")
        
        # Peak generation hours (assuming generation > 75th percentile indicates sunlight)
        generation_threshold = filtered_df[generation_col].quantile(0.75)
        peak_hours = (filtered_df[generation_col] > generation_threshold).sum()
        print(f"Peak generation periods: {peak_hours} ({peak_hours/len(filtered_df)*100:.2f}% of time)")
        
        # No generation periods (nighttime/cloudy)
        no_generation = (filtered_df[generation_col] == 0).sum()
        print(f"No generation periods: {no_generation} ({no_generation/len(filtered_df)*100:.2f}% of time)")
    
    print("=" * 60)
    print()

if __name__ == "__main__":
    analyze_dataset_statistics(JSON_FILE_PATH)
    load_and_plot_generation_json(JSON_FILE_PATH)