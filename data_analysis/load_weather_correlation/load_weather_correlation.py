import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import pearsonr
from pathlib import Path
import json
import sys
from datetime import datetime

# =============================================================================
# --- THESIS PLOT SETUP ---
# =============================================================================

def get_fig_size(width, fraction=1.0, height_scale=0.5):
    """
    Set figure dimensions to avoid scaling in LaTeX.

    Parameters
    ----------
    width : float
            Document textwidth in points.
    fraction : float, optional
            Fraction of the width which you wish the figure to occupy.
    height_scale : float, optional
            Fraction of the figure width to use as the height.
    Returns
    -------
    (float, float)
            Dimensions of figure in inches.
    """
    fig_width_pt = width * fraction
    inches_per_pt = 1 / 72.27
    fig_width_in = fig_width_pt * inches_per_pt
    fig_height_in = fig_width_in * height_scale
    return (fig_width_in, fig_height_in)


def setup_matplotlib_for_thesis(use_latex=True):
    """
    Sets up Matplotlib parameters and returns thesis-specific settings.

    This function configures Matplotlib for a consistent, professional look
    across all plots in a thesis, based on the document's specifications.
    It centralizes font sizes, families, and a custom color palette.
    """
    # --- Document-Specific Configuration ---
    TEXTWIDTH_PT = 455.24411  # Your LaTeX document's \textwidth
    BASE_FONT_SIZE = 12       # Your document's main font size

    # --- Your Custom Color Palette ---
    THESIS_COLORS = {
        'primary':       '#4664AA', # Main Blue
        'primary_light': '#BDDAFF', # Light Blue
        'secondary':     '#DF9B1B', # Golden Orange
        'tertiary':      '#009682', # Teal
    }

    # --- Font Size Configuration ---
    font_sizes = {
        'font.size': BASE_FONT_SIZE,
        'axes.labelsize': BASE_FONT_SIZE - 1,
        'axes.titlesize': BASE_FONT_SIZE,
        'xtick.labelsize': BASE_FONT_SIZE - 2,
        'ytick.labelsize': BASE_FONT_SIZE - 2,
        'legend.fontsize': BASE_FONT_SIZE - 2,
        'figure.titlesize': BASE_FONT_SIZE,
    }

    # --- LaTeX Font Rendering (Recommended for consistency) ---
    if use_latex:
        plt.rcParams.update({
            "text.usetex": True,
            "font.family": "serif",
            "font.serif": ["Latin Modern Roman"],
            "text.latex.preamble": r"\usepackage{lmodern}\usepackage{amsmath}",
        })
    else:
        plt.rcParams.update({
            "text.usetex": False,
            "font.family": "serif",
            "font.serif": ["Latin Modern Roman", "Times New Roman"], # Fallback
        })
        
    # --- Apply All Other Styling Parameters ---
    plt.rcParams.update(font_sizes)
    plt.rcParams.update({
        'axes.grid': True,
        'grid.linestyle': ':',
        'grid.color': 'grey',
        'grid.alpha': 0.6,
        'lines.linewidth': 1.5,
        'lines.markersize': 4,
        'savefig.dpi': 300,
        'savefig.format': 'pdf',
        'savefig.bbox': 'tight',
    })
    
    # Return both the textwidth and the color palette for use in plotting functions
    return TEXTWIDTH_PT, THESIS_COLORS

# =============================================================================
# --- SCRIPT LOGIC ---
# =============================================================================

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
    # Load solar irradiation data
    solar_file = folder_path / "ignore_weather.json"
    if not solar_file.exists():
        raise FileNotFoundError(f"Solar irradiation file '{solar_file.name}' not found.")
    print("Loading solar irradiation data...")
    with open(solar_file, 'r') as f:
        solar_data = json.load(f)
    solar_df = pd.DataFrame(solar_data)
    solar_df['datetime'] = pd.to_datetime(solar_df['datetime'])
    solar_df.set_index('datetime', inplace=True)
    solar_df.rename(columns={"solarradiation": "irradiance_w_m2"}, inplace=True)
    solar_df = solar_df[['irradiance_w_m2', 'temp', 'precip']]
    
    print("Resampling weather data from hourly to 15-minute intervals...")
    solar_df_15min = solar_df.resample('15min').ffill()
    
    # Load household consumption data
    json_files = [f for f in folder_path.glob("*.json") if f.name != "ignore_weather.json"]
    if not json_files:
        raise FileNotFoundError("No household consumption files found.")
    print(f"{len(json_files)} household consumption files found. Loading...")
    all_households_data = []
    
    for i, file_path in enumerate(json_files):
        print(f"Processing: {file_path.name}")
        with open(file_path, 'r') as f:
            data = json.load(f)
        household_data = data.get('data', data)
        df = pd.DataFrame(household_data)
        df.rename(columns={"time": "datetime", "consumption_kwh": f"load_kwh_{i+1}"}, inplace=True)
        df['datetime'] = pd.to_datetime(df['datetime'])
        df.set_index('datetime', inplace=True)
        all_households_data.append(df[[f"load_kwh_{i+1}"]])
        
    # Combine and process data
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


def perform_statistical_analysis(df: pd.DataFrame, textwidth_pt: float, colors: dict):
    """Performs statistical analysis and creates the hourly correlation plot."""
    print("\n--- STEP 1 & 3: STATISTICAL ANALYSIS & HOURLY CORRELATION ---")
    weather_vars = {'irradiance_w_m2': 'Solar Irradiance', 'temp': 'Temperature', 'precip': 'Precipitation'}
    df['hour'] = df.index.hour
    
    fig_width, fig_height = get_fig_size(width=textwidth_pt, fraction=1.0, height_scale=0.42)
    fig, axes = plt.subplots(1, 3, figsize=(fig_width, fig_height), constrained_layout=True)
    
    for i, (var_name, var_label) in enumerate(weather_vars.items()):
        hourly_correlation = df.groupby('hour')[[var_name, 'load_kw_mean']].corr().unstack().iloc[:, 1]
        ax = axes[i]
        
        # Plotting
        hourly_correlation.plot(kind='bar', color=colors['primary'], edgecolor=colors['primary'], ax=ax)
        ax.set_title(f'Load vs. {var_label}')
        ax.set_xlabel('Hour of Day')
        ax.axhline(0, color='grey', linewidth=0.8, linestyle='--')
        ax.set_ylim(-0.5, 0.5)
        ax.set_xticks(range(0, 24, 3))
        ax.tick_params(axis='x', rotation=0)
        
        # Polishing
        if i == 0:
            ax.set_ylabel('Correlation Coefficient (r)')
        ax.grid(True, axis='y')
        ax.xaxis.grid(False)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
    
    output_path = OUTPUT_FOLDER / 'hourly_correlations_all_weather.pdf'
    plt.savefig(output_path)
    print(f"\nHourly correlation plot saved as: {output_path}")
    plt.close()


def create_visualizations(df: pd.DataFrame, textwidth_pt: float, colors: dict):
    """Creates and saves the scatter plots."""
    print("\n--- STEP 2: VISUAL ANALYSIS ---")
    
    weather_vars = {
        'irradiance_w_m2': {'label': 'Solar Irradiance', 'unit': r'W/m$^2$', 'color_key': 'secondary'},
        'temp':            {'label': 'Temperature',      'unit': '°C',      'color_key': 'tertiary'},
        'precip':          {'label': 'Precipitation',    'unit': 'mm',      'color_key': 'primary'}
    }
        
    fig_width, fig_height = get_fig_size(width=textwidth_pt, fraction=1.0, height_scale=0.38)
    fig, axes = plt.subplots(1, 3, figsize=(fig_width, fig_height), constrained_layout=True)
    
    sample_df = df.sample(n=min(50000, len(df)), random_state=42)
    for i, (var_name, var_info) in enumerate(weather_vars.items()):
        ax = axes[i]
        color = colors[var_info['color_key']]
        
        # Plotting
        ax.scatter(sample_df[var_name], sample_df['load_kw_mean'], 
                   alpha=0.1, s=10, color=color, rasterized=True)
        ax.set_title(f'Load vs. {var_info["label"]}')
        ax.set_xlabel(f'{var_info["label"]} [{var_info["unit"]}]')
        
        # Polishing
        if i == 0:
            ax.set_ylabel('Mean Household Load [kW]')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
    
    output_path = OUTPUT_FOLDER / 'scatter_plots_load_vs_weather.pdf'
    plt.savefig(output_path)
    print(f"Scatter plots saved as: {output_path}")
    plt.close()


def main():
    """Main function to control the analysis process."""
    results_summary_path = OUTPUT_FOLDER / "results_summary.txt"
    
    # Setup Matplotlib and get the custom settings
    textwidth_pt, thesis_colors = setup_matplotlib_for_thesis()
    
    # Capture print statements to a log file
    with OutputCapture(results_summary_path) as output_capture:
        sys.stdout = output_capture
        try:
            # Run the analysis workflow
            df_agg = load_and_prepare_data(DATA_FOLDER)
            create_visualizations(df_agg, textwidth_pt, thesis_colors)
            perform_statistical_analysis(df_agg, textwidth_pt, thesis_colors)
            print("\nAnalysis successfully completed. Results are in the 'results' folder.")
        
        except FileNotFoundError as e:
            print(f"\nERROR: {e}")
        except Exception as e:
            print(f"\nAn unexpected error occurred: {e}")
        finally:
            # Restore original stdout
            sys.stdout = sys.__stdout__

if __name__ == "__main__":
    main()