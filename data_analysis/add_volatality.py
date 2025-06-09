import pandas as pd
import numpy as np
import os
import json
from typing import List, Dict, Any

def add_realistic_volatility_final(
    simulation_data: List[Dict[str, Any]],
    target_ramp_std: float,
    base_ramp_std: float,
    amplification_factor: float = 3.5,  # Empirically determined tuning parameter
    random_seed: int = 42
) -> List[Dict[str, Any]]:
    """
    Adds realistic volatility to simulated PV generation data by adding
    scaled, amplified, and controlled white noise.

    Args:
        simulation_data: A list of dictionaries representing the time series.
        target_ramp_std: The target standard deviation of the ramps (absolute kWh).
        base_ramp_std: The standard deviation of the ramps from the clean simulation.
        amplification_factor: A factor to boost the noise strength to compensate
                              for the subsequent scaling.
        random_seed: Fixed seed for deterministic results.

    Returns:
        A list of dictionaries with adjusted 'generation_kwh' values.
    """
    if not simulation_data:
        return []

    # Set random seed for deterministic results
    np.random.seed(random_seed)

    df = pd.DataFrame(simulation_data)
    df['time'] = pd.to_datetime(df['time'])
    df = df.set_index('time')

    # --- FINAL NOISE CALCULATION ---

    # 1. Calculate the theoretically required variance for the noise to be added.
    # The variance of the ramps (changes) increases by 2 * Var(Noise).
    target_ramp_variance = target_ramp_std**2
    base_ramp_variance = base_ramp_std**2
    
    noise_variance = (target_ramp_variance - base_ramp_variance) / 2.0
    
    if noise_variance < 0:
        print("Warning: Target volatility is already lower than base. No noise added.")
        noise_variance = 0
    
    noise_std = np.sqrt(noise_variance)

    # 2. Amplify the noise standard deviation to compensate for the scaling effect.
    amplified_noise_std = noise_std * amplification_factor

    # 3. Generate the amplified noise signal.
    noise = np.random.normal(loc=0.0, scale=amplified_noise_std, size=len(df))

    # 4. Scale the noise by the generation power to avoid adding noise at night.
    # Noise is stronger when the sun is shining brightly.
    max_gen = df['generation_kwh'].max()
    if max_gen > 0:
        # This scaling factor ensures noise is proportional to the generation level.
        scaling_factor = df['generation_kwh'] / max_gen
        noise *= scaling_factor.values
        
    # 5. Add the controlled noise to the original values.
    df['generation_kwh'] += noise

    # 6. Ensure that generation cannot be negative after adding noise.
    df['generation_kwh'] = df['generation_kwh'].clip(lower=0)
    
    # Convert back to the original list of dictionaries format.
    df = df.reset_index()
    processed_data = df.to_dict('records')
    for record in processed_data:
        record['time'] = record['time'].strftime('%Y-%m-%dT%H:%M:%SZ')

    return processed_data

# --- Example Usage ---
if __name__ == '__main__':
    # --- GENERALIZED POST-PROCESSING WORKFLOW ---

    # 1. Define universal constants based on real-world data analysis
    # The target volatility is ~6% of the system's max power output.
    TARGET_RELATIVE_RAMP_STD = 0.06 
    
    # Adjust the file path to your simulation file
    JSON_FILE_PATH = os.path.join(
        os.path.dirname(__file__),
        "pv_series/test.json"
    )

    with open(JSON_FILE_PATH, 'r') as file:
        sample_data = json.load(file)

    # 2. Calculate site-specific parameters from the simulation data
    if not sample_data:
        print("Input data is empty. Exiting.")
    else:
        df_sim = pd.DataFrame(sample_data)
        
        # a) The maximum power output of this specific simulation
        max_power_sim = df_sim['generation_kwh'].max()
        
        if max_power_sim > 0:
            # b) The base volatility (ramp std) of this specific simulation
            base_ramp_std = df_sim['generation_kwh'].diff().std()

            # c) The absolute target volatility for this site
            target_ramp_std_absolute = max_power_sim * TARGET_RELATIVE_RAMP_STD

            print("--- Applying GENERALIZED realistic volatility post-processing ---")
            print(f"Max simulation power: {max_power_sim:.2f} kWh")
            print(f"Base ramp std: {base_ramp_std:.4f}")
            print(f"Calculated absolute target ramp std: {target_ramp_std_absolute:.4f}")

            # 3. Call the function with the dynamically calculated parameters
            volatile_data = add_realistic_volatility_final(
                simulation_data=sample_data,
                target_ramp_std=target_ramp_std_absolute,
                base_ramp_std=base_ramp_std
                # The default amplification_factor of 3.5 is used here.
            )
            
            # 4. Save the processed data
            output_file_path = JSON_FILE_PATH.replace('.json', '_volatile.json')
            with open(output_file_path, 'w') as file:
                json.dump(volatile_data, file, indent=2)
            
            print(f"\n--- Saved volatile data to: {output_file_path} ---")
            print("--- Please run the analysis script on the new '_volatile.json' file. ---")
        else:
            print("Simulation produced no power. Skipping volatility processing.")
            # Optionally, still save the output file so downstream processes don't fail
            output_file_path = JSON_FILE_PATH.replace('.json', '_volatile.json')
            with open(output_file_path, 'w') as file:
                json.dump(sample_data, file, indent=2)