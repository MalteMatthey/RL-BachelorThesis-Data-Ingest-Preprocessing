import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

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
        'grid.linestyle': ':', # Dotted grid line style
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

# --- Constants ---
CSV_FILE_NAME = "dqn.csv"  # Constant file name
OUTPUT_FILE_NAME = "dqn_sweep_results.pdf"  # Output file name
OUTPUT_FOLDER = Path(__file__).parent
OUTPUT_FOLDER.mkdir(exist_ok=True)

# --- Data Loading ---
csv_file_path = OUTPUT_FOLDER / CSV_FILE_NAME
print(f"Loading data from: {csv_file_path}")

try:
    df = pd.read_csv(csv_file_path)
    print(f"Loaded {len(df)} rows from CSV file")
except FileNotFoundError:
    print(f"ERROR: File {csv_file_path} not found!")
    exit()

# --- Data Preprocessing ---
# Convert Created timestamp to datetime
df['created_datetime'] = pd.to_datetime(df['Created'])

# Sort by creation time for better visualization
df = df.sort_values('created_datetime')

# Create a sequential trial number for x-axis
df['trial_number'] = range(1, len(df) + 1)

print("Data range:")
print(f"  Trial count: {len(df)}")
print(f"  Score range: {df['live_avg_score'].min():.6f} to {df['live_avg_score'].max():.6f}")
print(f"  Date range: {df['created_datetime'].min()} to {df['created_datetime'].max()}")

# =============================================================================
# --- THESIS PLOTTING ---
# =============================================================================

# Setup Matplotlib using the thesis configuration
textwidth_pt, thesis_colors = setup_matplotlib_for_thesis()

# --- Plot: Sweep Results Scatter Plot ---
print("\nGenerating Sweep Results Scatter Plot...")
fig_width, fig_height = get_fig_size(width=textwidth_pt, fraction=0.7, height_scale=0.6)
fig, ax = plt.subplots(figsize=(fig_width, fig_height), constrained_layout=True)

# Create scatter plot with trial number on x-axis and score on y-axis
ax.scatter(df['trial_number'], df['live_avg_score'],
           alpha=0.7, s=30, edgecolors='none',
           color=thesis_colors['primary'])

# Add linear regression line
z = np.polyfit(df['trial_number'], df['live_avg_score'], 1)
p = np.poly1d(z)
ax.plot(df['trial_number'], p(df['trial_number']), 
        color=thesis_colors['secondary'], 
        linestyle='-', linewidth=2, 
        label=f'Linear Trend (slope: {z[0]:.2e})')

# Set labels and title
ax.set_xlabel('Trial Number')
ax.set_ylabel('Live Average Score')

# Add legend
ax.legend(frameon=True, fancybox=False, framealpha=0.9, edgecolor='lightgray')

# Apply grid and styling
ax.grid(True)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

# Set reasonable margins
ax.margins(x=0.02, y=0.05)

# Save the plot
output_path = OUTPUT_FOLDER / OUTPUT_FILE_NAME
plt.savefig(output_path)
print(f"Plot successfully saved to: {output_path}")
plt.close(fig)

print("\nSweep plot generation completed!")