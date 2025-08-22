import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import re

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
CSV_FILE_NAMES = ["global_pct_idle_dqn.csv", "global_pct_idle_dqn_2.csv"]
OUTPUT_FOLDER = Path(__file__).parent
OUTPUT_FOLDER.mkdir(exist_ok=True)

# --- Data Loading and Merging ---
dataframes = []
all_columns = set()

for csv_file_name in CSV_FILE_NAMES:
    csv_file_path = OUTPUT_FOLDER / csv_file_name
    print(f"Loading data from: {csv_file_path}")
    
    try:
        df_temp = pd.read_csv(csv_file_path)
        print(f"Loaded {len(df_temp)} rows and {len(df_temp.columns)} columns from {csv_file_name}")
        
        # Check for column overlaps (except 'Step')
        current_cols = set(df_temp.columns) - {'Step'}
        overlap = all_columns & current_cols
        if overlap:
            print(f"  Column overlap detected: {len(overlap)} columns")
        
        all_columns.update(current_cols)
        dataframes.append(df_temp)
    except FileNotFoundError:
        print(f"WARNING: File {csv_file_path} not found! Skipping...")
        continue

if not dataframes:
    print("ERROR: No CSV files found!")
    exit()

# Instead of merging, concatenate all data by combining the dataframes
print(f"\nCombining {len(dataframes)} dataframes...")

# Start with the first dataframe
df = dataframes[0].copy()

# For additional dataframes, add their unique columns
for i in range(1, len(dataframes)):
    df_additional = dataframes[i]
    
    # Find columns that don't exist in the main dataframe (except 'Step')
    existing_cols = set(df.columns)
    new_cols = [col for col in df_additional.columns if col not in existing_cols]
    
    if new_cols:
        print(f"  Adding {len(new_cols)} new columns from file {i+1}")
        # Merge on Step to add the new columns
        df = pd.merge(df, df_additional[['Step'] + new_cols], on='Step', how='outer')
    else:
        print(f"  No new columns to add from file {i+1}")

print(f"Combined data: {len(df)} rows and {len(df.columns)} columns")

# --- Data Preprocessing ---
# Extract trial groups from column names
columns = df.columns.tolist()
trial_groups = []

# Find all unique trial IDs by parsing column names
for col in columns:
    if "Group: trial_" in col and not ("__MIN" in col or "__MAX" in col):
        # Extract trial ID using regex
        match = re.search(r'Group: (trial_\w+)', col)
        if match:
            trial_id = match.group(1)
            if trial_id not in trial_groups:
                trial_groups.append(trial_id)

print(f"Found {len(trial_groups)} trial groups")

# Debug: Check the column patterns for the first few missing trials
sample_missing_trials = ['trial_ef7c9c6d1c7c', 'trial_ea77b1e972bc']
print("\nChecking column patterns for missing trials:")
for trial_id in sample_missing_trials:
    matching_cols = [col for col in columns if trial_id in col]
    print(f"  {trial_id}: {matching_cols[:3]}...")  # Show first 3 matching columns

# Generate colors for all trial groups using a colormap
def generate_colors(n_colors):
    """Generate visually distinct colors for multiple lines"""
    if n_colors <= 4:
        # Use thesis colors for small number of groups
        colors = ['#4664AA', '#DF9B1B', '#009682', '#BDDAFF']
        return colors[:n_colors]
    else:
        # Use colormap for many groups
        cmap = plt.cm.tab20  # Good for up to 20 distinct colors
        return [cmap(i / n_colors) for i in range(n_colors)]

colors = generate_colors(len(trial_groups))

# =============================================================================
# --- THESIS PLOTTING ---
# =============================================================================

# Setup Matplotlib using the thesis configuration
textwidth_pt, thesis_colors = setup_matplotlib_for_thesis()

# --- Plot: Action Analysis with Confidence Intervals ---
print("\nGenerating Action Analysis Plot...")
fig_width, fig_height = get_fig_size(width=textwidth_pt, fraction=0.7, height_scale=0.7)
fig, ax = plt.subplots(figsize=(fig_width, fig_height), constrained_layout=True)

# Plot each trial group
plotted_trials = 0
skipped_trials = 0
all_values = []

for i, trial_id in enumerate(trial_groups):
    # Find column names for this trial
    main_col = None
    min_col = None
    max_col = None
    
    for col in columns:
        if f"Group: {trial_id} - actions/global_pct_idle" in col:
            if "__MIN" in col:
                min_col = col
            elif "__MAX" in col:
                max_col = col
            else:
                main_col = col
    
    if main_col and min_col and max_col:
        # Get data for this trial, dropping NaN values
        trial_data = df[['Step', main_col, min_col, max_col]].dropna()
        
        if len(trial_data) > 0:
            steps = trial_data['Step']
            main_values = trial_data[main_col]
            min_values = trial_data[min_col]
            max_values = trial_data[max_col]
            
            # Collect all values for range analysis
            all_values.extend(main_values.tolist())
            
            color = colors[i]
            
            # Plot main line
            ax.plot(steps, main_values, 
                   color=color, 
                   linewidth=1.2, 
                   alpha=0.8)
            
            # Plot confidence interval (shaded area)
            ax.fill_between(steps, min_values, max_values,
                           color=color, 
                           alpha=0.15)  # Low alpha for overlapping areas
            
            plotted_trials += 1
        else:
            skipped_trials += 1
            print(f"  Trial {trial_id}: No data after dropping NaN")
    else:
        skipped_trials += 1
        missing = []
        if not main_col: missing.append("main")
        if not min_col: missing.append("min") 
        if not max_col: missing.append("max")
        print(f"  Trial {trial_id}: Missing {', '.join(missing)} columns")

print(f"Successfully plotted {plotted_trials} out of {len(trial_groups)} trial groups")
print(f"Skipped {skipped_trials} trial groups due to missing data/columns")
if all_values:
    print(f"Value range in plot: {min(all_values):.2f} to {max(all_values):.2f}")

# Set labels
ax.set_xlabel('Training Step')
ax.set_ylabel('Idle Percentage [\\%]')

# Apply grid and styling
ax.grid(True)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)

# Set reasonable margins
ax.margins(x=0.02, y=0.05)

# Save the plot
output_path = OUTPUT_FOLDER / 'dqn_action_analysis.pdf'
plt.savefig(output_path)
print(f"Plot successfully saved to: {output_path}")
plt.close(fig)

print("\nAction analysis plot generation completed!")
print(f"Plotted {len(trial_groups)} trial groups with confidence intervals")
