import sys
from pathlib import Path
import json
from typing import Optional, Any, List, Dict
from datetime import datetime

import pandas as pd
import h5py

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from utility.base_preprocessor import BasePreprocessor

# --- Constants for LowerSaxonyPreprocessor ---
# Source files for the Lower Saxony dataset (HDF5 format)
SOURCE_FILENAMES_HDF5 = ["downloaded_2018_data_15min.hdf5",
                         "downloaded_2019_data_15min.hdf5",
                         "downloaded_2020_data_15min.hdf5"]

# User-selectable parameters for data extraction
SELECTED_HOUSEHOLD_IDENTIFIER = "NO_PV/SFH3"  # Example: "NO_PV/SFH10", "WITH_PV/SFH13", "MISC/PV1/PV/INVERTER/EAST"
START_DATE_STR = "2018-05-06"  # YYYY-MM-DD
END_DATE_STR = "2020-12-31"    # YYYY-MM-DD (Note: original data typically ends 31-12-2020)

# Control whether to include heatpump data in consumption calculations
INCLUDE_HEATPUMP = False  # Set to False to only use household data, excluding heatpump

# Default household ID
DEFAULT_HOUSEHOLD_ID_INT = 1

# Core names for output files (prefix and suffix will be added by BasePreprocessor logic)
LOAD_JSON_NAME = "consumption_output"
GENERATION_JSON_NAME = "generation_output"


class LowerSaxonyPreprocessor(BasePreprocessor):
    """
    Preprocessor for the WPuQ household and heat pump electric load profiles dataset.
    Extracts data for a specific household (identified by a string) and time range
    from HDF5 files.
    """

    def __init__(self,
                 source_files: List[str],
                 household_id: int, # Integer ID required by BasePreprocessor
                 household_identifier: str, # String identifier for this specific preprocessor
                 start_date: str,
                 end_date: str,
                 include_heatpump: bool = True,
                 output_dir: Optional[str] = None,
                 script_dir: Optional[str] = None):
        """
        Initialize the LowerSaxonyPreprocessor.

        Args:
            source_files: List of source HDF5 file paths.
            household_id: Integer household ID.
            household_identifier: String identifier for the household/entity (e.g., "NO_PV/SFH10").
            start_date: Start date for data extraction (YYYY-MM-DD).
            end_date: End date for data extraction (YYYY-MM-DD).
            include_heatpump: Whether to include heatpump data in consumption calculations.
            output_dir: Optional output directory.
            script_dir: Optional script directory (for resolving relative paths).
        """
        super().__init__(source_files, household_id, output_dir, script_dir)
        self.household_identifier = household_identifier
        self.include_heatpump = include_heatpump
        try:
            self.start_date_dt = pd.to_datetime(start_date, utc=True)
            # Make end_date inclusive for the whole day
            self.end_date_dt = pd.to_datetime(end_date, utc=True).replace(hour=23, minute=59, second=59, microsecond=999999)
        except ValueError as e:
            # Propagate error for handling in main or by caller
            raise ValueError(f"Invalid date format for start_date or end_date: {e}. Use YYYY-MM-DD.")

    def _load_data_from_hdf5(self, hdf5_path: Path, hdf5_key_base: str) -> Optional[pd.DataFrame]:
        """
        Loads and combines data for a given base key from an HDF5 file.
        It looks for 'P' (active power in Watts) and 'idx' (unix timestamp).
        For households, it aggregates "HOUSEHOLD" and "HEATPUMP" feeds if present.
        For PV inverters, it loads data directly from the 'table' dataset.
        """
        try:
            with h5py.File(hdf5_path, 'r') as hf:
                all_series_data = [] # Store Series of data

                # Check if the key_base exists in the HDF5 file
                if hdf5_key_base in hf:
                    base_object = hf[hdf5_key_base]
                    
                    # Check if this is a PV inverter path (contains 'INVERTER' and has direct 'table' dataset)
                    if 'INVERTER' in hdf5_key_base and isinstance(base_object, h5py.Group) and 'table' in base_object:
                        # Handle PV inverter data structure
                        dataset = base_object['table']
                        if isinstance(dataset, h5py.Dataset):
                            if ('P_TOT' in dataset.dtype.names and 'index' in dataset.dtype.names):
                                data_array = dataset[:]
                                df_temp = pd.DataFrame()
                                df_temp['timestamp'] = pd.to_datetime(data_array['index'], unit='s', utc=True)
                                df_temp['value'] = data_array['P_TOT']
                                df_temp = df_temp.set_index('timestamp')
                                all_series_data.append(df_temp['value'])
                            else:
                                print(f"Warning: PV inverter dataset {hdf5_key_base}/table in {hdf5_path.name} lacks required P_TOT/index fields. Skipping.")
                    else:
                        # Handle household data structure
                        feeds_to_check = ["HOUSEHOLD"]
                        if self.include_heatpump:
                            feeds_to_check.append("HEATPUMP")
                        for feed_type in feeds_to_check:
                            full_key = f"{hdf5_key_base}/{feed_type}"
                            if full_key in hf:
                                feed_object = hf[full_key]
                                dataset = feed_object['table']
                                # Try both P_TOT/index and P/idx field combinations
                                if ('P_TOT' in dataset.dtype.names and 'index' in dataset.dtype.names):
                                    data_array = dataset[:]
                                    df_temp = pd.DataFrame()
                                    df_temp['timestamp'] = pd.to_datetime(data_array['index'], unit='s', utc=True)
                                    df_temp[f'value_{feed_type.lower()}'] = data_array['P_TOT']
                                    df_temp = df_temp.set_index('timestamp')
                                    all_series_data.append(df_temp[f'value_{feed_type.lower()}'])
                                else:
                                    print(f"Warning: Dataset {full_key}/table in {hdf5_path.name} lacks required power/timestamp fields. Skipping.")
                else:
                    print(f"Warning: Key {hdf5_key_base} not found in {hdf5_path.name}")
                    return None

                if not all_series_data:
                    return None

                # Concatenate all found series (e.g., household + heatpump, or just one PV series)
                combined_df = pd.concat(all_series_data, axis=1)

                if combined_df.shape[1] > 1: # Multiple feeds were found (e.g. HOUSEHOLD + HEATPUMP)
                    # Summing rows, min_count=1 ensures that if one component is NaN,
                    # it doesn't make the whole sum NaN unless all are NaN.
                    return combined_df.sum(axis=1, min_count=1).rename('value').to_frame()
                elif not combined_df.empty: # Single feed was found
                    return combined_df.rename(columns={combined_df.columns[0]: 'value'})
                else:
                    return None
        except FileNotFoundError:
            print(f"Error: HDF5 file not found at {hdf5_path}. This should be caught earlier.")
            return None
        except KeyError as e:
            print(f"Warning: Key {e} not found in {hdf5_path.name} for identifier {hdf5_key_base}.")
            return None
        except Exception as e:
            print(f"Error reading HDF5 file {hdf5_path.name} for key {hdf5_key_base}: {e}")
            return None

    def _process_data_common(self, is_generation: bool) -> Optional[str]:
        """
        Common data processing logic for consumption or generation.
        Reads HDF5 files, filters by date, converts to kWh, and formats as JSON.
        """
        target_identifier = self.household_identifier
        action_type = "generation" if is_generation else "consumption"

        # Check if this is a PV inverter identifier
        target_upper = target_identifier.upper()
        is_pv_inverter = "INVERTER" in target_upper
        has_pv = ("WITH_PV" in target_upper or 
                 ("PV" in target_upper and "NO_PV" not in target_upper) or 
                 "INVERTER" in target_upper)

        if is_generation:
            # For generation, only process if the identifier seems to be a PV system
            if not has_pv:
                print(f"Identifier '{target_identifier}' does not appear to be a PV generation source. "
                      f"Skipping {action_type} processing. Returning empty dataset for API.")
                return json.dumps({"data": []}, indent=4) # Valid empty JSON for API
        else:
            # For consumption, skip PV inverter data (inverters don't consume, they generate)
            if is_pv_inverter:
                print(f"Identifier '{target_identifier}' is a PV inverter (generation source). "
                      f"Skipping {action_type} processing. Returning empty dataset for API.")
                return json.dumps({"data": []}, indent=4) # Valid empty JSON for API

        print(f"Processing {action_type} data for '{target_identifier}'...")
        all_data_dfs: List[pd.DataFrame] = []

        for source_file_str in self.source_files: # self.source_files are absolute paths from BasePreprocessor
            source_file_path = Path(source_file_str)
            print(f"Processing file: {source_file_path.name}")

            df_yearly = self._load_data_from_hdf5(source_file_path, target_identifier)
            if df_yearly is not None and not df_yearly.empty:
                all_data_dfs.append(df_yearly)

        if not all_data_dfs:
            print(f"No data found for identifier '{target_identifier}' across all source files.")
            return json.dumps({"data": []}, indent=4) # Valid empty JSON

        # Concatenate data from all yearly files
        full_data_df = pd.concat(all_data_dfs)
        if full_data_df.empty:
             print(f"Concatenated data is empty for '{target_identifier}'.")
             return json.dumps({"data": []}, indent=4)

        full_data_df = full_data_df.sort_index() # Ensure chronological order
        full_data_df = full_data_df[~full_data_df.index.duplicated(keep='first')] # Remove duplicates

        # Filter by date range
        filtered_df = full_data_df.loc[self.start_date_dt:self.end_date_dt]

        if filtered_df.empty:
            print(f"No data found for identifier '{target_identifier}' in the specified date range: "
                  f"{self.start_date_dt.strftime('%Y-%m-%d')} to {self.end_date_dt.strftime('%Y-%m-%d')}")
            return json.dumps({"data": []}, indent=4)        # Convert power (W) to energy (kWh) for 15-minute intervals
        # Energy (kWh) = (Power (W) * 15/60 h) / 1000 = Power (W) / 4000
        filtered_df = filtered_df.copy()  # Avoid SettingWithCopyWarning
        filtered_df['value'] = pd.to_numeric(filtered_df['value'], errors='coerce')
        filtered_df = filtered_df.dropna(subset=['value']) # Remove rows where power is not numeric

        filtered_df['value_kwh'] = filtered_df['value'] / 4000.0 # Prepare API payload
        api_payload_data: List[Dict[str, Any]] = []
        for timestamp, row in filtered_df.iterrows():
            data_point = {
                "time": timestamp.strftime('%Y-%m-%dT%H:%M:%SZ'), # ISO 8601 format UTC
                "household_id": self.household_id, # Integer household ID from BasePreprocessor
            }
            
            if is_generation:
                data_point["generation_kwh"] = round(row['value_kwh'], 6)
            else:
                data_point["consumption_kwh"] = round(row['value_kwh'], 6)
            
            api_payload_data.append(data_point)

        final_payload: Dict[str, Any] = {"data": api_payload_data}
        if not is_generation: # Add simulate_pv_generation only for consumption
            final_payload["simulate_pv_generation"] = "true"

        return json.dumps(final_payload, indent=4)


    def process_consumption_data(self) -> Optional[str]:
        """
        Process consumption data from HDF5 source files.
        Combines "HOUSEHOLD" and "HEATPUMP" feeds for the selected identifier.
        """
        print("Processing consumption data (Lower Saxony HDF5)...")
        try:
            return self._process_data_common(is_generation=False)
        except Exception as e:
            print(f"Error processing consumption data: {e}")
            import traceback
            traceback.print_exc()
            return None # Ensure None is returned on error as per method signature

    def process_generation_data(self) -> Optional[str]:
        """
        Process generation data from HDF5 source files.
        Only processes if the household_identifier points to a PV system.
        """
        print("Processing generation data (Lower Saxony HDF5)...")
        try:
            return self._process_data_common(is_generation=True)
        except Exception as e:
            print(f"Error processing generation data: {e}")
            import traceback
            traceback.print_exc()
            return None


# --- Main execution ---
if __name__ == "__main__":
    # Determine the script's directory for resolving relative paths (source files, output)
    # Path(__file__).parent is the directory of the current script.
    current_script_directory = str(Path(__file__).resolve().parent)

    print("--- Initializing LowerSaxonyPreprocessor ---")
    print(f"Selected Household Identifier: {SELECTED_HOUSEHOLD_IDENTIFIER}")
    print(f"Date Range: {START_DATE_STR} to {END_DATE_STR}")
    print(f"Source HDF5 Files: {', '.join(SOURCE_FILENAMES_HDF5)}")
    print(f"Script Directory (base for relative paths): {current_script_directory}")
    print(f"Output Directory (defaulting to script_dir via BasePreprocessor): {current_script_directory}")
    print(f"Note: Data in HDF5 files typically ends by 2020-12-31. Requested end date is {END_DATE_STR}.")

    try:      
        preprocessor = LowerSaxonyPreprocessor(
            source_files=SOURCE_FILENAMES_HDF5,
            household_id=DEFAULT_HOUSEHOLD_ID_INT,
            household_identifier=SELECTED_HOUSEHOLD_IDENTIFIER,
            start_date=START_DATE_STR,
            end_date=END_DATE_STR,
            include_heatpump=INCLUDE_HEATPUMP,
            script_dir=current_script_directory,
            output_dir=current_script_directory  # Defaulting output to script_dir
        )   

        sanitized_id = SELECTED_HOUSEHOLD_IDENTIFIER.replace('/', '_').replace('\\', '_')
        preprocessor.run_preprocessing(
            consumption_core_name=f"{LOAD_JSON_NAME}_{sanitized_id}",
            generation_core_name=f"{GENERATION_JSON_NAME}_{sanitized_id}"
        )

    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    print("--- Lower Saxony Preprocessing Script Completed ---")
