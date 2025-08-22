import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import pearsonr
from pathlib import Path
import json
import sys
from datetime import datetime

class OutputCapture:
    """Class to capture print statements and save them to a file while still showing them in console."""
    
    def __init__(self, filename):
        self.filename = filename
        self.terminal = sys.stdout
        self.log_file = None
        
    def __enter__(self):
        self.log_file = open(self.filename, 'w', encoding='utf-8')
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        header = f"Load-Weather Correlation Analysis Results\nGenerated on: {timestamp}\n{'='*50}\n\n"
        self.log_file.write(header)
        self.log_file.flush()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.log_file:
            self.log_file.close()
    
    def write(self, message):
        self.terminal.write(message)
        if self.log_file:
            self.log_file.write(message)
            self.log_file.flush()
    
    def flush(self):
        self.terminal.flush()
        if self.log_file:
            self.log_file.flush()

# --- Configuration ---
DATA_FOLDER = Path(__file__).parent / "data"
OUTPUT_FOLDER = Path(__file__).parent / "results"
OUTPUT_FOLDER.mkdir(exist_ok=True)


def load_and_prepare_data(folder_path: Path) -> pd.DataFrame:
    """Loads all JSON files from a folder, processes, and aggregates them."""
    solar_file = folder_path / "ignore_weather.json"
    if not solar_file.exists():
        raise FileNotFoundError(f"Solar irradiation file 'ignore_weather.json' not found in folder '{folder_path}'.")
    print("Loading solar irradiation data from ignore_weather.json...")
    with open(solar_file, 'r') as f:
        solar_data = json.load(f)
    
    solar_df = pd.DataFrame(solar_data)
    solar_df['datetime'] = pd.to_datetime(solar_df['datetime'])
    solar_df.set_index('datetime', inplace=True)
    solar_df.rename(columns={"solarradiation": "irradiance_w_m2"}, inplace=True)
    solar_df = solar_df[['irradiance_w_m2', 'temp', 'precip']]
    
    print("Resampling weather data from hourly to 15-minute intervals...")
    solar_df_15min = solar_df.resample('15min').ffill()
    
    json_files = [f for f in folder_path.glob("*.json") if f.name != "ignore_weather.json"]
    if not json_files:
        raise FileNotFoundError("No household consumption files found.")
    print(f"{len(json_files)} household consumption files found. Loading and processing...")
    
    all_households_data = []
    for i, file_path in enumerate(json_files):
        print(f"Processing household file: {file_path.name}")
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        household_data = data.get('data', data)
        df = pd.DataFrame(household_data)
        df.rename(columns={"time": "datetime", "consumption_kwh": f"load_kwh_{i+1}"}, inplace=True)
        df['datetime'] = pd.to_datetime(df['datetime'])
        df.set_index('datetime', inplace=True)
        all_households_data.append(df[[f"load_kwh_{i+1}"]])
    
    all_households_data.append(solar_df_15min)
    full_df = pd.concat(all_households_data, axis=1)
    
    load_columns = [col for col in full_df.columns if 'load_kwh' in col]
    full_df['load_kwh_mean'] = full_df[load_columns].mean(axis=1)
    full_df['load_kw_mean'] = full_df['load_kwh_mean'] / 0.25
    
    for col in ['load_kw_mean', 'irradiance_w_m2', 'temp', 'precip']:
        full_df[col] = pd.to_numeric(full_df[col], errors='coerce')
    
    full_df.dropna(inplace=True)
    print("Data preparation completed.")
    return full_df[['load_kw_mean', 'irradiance_w_m2', 'temp', 'precip']]


def perform_overall_analysis(df: pd.DataFrame):
    """Performs overall and single-frame hourly analysis."""
    print("\n--- STEP 1: OVERALL & AGGREGATE HOURLY ANALYSIS ---")
    
    weather_vars = {'irradiance_w_m2': 'Solar Irradiance', 'temp': 'Temperature', 'precip': 'Precipitation'}
    
    print("\n[A] Overall Pearson Correlation (misleading but shown for completeness):")
    for var_name, var_label in weather_vars.items():
        corr, p_value = pearsonr(df[var_name], df['load_kw_mean'])
        print(f"  - {var_label} vs Load: r = {corr:.4f} (p={p_value:.4f})")

    print("\n[B] Hourly Correlation (Averaged over the entire dataset):")
    df['hour'] = df.index.hour
    fig, axes = plt.subplots(1, 3, figsize=(20, 6), sharey=True)
    fig.suptitle('Aggregate Hourly Pearson Correlation (Load vs Weather)', fontsize=16)
    
    for i, (var_name, var_label) in enumerate(weather_vars.items()):
        hourly_correlation = df.groupby('hour')[[var_name, 'load_kw_mean']].corr().unstack().iloc[:, 1]
        
        ax = axes[i]
        hourly_correlation.plot(kind='bar', color='skyblue', edgecolor='black', ax=ax)
        ax.set_title(f'Load vs. {var_label}')
        ax.set_xlabel('Hour of Day')
        if i == 0:
            ax.set_ylabel('Correlation Coefficient (r)')
        ax.axhline(0, color='grey', linewidth=0.8, linestyle='--')
        ax.grid(axis='y', linestyle='--', alpha=0.7)
        ax.set_ylim(-0.6, 0.6)
        ax.tick_params(axis='x', rotation=45)
    
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plot_path = OUTPUT_FOLDER / 'hourly_correlations_aggregate.png'
    plt.savefig(plot_path, dpi=300, bbox_inches='tight')
    print(f"\nAggregate hourly correlation plot saved to: {plot_path}")
    plt.close()


def perform_seasonal_hourly_analysis(df: pd.DataFrame):
    """
    Performs an hourly analysis by grouping all data by calendar month across all years.
    This is the best method to check for stable, predictable seasonal patterns.
    """
    print("\n\n" + "="*60)
    print("--- STEP 2: SEASONAL HOURLY ANALYSIS (GROUPED BY CALENDAR MONTH) ---")
    print("="*60)
    print("This analysis groups data by the calendar month (e.g., all Junes from all years together)")
    print("to create a robust, average profile for each season.")
    print("\nThis is the recommended approach to validate if a weather-based model for timeshifting is viable.")
    print("Look for consistent and strong patterns in winter/summer months and compare them.")
    print("------------------------------------------------------------------------------------\n")

    seasonal_folder = OUTPUT_FOLDER / "seasonal_analysis"
    seasonal_folder.mkdir(exist_ok=True)
    print(f"Generating seasonal analysis plots...")
    print(f"Plots will be saved in: {seasonal_folder}\n")

    weather_vars = {'irradiance_w_m2': 'Solar Irradiance', 'temp': 'Temperature', 'precip': 'Precipitation'}
    
    # Add 'hour' and 'month' columns for grouping
    df['hour'] = df.index.hour
    df['month'] = df.index.month

    # Dictionary to map month number to name for clear labeling
    month_map = {
        1: '01_January', 2: '02_February', 3: '03_March', 4: '04_April',
        5: '05_May', 6: '06_June', 7: '07_July', 8: '08_August',
        9: '09_September', 10: '10_October', 11: '11_November', 12: '12_December'
    }

    # Group data by month number
    for month_num, month_df in df.groupby('month'):
        month_name = month_map[month_num]
        print(f"Analyzing month: {month_name.split('_')[1]}")

        fig, axes = plt.subplots(1, 3, figsize=(20, 6), sharey=True)
        fig.suptitle(f'Seasonal Hourly Correlation for: {month_name.split("_")[1]} (All Years)', fontsize=16)

        for i, (var_name, var_label) in enumerate(weather_vars.items()):
            # Calculate correlation for the month
            # The 'numeric_only=True' argument is a good safeguard
            hourly_correlation = month_df.groupby('hour')[[var_name, 'load_kw_mean']].corr(numeric_only=True).unstack().iloc[:, 1]

            ax = axes[i]
            hourly_correlation.plot(kind='bar', color='darkcyan', edgecolor='black', ax=ax)
            ax.set_title(f'Load vs. {var_label}')
            ax.set_xlabel('Hour of Day')
            if i == 0:
                ax.set_ylabel('Correlation Coefficient (r)')
            ax.axhline(0, color='grey', linewidth=0.8, linestyle='--')
            ax.grid(axis='y', linestyle='--', alpha=0.7)
            ax.set_ylim(-0.8, 0.8)
            ax.tick_params(axis='x', rotation=45)

        plt.tight_layout(rect=[0, 0, 1, 0.95])
        plot_filename = f"seasonal_corr_{month_name}.png"
        plt.savefig(seasonal_folder / plot_filename, dpi=150, bbox_inches='tight')
        plt.close(fig)

    print("\nSeasonal analysis plots have been generated successfully.")


def main():
    """Main function to control the analysis process."""
    results_summary_path = OUTPUT_FOLDER / "results_summary.txt"
    
    with OutputCapture(results_summary_path) as output_capture:
        sys.stdout = output_capture
        
        try:
            df_agg = load_and_prepare_data(DATA_FOLDER)
            
            # Run the original aggregate analysis
            perform_overall_analysis(df_agg)
            
            # Run the new, more detailed rolling analysis
            perform_seasonal_hourly_analysis(df_agg)
            
            print("\nAnalysis successfully completed. Results are saved in the 'results' folder.")
            
        except FileNotFoundError as e:
            print(f"\nERROR: {e}")
            print("Please ensure the script is in the correct folder and the 'data' subfolder with JSON files exists.")
        except Exception as e:
            print(f"\nAn unexpected error occurred: {e}")
        finally:
            sys.stdout = sys.__stdout__

if __name__ == "__main__":
    main()