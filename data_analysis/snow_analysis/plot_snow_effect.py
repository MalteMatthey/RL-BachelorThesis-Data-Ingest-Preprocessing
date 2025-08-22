import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from collections import OrderedDict
from pathlib import Path
import json

# =============================================================================
# --- THESIS PLOT SETUP ---
# =============================================================================

def get_fig_size(width, fraction=1.0, height_scale=0.5):
    """Set figure dimensions to avoid scaling in LaTeX."""
    fig_width_pt = width * fraction
    inches_per_pt = 1 / 72.27
    fig_width_in = fig_width_pt * inches_per_pt
    fig_height_in = fig_width_in * height_scale
    return (fig_width_in, fig_height_in)


def setup_matplotlib_for_thesis(use_latex=True):
    """Sets up Matplotlib parameters and returns thesis-specific settings."""
    TEXTWIDTH_PT = 455.24411
    BASE_FONT_SIZE = 12

    # Using your original color definitions
    THESIS_COLORS = {
        'primary':       '#4664AA', # For Snow Simulation
        'secondary':     '#DF9B1B', # For No Snow Simulation
        'tertiary':      '#009682',
        'ground_truth':  '#333333', # Dark Grey for ground truth
    }

    font_sizes = {
        'font.size': BASE_FONT_SIZE, 'axes.labelsize': BASE_FONT_SIZE - 1,
        'axes.titlesize': BASE_FONT_SIZE, 'xtick.labelsize': BASE_FONT_SIZE - 2,
        'ytick.labelsize': BASE_FONT_SIZE - 2, 'legend.fontsize': BASE_FONT_SIZE - 1,
        'figure.titlesize': BASE_FONT_SIZE,
    }

    if use_latex:
        plt.rcParams.update({
            "text.usetex": True, "font.family": "serif",
            "font.serif": ["Latin Modern Roman"],
            "text.latex.preamble": r"\usepackage{lmodern}\usepackage{amsmath}",
        })
    else:
        plt.rcParams.update({
            "text.usetex": False, "font.family": "serif",
            "font.serif": ["Latin Modern Roman", "Times New Roman"],
        })
        
    plt.rcParams.update(font_sizes)
    plt.rcParams.update({
        'axes.grid': True, 'grid.linestyle': ':', 'grid.color': 'grey',
        'grid.alpha': 0.6, 'lines.linewidth': 1.5, 'lines.markersize': 4,
        'savefig.dpi': 300, 'savefig.format': 'pdf', 'savefig.bbox': 'tight',
    })
    
    return TEXTWIDTH_PT, THESIS_COLORS

# =============================================================================
# --- SCRIPT CONFIGURATION & LOGIC ---
# =============================================================================

DATA_FOLDER = Path(__file__).parent
OUTPUT_FOLDER = Path(__file__).parent
OUTPUT_FOLDER.mkdir(exist_ok=True)

# Set time range for the entire year 2023
TIME_FROM = "2023-01-01T00:00:00Z"
TIME_TO   = "2023-12-31T23:59:59Z"

def load_and_process_data(file_path: Path, time_from: str, time_to: str) -> pd.DataFrame:
    """Loads a single JSON file, processes it, and filters by time."""
    print(f"Loading data from: {file_path.name}...")
    with open(file_path, 'r') as f: data = json.load(f)

    df = pd.DataFrame(data)
    df.rename(columns={"timestamp": "time", "pv_generation_kwh": "generation_kwh"}, inplace=True)
    df['time'] = pd.to_datetime(df['time'])
    
    full_index = pd.date_range(start=time_from, end=time_to, freq='15min', tz='UTC')
    df = df.set_index('time').reindex(full_index).fillna(0)
    
    df['generation_kw'] = df['generation_kwh'] / 0.25
    return df

def main():
    """Main function to generate the snow model validation plot."""
    
    textwidth_pt, thesis_colors = setup_matplotlib_for_thesis()

    try:
        df_truth = load_and_process_data(DATA_FOLDER / "real_observations.json", TIME_FROM, TIME_TO)
        df_no_snow = load_and_process_data(DATA_FOLDER / "no_snow_simulated.json", TIME_FROM, TIME_TO)
        df_with_snow = load_and_process_data(DATA_FOLDER / "snow_simulated.json", TIME_FROM, TIME_TO)
    except FileNotFoundError as e:
        print(f"\nERROR: Could not find a data file. {e}")
        return

    fig_width, fig_height = get_fig_size(width=textwidth_pt, fraction=1.0, height_scale=0.45)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_width, fig_height), constrained_layout=True, sharey=True)

    # --- Panel 1 (Left): Simulation without Snow Model ---
    # Plot simulation in the background with transparency
    ax1.fill_between(df_no_snow.index, 0, df_no_snow['generation_kw'], 
                     color=thesis_colors['secondary'], alpha=0.7, zorder=1, label='Simulation (No Snow)')
    # Plot ground truth on top, also with transparency to see overlaps
    ax1.fill_between(df_truth.index, 0, df_truth['generation_kw'], 
                     color=thesis_colors['ground_truth'], alpha=0.6, zorder=2, label='Ground Truth')
    ax1.set_title('Without Snow Model')
    ax1.set_ylabel('PV Generation [kW]')
    
    # --- Panel 2 (Right): Simulation with Snow Model ---
    # Plot simulation in the background
    ax2.fill_between(df_with_snow.index, 0, df_with_snow['generation_kw'], 
                     color=thesis_colors['primary'], alpha=0.7, zorder=1, label='Simulation (With Snow)')
    # Plot ground truth on top
    ax2.fill_between(df_truth.index, 0, df_truth['generation_kw'], 
                     color=thesis_colors['ground_truth'], alpha=0.6, zorder=2, label='Ground Truth')
    ax2.set_title('With Snow Model')

    # --- Polish both axes for the year-long view ---
    max_y = max(df_truth['generation_kw'].max(), df_no_snow['generation_kw'].max()) * 1.05
    for ax in [ax1, ax2]:
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.set_ylim(0, max_y)
        ax.set_yticks(np.arange(0, int(max_y) + 1, 1))
        # Set monthly ticks for the x-axis
        ax.xaxis.set_major_locator(mdates.MonthLocator(bymonthday=1, interval=2)) # Tick every 2 months
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%b')) # Format as 'Jan', 'Mar', etc.
        plt.setp(ax.get_xticklabels(), rotation=0, ha='center')

    # --- Create a single, de-duplicated legend ---
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    by_label = OrderedDict(zip(l1 + l2, h1 + h2))
    
    legend_order = ['Ground Truth', 'Simulation (No Snow)', 'Simulation (With Snow)']
    ordered_handles = [by_label[key] for key in legend_order if key in by_label]
    ordered_labels = [key for key in legend_order if key in by_label]
    
    fig.legend(ordered_handles, ordered_labels, loc='outside lower center', ncol=3,
               facecolor='whitesmoke', edgecolor='lightgray', framealpha=1)
    
    # --- Save the final plot ---
    output_path = OUTPUT_FOLDER / 'pv_validation_snow_year_long_transparent.pdf'
    plt.savefig(output_path)
    print(f"\nTransparent overlay plot successfully saved to: {output_path}")
    plt.close()

if __name__ == "__main__":
    main()