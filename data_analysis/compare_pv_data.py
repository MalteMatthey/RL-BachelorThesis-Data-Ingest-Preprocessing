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

# --- Constants ---
OUTPUT_TIMEZONE = "UTC"
MULTIPLICATION_FACTOR = 1

# --- Data Loading ---
# Load the first JSON file
JSON1_FILE_PATH = os.path.join(
    os.path.dirname(__file__),
    "pv_series/ignore_south_real.json"
)
with open(JSON1_FILE_PATH, 'r') as file:
    data1 = json.load(file)

# Load the second JSON file
JSON2_FILE_PATH = os.path.join(
    os.path.dirname(__file__),
    "pv_series/ignore_south_sim_vol_db.json"
)
with open(JSON2_FILE_PATH, 'r') as file:
    data2 = json.load(file)

# --- Data Preprocessing ---
# Convert to DataFrames for easier handling
df_json1 = pd.DataFrame(data1)
df_json1['timestamp'] = pd.to_datetime(df_json1['time'])

df_json2 = pd.DataFrame(data2)
df_json2['timestamp'] = pd.to_datetime(df_json2['time'])

# Apply multiplication factor to JSON2 generation values
print(f"Applying multiplication factor of {MULTIPLICATION_FACTOR} to JSON2 generation values...")
df_json2['generation_kwh'] = df_json2['generation_kwh'] * MULTIPLICATION_FACTOR

# Convert timestamps to timezone-aware (assuming they are UTC)
if df_json1['timestamp'].dt.tz is None:
    df_json1['timestamp'] = df_json1['timestamp'].dt.tz_localize(OUTPUT_TIMEZONE)
else:
    df_json1['timestamp'] = df_json1['timestamp'].dt.tz_convert(OUTPUT_TIMEZONE)

if df_json2['timestamp'].dt.tz is None:
    df_json2['timestamp'] = df_json2['timestamp'].dt.tz_localize(OUTPUT_TIMEZONE)
else:
    df_json2['timestamp'] = df_json2['timestamp'].dt.tz_convert(OUTPUT_TIMEZONE)

# Make timestamps timezone-naive for compatibility after ensuring both are in UTC
df_json1['timestamp'] = df_json1['timestamp'].dt.tz_localize(None)
df_json2['timestamp'] = df_json2['timestamp'].dt.tz_localize(None)

# Debug: Check timestamp ranges
print(f"JSON1 timestamp range: {df_json1['timestamp'].min()} to {df_json1['timestamp'].max()}")
print(f"JSON2 timestamp range: {df_json2['timestamp'].min()} to {df_json2['timestamp'].max()}")

# Merge datasets for comparison (inner join to ensure same time points)
df_merged = pd.merge(df_json1[['timestamp', 'generation_kwh']], 
                     df_json2[['timestamp', 'generation_kwh']], 
                     on='timestamp', how='inner', suffixes=('_1', '_2'))

# Rename columns for clarity
df_merged.rename(columns={'generation_kwh_1': 'JSON1_PV', 'generation_kwh_2': 'JSON2_PV'}, inplace=True)

# Debug: Check merged data
print(f"Merged data points: {len(df_merged)}")
if len(df_merged) > 0:
    print(f"Merged timestamp range: {df_merged['timestamp'].min()} to {df_merged['timestamp'].max()}")

# Clean data: Remove NaN and infinite values
print(f"Data before cleaning: {len(df_merged)} rows")
df_merged = df_merged.dropna(subset=['JSON1_PV', 'JSON2_PV'])
df_merged = df_merged[np.isfinite(df_merged['JSON1_PV']) & np.isfinite(df_merged['JSON2_PV'])]
print(f"Data after cleaning: {len(df_merged)} rows")

# Check if we have enough data for analysis
if len(df_merged) < 2:
    print("ERROR: Not enough valid data points for statistical analysis!")
    exit()

# --- Scientific Analysis ---
print("\n=== SCIENTIFIC ANALYSIS OF PV GENERATION DATASETS ===")

# 1. Basic descriptive statistics
print("\n1. DESCRIPTIVE STATISTICS:")
print("JSON1 PV Generation:")
print(f"   Mean: {df_merged['JSON1_PV'].mean():.3f} kWh")
print(f"   Std:  {df_merged['JSON1_PV'].std():.3f} kWh")
print(f"   Min:  {df_merged['JSON1_PV'].min():.3f} kWh")
print(f"   Max:  {df_merged['JSON1_PV'].max():.3f} kWh")

print("\nJSON2 PV Generation:")
print(f"   Mean: {df_merged['JSON2_PV'].mean():.3f} kWh")
print(f"   Std:  {df_merged['JSON2_PV'].std():.3f} kWh")
print(f"   Min:  {df_merged['JSON2_PV'].min():.3f} kWh")
print(f"   Max:  {df_merged['JSON2_PV'].max():.3f} kWh")

# 2. Correlation analysis
try:
    pearson_corr, pearson_p = stats.pearsonr(df_merged['JSON1_PV'], df_merged['JSON2_PV'])
    spearman_corr, spearman_p = stats.spearmanr(df_merged['JSON1_PV'], df_merged['JSON2_PV'])
    
    print(f"\n2. CORRELATION ANALYSIS:")
    print(f"   Pearson correlation:  r = {pearson_corr:.4f}, p = {pearson_p:.4e}")
    print(f"   Spearman correlation: ρ = {spearman_corr:.4f}, p = {spearman_p:.4e}")
except Exception as e:
    print(f"\n2. CORRELATION ANALYSIS:")
    print(f"   Error calculating correlations: {e}")
    pearson_corr = 0

# 3. Regression metrics
try:
    r2 = r2_score(df_merged['JSON1_PV'], df_merged['JSON2_PV'])
    mae = mean_absolute_error(df_merged['JSON1_PV'], df_merged['JSON2_PV'])
    rmse = root_mean_squared_error(df_merged['JSON1_PV'], df_merged['JSON2_PV'])
    
    # Handle division by zero in MAPE calculation
    json1_nonzero = df_merged['JSON1_PV'] != 0
    if json1_nonzero.sum() > 0:
        mape = np.mean(np.abs((df_merged.loc[json1_nonzero, 'JSON1_PV'] - df_merged.loc[json1_nonzero, 'JSON2_PV']) / df_merged.loc[json1_nonzero, 'JSON1_PV'])) * 100
    else:
        mape = float('inf')
    
    print(f"\n3. REGRESSION METRICS:")
    print(f"   R² Score: {r2:.4f}")
    print(f"   MAE:      {mae:.4f} kWh")
    print(f"   RMSE:     {rmse:.4f} kWh")
    print(f"   MAPE:     {mape:.2f}%" if mape != float('inf') else "   MAPE:     Cannot calculate (division by zero)")
except Exception as e:
    print(f"\n3. REGRESSION METRICS:")
    print(f"   Error calculating regression metrics: {e}")
    r2 = 0

# 4. Statistical tests
try:
    t_stat, t_p = stats.ttest_rel(df_merged['JSON1_PV'], df_merged['JSON2_PV'])
    ks_stat, ks_p = stats.ks_2samp(df_merged['JSON1_PV'], df_merged['JSON2_PV'])
    
    print(f"\n4. STATISTICAL TESTS:")
    print(f"   Paired t-test: t = {t_stat:.4f}, p = {t_p:.4e}")
    print(f"   Mean difference: {(df_merged['JSON1_PV'] - df_merged['JSON2_PV']).mean():.4f} kWh")
    print(f"   KS test: D = {ks_stat:.4f}, p = {ks_p:.4e}")
except Exception as e:
    print(f"\n4. STATISTICAL TESTS:")
    print(f"   Error in statistical tests: {e}")

# 5. Time-series specific metrics
print(f"\n5. TIME-SERIES AGGREGATE ANALYSIS:")
# Calculate daily totals for both datasets
df_merged['date'] = df_merged['timestamp'].dt.date
daily_totals = df_merged.groupby('date').agg({
    'JSON1_PV': 'sum',
    'JSON2_PV': 'sum'
}).reset_index()

if len(daily_totals) > 1:
    daily_corr = stats.pearsonr(daily_totals['JSON1_PV'], daily_totals['JSON2_PV'])[0]
    print(f"   Daily totals correlation: r = {daily_corr:.4f}")

    # Peak generation comparison
    json1_peak = df_merged.groupby(df_merged['timestamp'].dt.date)['JSON1_PV'].max()
    json2_peak = df_merged.groupby(df_merged['timestamp'].dt.date)['JSON2_PV'].max()
    peak_corr = stats.pearsonr(json1_peak, json2_peak)[0]
    print(f"   Daily peak correlation: r = {peak_corr:.4f}")
else:
    print("   Not enough daily data points for daily analysis")


# --- Plotting ---
# Create main 3x2 subplot figure
fig, ((ax1, ax2), (ax3, ax4), (ax5, ax6)) = plt.subplots(3, 2, figsize=(20, 15))
fig.suptitle('Comprehensive Comparison of Real (JSON1) and Simulated (JSON2) PV Data', fontsize=16)


# Plot 1: JSON1 data over time
ax1.plot(df_json1['timestamp'], df_json1['generation_kwh'], 'g-', marker='s', markersize=2, alpha=0.7)
ax1.set_ylabel('PV Generation (kWh)')
ax1.set_title('JSON1 Data - PV Generation Over Time')
ax1.grid(True)

# Plot 2: JSON2 data over time
ax2.plot(df_json2['timestamp'], df_json2['generation_kwh'], 'b-', marker='o', markersize=2, alpha=0.7)
ax2.set_ylabel('PV Generation (kWh)')
ax2.set_title('JSON2 Data - PV Generation Over Time')
ax2.grid(True)

# Comparison plots - Only if we have merged data
if len(df_merged) > 0:
    # Plot 3: Scatter plot with regression line
    ax3.scatter(df_merged['JSON1_PV'], df_merged['JSON2_PV'], alpha=0.5, s=15, edgecolors='none')
    z = np.polyfit(df_merged['JSON1_PV'], df_merged['JSON2_PV'], 1)
    p = np.poly1d(z)
    ax3.plot(df_merged['JSON1_PV'], p(df_merged['JSON1_PV']), "r--", alpha=0.8, label='Regression line')
    ax3.set_xlabel('JSON1 PV Generation (kWh)')
    ax3.set_ylabel('JSON2 PV Generation (kWh)')
    ax3.set_title(f'PV Generation Correlation\nr = {pearson_corr:.3f}, R² = {r2:.3f}')
    min_val = min(df_merged['JSON1_PV'].min(), df_merged['JSON2_PV'].min())
    max_val = max(df_merged['JSON1_PV'].max(), df_merged['JSON2_PV'].max())
    ax3.plot([min_val, max_val], [min_val, max_val], 'k--', alpha=0.5, label='1:1 line')
    ax3.legend()
    ax3.grid(True)

    # Plot 4: Difference plot (Bland-Altman style)
    mean_pv = (df_merged['JSON1_PV'] + df_merged['JSON2_PV']) / 2
    diff_pv = df_merged['JSON1_PV'] - df_merged['JSON2_PV']
    ax4.scatter(mean_pv, diff_pv, alpha=0.5, s=15, edgecolors='none')
    ax4.axhline(y=diff_pv.mean(), color='r', linestyle='-', label=f'Mean diff: {diff_pv.mean():.3f}')
    ax4.axhline(y=diff_pv.mean() + 1.96*diff_pv.std(), color='r', linestyle='--', alpha=0.7, label='±1.96σ')
    ax4.axhline(y=diff_pv.mean() - 1.96*diff_pv.std(), color='r', linestyle='--', alpha=0.7)
    ax4.set_xlabel('Mean PV Generation (kWh)')
    ax4.set_ylabel('Difference (JSON1 - JSON2) (kWh)')
    ax4.set_title('Bland-Altman Plot: PV Generation Differences')
    ax4.legend()
    ax4.grid(True)

    # Plot 5: Time series overlay plot
    ax5.plot(df_merged['timestamp'], df_merged['JSON1_PV'], 'g-', label='JSON1', alpha=0.7)
    ax5.plot(df_merged['timestamp'], df_merged['JSON2_PV'], 'b-', label='JSON2', alpha=0.7)
    ax5.set_xlabel('Time')
    ax5.set_ylabel('PV Generation (kWh)')
    ax5.set_title('Overlaid Time Series Comparison')
    ax5.legend()
    ax5.grid(True)

    # Plot 6: Residuals plot
    residuals = df_merged['JSON1_PV'] - df_merged['JSON2_PV']
    ax6.plot(df_merged['timestamp'], residuals, 'r-', alpha=0.6)
    ax6.axhline(y=0, color='k', linestyle='--', alpha=0.5)
    ax6.set_xlabel('Time')
    ax6.set_ylabel('Residuals (JSON1 - JSON2)')
    ax6.set_title('Residuals Over Time')
    ax6.grid(True)
else:
    for ax in [ax3, ax4, ax5, ax6]:
        ax.text(0.5, 0.5, 'No overlapping data', transform=ax.transAxes, ha='center', va='center')

# Format x-axis for all time-based plots
for ax in [ax1, ax2, ax5, ax6]:
    ax.tick_params(axis='x', rotation=45)

plt.tight_layout(rect=[0, 0.03, 1, 0.95])
plt.show()


# --- Dynamic Analysis (Ramps & Autocorrelation) ---

# RAMP ANALYSIS
print("\n=== RAMP (VOLATILITY) ANALYSIS ===")
# Calculate the changes (ramps) from one time step to the next
df_merged['JSON1_diff'] = df_merged['JSON1_PV'].diff()
df_merged['JSON2_diff'] = df_merged['JSON2_PV'].diff()
df_merged_ramps = df_merged.dropna() # Remove the first NaN value

# Print statistical metrics for ramps
print("Real Data Ramps (JSON1):")
print(df_merged_ramps['JSON1_diff'].describe())
print("\nSimulation Ramps (JSON2):")
print(df_merged_ramps['JSON2_diff'].describe())

# Visualize the distribution of ramps
plt.figure(figsize=(12, 6))
plt.hist(df_merged_ramps['JSON1_diff'], bins=100, range=(-1, 1), alpha=0.7, label='Real Data Ramps', density=True)
plt.hist(df_merged_ramps['JSON2_diff'], bins=100, range=(-1, 1), alpha=0.7, label='Simulation Ramps', density=True)
plt.title('Distribution of Generation Ramps (Changes per 15 min)')
plt.xlabel('Change in PV Generation (kWh)')
plt.ylabel('Density')
plt.legend()
plt.grid(True)
plt.show()


# AUTOCORRELATION ANALYSIS
print("\n=== AUTOCORRELATION (ACF) ANALYSIS ===")
num_lags = 100

# VISUAL ACF PLOT
fig_acf, (ax_acf1, ax_acf2) = plt.subplots(1, 2, figsize=(16, 6))
fig_acf.suptitle('Autocorrelation Function Comparison', fontsize=16)

# Plot ACF for real data
plot_acf(df_merged['JSON1_PV'], lags=num_lags, ax=ax_acf1, title='Autocorrelation - Real Data (JSON1)')
ax_acf1.grid(True)

# Plot ACF for simulation data
plot_acf(df_merged['JSON2_PV'], lags=num_lags, ax=ax_acf2, title='Autocorrelation - Simulation (JSON2)')
ax_acf2.grid(True)

plt.show()

# QUANTITATIVE ACF ANALYSIS
# Calculate ACF values for both time series
# nlags includes the zero lag, so we get num_lags+1 values
acf_real = acf(df_merged['JSON1_PV'], nlags=num_lags)
acf_sim = acf(df_merged['JSON2_PV'], nlags=num_lags)

# 1. Compare the overall shape of the ACF curves using Pearson correlation
acf_corr, _ = stats.pearsonr(acf_real, acf_sim)
print(f"   Pearson correlation of ACF values: {acf_corr:.4f}")

# 2. Calculate the Mean Squared Error (MSE) between the ACF curves
acf_mse = np.mean((acf_real - acf_sim) ** 2)
print(f"   Mean Squared Error (MSE) of ACF values: {acf_mse:.6f}")

# 3. Specifically compare the 24-hour lag (lag 96 for 15-min data)
lag_24h = 96 
if len(acf_real) > lag_24h:
    val_real_24h = acf_real[lag_24h]
    val_sim_24h = acf_sim[lag_24h]
    diff_24h = abs(val_real_24h - val_sim_24h)
    print(f"   ACF value at 24h lag (Real):      {val_real_24h:.4f}")
    print(f"   ACF value at 24h lag (Simulation):{val_sim_24h:.4f}")
    print(f"   Absolute difference at 24h lag:   {diff_24h:.4f}")