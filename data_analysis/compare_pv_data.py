import json
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime
import numpy as np
from scipy import stats
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from statsmodels.tsa.stattools import acf
from statsmodels.graphics.tsaplots import plot_acf
import os
from pathlib import Path
from matplotlib.lines import Line2D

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
OUTPUT_TIMEZONE = "UTC"
MULTIPLICATION_FACTOR = 1
# Create an output folder for the plot
OUTPUT_FOLDER = Path(__file__).parent / "images"
OUTPUT_FOLDER.mkdir(exist_ok=True)


# --- Data Loading ---
JSON1_FILE_PATH = os.path.join(
    os.path.dirname(__file__),
    "pv_series/ignore_east_real.json"
)
with open(JSON1_FILE_PATH, 'r') as file:
    data1 = json.load(file)

JSON2_FILE_PATH = os.path.join(
    os.path.dirname(__file__),
    "pv_series/ignore_east_sim_volatile.json"
)
with open(JSON2_FILE_PATH, 'r') as file:
    data2 = json.load(file)

# --- Data Preprocessing ---
df_json1 = pd.DataFrame(data1)
df_json1['timestamp'] = pd.to_datetime(df_json1['time'])

df_json2 = pd.DataFrame(data2)
df_json2['timestamp'] = pd.to_datetime(df_json2['time'])

print(f"Applying multiplication factor of {MULTIPLICATION_FACTOR} to JSON2 generation values...")
df_json2['generation_kwh'] = df_json2['generation_kwh'] * MULTIPLICATION_FACTOR

if df_json1['timestamp'].dt.tz is None:
    df_json1['timestamp'] = df_json1['timestamp'].dt.tz_localize(OUTPUT_TIMEZONE)
else:
    df_json1['timestamp'] = df_json1['timestamp'].dt.tz_convert(OUTPUT_TIMEZONE)

if df_json2['timestamp'].dt.tz is None:
    df_json2['timestamp'] = df_json2['timestamp'].dt.tz_localize(OUTPUT_TIMEZONE)
else:
    df_json2['timestamp'] = df_json2['timestamp'].dt.tz_convert(OUTPUT_TIMEZONE)

df_json1['timestamp'] = df_json1['timestamp'].dt.tz_localize(None)
df_json2['timestamp'] = df_json2['timestamp'].dt.tz_localize(None)

print(f"JSON1 timestamp range: {df_json1['timestamp'].min()} to {df_json1['timestamp'].max()}")
print(f"JSON2 timestamp range: {df_json2['timestamp'].min()} to {df_json2['timestamp'].max()}")

df_merged = pd.merge(df_json1[['timestamp', 'generation_kwh']], 
                     df_json2[['timestamp', 'generation_kwh']], 
                     on='timestamp', how='inner', suffixes=('_measured', '_simulated'))

df_merged.rename(columns={'generation_kwh_measured': 'Measured_PV', 'generation_kwh_simulated': 'Simulated_PV'}, inplace=True)

print(f"Merged data points: {len(df_merged)}")
if len(df_merged) > 0:
    print(f"Merged timestamp range: {df_merged['timestamp'].min()} to {df_merged['timestamp'].max()}")

print(f"Data before cleaning: {len(df_merged)} rows")
df_merged = df_merged.dropna(subset=['Measured_PV', 'Simulated_PV'])
df_merged = df_merged[np.isfinite(df_merged['Measured_PV']) & np.isfinite(df_merged['Simulated_PV'])]
print(f"Data after cleaning: {len(df_merged)} rows")

if len(df_merged) < 2:
    print("ERROR: Not enough valid data points for statistical analysis!")
    exit()

# --- Scientific Analysis ---
print("\n=== SCIENTIFIC ANALYSIS OF PV GENERATION DATASETS ===")
pearson_corr, pearson_p = stats.pearsonr(df_merged['Measured_PV'], df_merged['Simulated_PV'])
r2 = r2_score(df_merged['Measured_PV'], df_merged['Simulated_PV'])
# (Other analysis printouts would be here)

# =============================================================================
# --- THESIS PLOTTING ---
# =============================================================================

# Setup Matplotlib using the thesis configuration
textwidth_pt, thesis_colors = setup_matplotlib_for_thesis()

# --- Plot 1: Correlation Scatter Plot ---
print("\nGenerating Correlation Scatter Plot...")
fig_width, fig_height = get_fig_size(width=textwidth_pt, fraction=0.5, height_scale=0.8)
fig, ax = plt.subplots(figsize=(fig_width, fig_height), constrained_layout=True)

ax.scatter(df_merged['Measured_PV'], df_merged['Simulated_PV'],
           alpha=0.08, s=10, edgecolors='none', rasterized=True,
           color=thesis_colors['primary'])

min_val = 0
max_val = max(df_merged['Measured_PV'].max(), df_merged['Simulated_PV'].max())
ax.plot([min_val, max_val], [min_val, max_val],
        color=thesis_colors['secondary'],
        linestyle='--', linewidth=2)

ax.set_xlabel('Measured PV Generation [kWh]')
ax.set_ylabel('Simulated PV Generation [kWh]')
ax.grid(True)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.set_aspect('equal', adjustable='box')
ax.set_xlim(left=min_val, right=max_val)
ax.set_ylim(bottom=min_val, top=max_val)

output_path = OUTPUT_FOLDER / 'pv_validation_correlation.pdf'
plt.savefig(output_path)
print(f"Plot successfully saved to: {output_path}")
plt.close(fig)

# --- Plot 2: Ramp (Volatility) Analysis Plot with Broken Axis ---
print("\nGenerating Ramp Distribution Plot with Broken Axis...")
df_merged['Measured_diff'] = df_merged['Measured_PV'].diff()
df_merged['Simulated_diff'] = df_merged['Simulated_PV'].diff()
df_merged_ramps = df_merged.dropna()

fig_width_ramps, fig_height_ramps = get_fig_size(width=textwidth_pt, fraction=0.7, height_scale=0.6)
# Create a figure with two subplots, sharing the x-axis
# The top plot for the peak will be 1/4 the height of the bottom plot for the tails
fig_ramps, (ax_top, ax_bottom) = plt.subplots(
    2, 1, sharex=True, figsize=(fig_width_ramps, fig_height_ramps),
    gridspec_kw={'height_ratios': [1, 4]}
)
fig_ramps.subplots_adjust(hspace=0.1)  # Adjust space between the plots

# --- Plot the same data on both subplots ---
common_hist_kwargs = {
    'bins': 100,
    'range': (-0.5, 0.5),
    'density': True
}
ax_top.hist(df_merged_ramps['Measured_diff'], **common_hist_kwargs, color=thesis_colors['primary'])
ax_bottom.hist(df_merged_ramps['Measured_diff'], **common_hist_kwargs, label='Measured Ramps', color=thesis_colors['primary'])

ax_top.hist(df_merged_ramps['Simulated_diff'], **common_hist_kwargs, histtype='step', linewidth=1.5, color=thesis_colors['secondary'])
ax_bottom.hist(df_merged_ramps['Simulated_diff'], **common_hist_kwargs, histtype='step', linewidth=1.5, label='Simulated Ramps', color=thesis_colors['secondary'])

# --- Set the y-axis limits to create the "break" ---
ax_top.set_ylim(bottom=20)  # Top part: shows from 20 up to the peak
ax_bottom.set_ylim(top=5)    # Bottom part: shows from 0 to 5

# --- Style the plots to look like a single, broken plot ---
# Hide the connecting spines and ticks
ax_top.spines['bottom'].set_visible(False)
ax_bottom.spines['top'].set_visible(False)
ax_top.tick_params(axis='x', length=0) # Hide x-ticks on top plot
ax_bottom.xaxis.tick_bottom()

# Draw parallel "break" marks in figure coordinates so they appear identical
d_fig = 0.016  # total size of break marks in figure fraction
w = d_fig / 2  # half-width for symmetric placement
pos_top = ax_top.get_position()
pos_bottom = ax_bottom.get_position()

# Center the marks on the left axis spine (pos_top.x0) so they straddle the axis
center_x = pos_top.x0

y_top = pos_top.y0   # bottom edge of top axes (figure coords)
y_bottom = pos_bottom.y1  # top edge of bottom axes (figure coords)

line_top = Line2D([center_x - w, center_x + w], [y_top - w, y_top + w],
                  transform=fig_ramps.transFigure, color='k', clip_on=False)
line_bottom = Line2D([center_x - w, center_x + w], [y_bottom - w, y_bottom + w],
                     transform=fig_ramps.transFigure, color='k', clip_on=False)
fig_ramps.add_artist(line_top)
fig_ramps.add_artist(line_bottom)

# Add a single, shared y-label
fig_ramps.supylabel('Density')

# Add labels and legend to the bottom, more informative plot
ax_bottom.set_xlabel('Change in PV Generation per 15 min [kWh]')
ax_bottom.legend(frameon=True, fancybox=False, framealpha=0.9, edgecolor='lightgray')

# Apply grid and despine to both subplots
for ax in [ax_top, ax_bottom]:
    ax.grid(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.tick_params(axis='y', direction='inout')

output_path_ramps = OUTPUT_FOLDER / 'pv_validation_ramps.pdf'
plt.savefig(output_path_ramps)
print(f"Ramps plot successfully saved to: {output_path_ramps}")
plt.close(fig_ramps)