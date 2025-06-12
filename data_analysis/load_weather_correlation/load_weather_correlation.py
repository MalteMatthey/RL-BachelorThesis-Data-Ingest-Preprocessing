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
        # Write header with timestamp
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
# Path to the folder containing the JSON files (relative to the script)
DATA_FOLDER = Path(__file__).parent / "data"
# Folder to save the results (plots)
OUTPUT_FOLDER = Path(__file__).parent / "results"
# Ensure the output folder exists
OUTPUT_FOLDER.mkdir(exist_ok=True)


def load_and_prepare_data(folder_path: Path) -> pd.DataFrame:
    """
    Loads all JSON files from a folder, processes, and aggregates them.
    Now handles two formats:
    - ignore_weather.json: Contains solar irradiation data only
    - Other files: Contain household consumption data in new format
    """
    # First, load solar irradiation data from ignore_weather.json
    solar_file = folder_path / "ignore_weather.json"
    if not solar_file.exists():
        raise FileNotFoundError(f"Solar irradiation file 'ignore_weather.json' not found in folder '{folder_path}'.")
    print("Loading solar irradiation data from ignore_weather.json...")
    with open(solar_file, 'r') as f:
        solar_data = json.load(f)
    # Convert solar data to DataFrame
    solar_df = pd.DataFrame(solar_data)
    solar_df['datetime'] = pd.to_datetime(solar_df['datetime'])
    solar_df.set_index('datetime', inplace=True)
    solar_df.rename(columns={"solarradiation": "irradiance_w_m2"}, inplace=True)    # Keep irradiance, temperature, and precipitation columns from solar data
    solar_df = solar_df[['irradiance_w_m2', 'temp', 'precip']]
    
    # CRITICAL FIX: Resample hourly weather data to 15-minute intervals
    print("Resampling weather data from hourly to 15-minute intervals...")
    print(f"Weather data shape before resampling: {solar_df.shape}")
    
    # Resample to 15-minute intervals using forward fill (each hourly value applies to next 4 intervals)
    solar_df_15min = solar_df.resample('15min').ffill()
    
    print(f"Weather data shape after resampling: {solar_df_15min.shape}")
    
    # Now load household consumption data from other JSON files
    json_files = [f for f in folder_path.glob("*.json") if f.name != "ignore_weather.json"]
    
    if not json_files:
        raise FileNotFoundError("No household consumption files found. Please ensure household consumption JSON files are present in the data folder.")
    print(f"{len(json_files)} household consumption files found. Loading and processing...")
    all_households_data = []
    
    for i, file_path in enumerate(json_files):
        print(f"Processing household file: {file_path.name}")
        # Load JSON data with new format
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        # Extract data array and convert to DataFrame
        if 'data' in data:
            household_data = data['data']
        else:
            household_data = data  # Fallback if data is directly an array
        
        df = pd.DataFrame(household_data)
        
        # Rename columns for consistency
        df.rename(columns={
            "time": "datetime",
            "consumption_kwh": f"load_kwh_{i+1}"
        }, inplace=True)
        
        # Convert datetime to datetime objects
        df['datetime'] = pd.to_datetime(df['datetime'])
        
        # Set datetime as index
        df.set_index('datetime', inplace=True)        # Keep only the load column for this household
        all_households_data.append(df[[f"load_kwh_{i+1}"]])
      # Add solar data to the list
    all_households_data.append(solar_df_15min)

    # Concatenate all DataFrames into one large DataFrame
    full_df = pd.concat(all_households_data, axis=1)# --- Aggregation ---
    # 1. Calculate the mean load across all households
    load_columns = [col for col in full_df.columns if 'load_kwh' in col]
    full_df['load_kwh_mean'] = full_df[load_columns].mean(axis=1)

    # 2. Convert energy (kWh) to power (kW)
    # Assumption: The values are for 15-minute intervals (0.25 hours)
    # Power [kW] = Energy [kWh] / Time [h]
    full_df['load_kw_mean'] = full_df['load_kwh_mean'] / 0.25
    
    # Remove rows with missing values, if any
    full_df.dropna(inplace=True)
      # Ensure all values are numeric
    full_df['load_kw_mean'] = pd.to_numeric(full_df['load_kw_mean'], errors='coerce')
    full_df['irradiance_w_m2'] = pd.to_numeric(full_df['irradiance_w_m2'], errors='coerce')
    full_df['temp'] = pd.to_numeric(full_df['temp'], errors='coerce')
    full_df['precip'] = pd.to_numeric(full_df['precip'], errors='coerce')
    
    # Remove any remaining NaN values after conversion
    full_df.dropna(inplace=True)

    print("Data preparation completed.")
    print(f"Final dataset shape: {full_df.shape}")
    print(f"Columns: {list(full_df.columns)}")
    print(f"Data types: {full_df.dtypes}")
    return full_df[['load_kw_mean', 'irradiance_w_m2', 'temp', 'precip']]


def perform_statistical_analysis(df: pd.DataFrame):
    """
    Performs the statistical analysis and prints the results for all weather variables.
    """
    print("\n--- STEP 1: OVERALL STATISTICAL ANALYSIS ---")
    
    # Define weather variables to analyze
    weather_vars = {
        'irradiance_w_m2': 'Solar Irradiance',
        'temp': 'Temperature', 
        'precip': 'Precipitation'
    }
    
    # Perform correlation analysis for each weather variable
    for var_name, var_label in weather_vars.items():
        print(f"\n{var_label} vs Load Analysis:")
        corr, p_value = pearsonr(df[var_name], df['load_kw_mean'])
        
        print(f"Pearson correlation coefficient (r): {corr:.4f}")
        print(f"p-value: {p_value:.4f}")
        
        if p_value > 0.05:
            print("Result: The p-value is greater than 0.05. The null hypothesis (no correlation) cannot be rejected.")
            print("-> This is strong evidence for the independence of the variables.")
        else:
            print("Result: The p-value is less than 0.05. The correlation coefficient is statistically significant.")
            print("-> BUT: This could be due to spurious correlation caused by the time of day. See Step 3.")

    print("\n--- STEP 3: ANALYSIS GROUPED BY HOUR (Eliminating Spurious Correlation) ---")
    
    df['hour'] = df.index.hour
    
    # Create subplots for hourly correlations
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    fig.suptitle('Hourly Pearson Correlation Coefficients (Load vs Weather Variables)', fontsize=16)
    
    for i, (var_name, var_label) in enumerate(weather_vars.items()):
        hourly_correlation = df.groupby('hour')[[var_name, 'load_kw_mean']].corr().unstack().iloc[:, 1]
        
        print(f"\nCorrelation of load and {var_label.lower()} for each hour of the day:")
        print(hourly_correlation.to_string())
        
        # Plot hourly correlation
        ax = axes[i]
        hourly_correlation.plot(kind='bar', color='skyblue', edgecolor='black', ax=ax)
        ax.set_title(f'Load vs. {var_label}', fontsize=14)
        ax.set_xlabel('Hour of Day', fontsize=12)
        ax.set_ylabel('Correlation Coefficient (r)', fontsize=12)
        ax.axhline(0, color='grey', linewidth=0.8, linestyle='--')
        ax.grid(axis='y', linestyle='--', alpha=0.7)
        ax.set_ylim(-0.5, 0.5)  # Adjust range to accommodate different correlations
        ax.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.savefig(OUTPUT_FOLDER / 'hourly_correlations_all_weather.png', dpi=300, bbox_inches='tight')
    print(f"\nHourly correlation plots saved as: {OUTPUT_FOLDER / 'hourly_correlations_all_weather.png'}")
    plt.close()


def create_visualizations(df: pd.DataFrame):
    """
    Creates and saves visual analyses (scatter plots, time series).
    """
    print("\n--- STEP 2: VISUAL ANALYSIS ---")
    
    # Define weather variables for visualization
    weather_vars = {
        'irradiance_w_m2': {'label': 'Solar Irradiance', 'unit': 'W/m²', 'color': 'orange'},
        'temp': {'label': 'Temperature', 'unit': '°C', 'color': 'red'},
        'precip': {'label': 'Precipitation', 'unit': 'mm', 'color': 'blue'}
    }
        
    # Create scatter plots for all weather variables
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    fig.suptitle('Scatter Plots: Household Load vs Weather Variables', fontsize=16)
    
    # Take only a fraction of the data to avoid overloading the plot
    sample_df = df.sample(n=min(50000, len(df)), random_state=42)
    for i, (var_name, var_info) in enumerate(weather_vars.items()):
        ax = axes[i]
        ax.scatter(sample_df[var_name], sample_df['load_kw_mean'], 
                  alpha=0.1, s=10, color=var_info['color'])
        ax.set_title(f'Load vs. {var_info["label"]}', fontsize=14)
        ax.set_xlabel(f'{var_info["label"]} [{var_info["unit"]}]', fontsize=12)
        ax.set_ylabel('Mean Household Load [kW]', fontsize=12)
        ax.grid(True, linestyle='--', alpha=0.6)
    
    plt.tight_layout()
    plt.savefig(OUTPUT_FOLDER / 'scatter_plots_load_vs_weather.png', dpi=300, bbox_inches='tight')
    print(f"Scatter plots saved as: {OUTPUT_FOLDER / 'scatter_plots_load_vs_weather.png'}")
    plt.close()


def main():
    """
    Main function to control the analysis process.
    """
    # Create the results summary file path
    results_summary_path = OUTPUT_FOLDER / "results_summary.txt"
    
    # Capture all print output to file while still showing in console
    with OutputCapture(results_summary_path) as output_capture:
        # Redirect stdout to our capture object
        sys.stdout = output_capture
        
        try:
            # Load and prepare data
            df_agg = load_and_prepare_data(DATA_FOLDER)
            
            # Perform visual analysis
            create_visualizations(df_agg)
            
            # Perform statistical analysis
            perform_statistical_analysis(df_agg)
            
            print("\nAnalysis successfully completed. Results are saved in the 'results' folder.")
            print(f"Print output has been saved to: {results_summary_path}")
            
        except FileNotFoundError as e:
            print(f"\nERROR: {e}")
            print("Make sure the script is in the correct folder and the 'data' subfolder with the JSON files exists.")
        except Exception as e:
            print(f"\nAn unexpected error occurred: {e}")
        finally:
            # Restore original stdout
            sys.stdout = sys.__stdout__

if __name__ == "__main__":
    main()