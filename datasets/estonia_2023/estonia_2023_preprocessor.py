import sys
from pathlib import Path
import pandas as pd
import json
import traceback
from typing import Optional, Dict, Any

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utility.base_preprocessor import BasePreprocessor

# --- Constants ---
SOURCE_FILENAMES = ["downloaded_estonia_2023.csv"]  # List of source files
LOAD_JSON_NAME = "consumption_output"  # Core name without prefix/suffix
GENERATION_JSON_NAME = "generation_output"  # Core name without prefix/suffix

HOUSEHOLD_ID = 1
LOCAL_TIMEZONE = "Europe/Tallinn"  # Timezone of the input data
OUTPUT_TIMEZONE = "UTC"            # Desired output timezone

# DST dates for Estonia 2023
DST_START_DATE = "2023-03-26"  # DST start - need to remove constant-filled hour
DST_END_DATE = "2023-10-29"    # DST end - need to insert synthetic fallback hour

class Estonia2023Preprocessor(BasePreprocessor):
    """
    Estonia 2023 dataset preprocessor implementation.
    
    Processes Estonian household energy data from 2023 to the ingest API format.
    """
    
    def _handle_dst_artifacts(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Handle DST artifacts in the Estonia 2023 dataset:
        1. Remove constant-filled hour during DST start (2023-03-26 03:00-04:00)
        2. Insert synthetic fallback hour during DST end (2023-10-29 02:00-03:00)
        """
        print("Handling DST artifacts...")
        # Handle DST start - remove constant-filled hour
        dst_start = pd.to_datetime(DST_START_DATE + " 03:00:00")
        dst_start_end = pd.to_datetime(DST_START_DATE + " 04:00:00")
        # Find rows in the constant-filled hour (03:00-04:00 on DST start)
        dst_start_mask = (df['Time'] >= dst_start) & (df['Time'] < dst_start_end)
        if dst_start_mask.any():
            print(f"Removing {dst_start_mask.sum()} rows from DST start constant-filled hour")
            df = df[~dst_start_mask].copy()
        # Handle DST end - insert synthetic fallback hour
        df = self._insert_synthetic_fallback_hour(df)
        print("DST artifacts handled.")
        return df

    def _insert_synthetic_fallback_hour(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Insert synthetic data for the missing fallback hour during DST end.
        Creates data for 02:00-03:00 (fallback) by interpolating from surrounding hours.
        """
        dst_end_date = pd.to_datetime(DST_END_DATE)
        # Find the hour before (01:00-02:00) and after (03:00-04:00) the missing fallback hour
        hour_before_start = dst_end_date + pd.Timedelta(hours=1)  # 01:00
        hour_before_end = dst_end_date + pd.Timedelta(hours=2)    # 02:00
        hour_after_start = dst_end_date + pd.Timedelta(hours=3)   # 03:00
        hour_after_end = dst_end_date + pd.Timedelta(hours=4)     # 04:00
        # Get data from hours before and after
        before_mask = (df['Time'] >= hour_before_start) & (df['Time'] < hour_before_end)
        after_mask = (df['Time'] >= hour_after_start) & (df['Time'] < hour_after_end)
        before_data = df[before_mask].copy()
        after_data = df[after_mask].copy()
        if not before_data.empty and not after_data.empty:
            print("Inserting synthetic fallback hour for DST end")
            # Create synthetic timestamps for the fallback hour (02:00-03:00)
            synthetic_rows = []
            for _, before_row in before_data.iterrows():
                # Find corresponding time in the after hour
                time_offset = before_row['Time'] - hour_before_start
                fallback_time = hour_before_end + time_offset  # 02:00 + offset
                after_time = hour_after_start + time_offset    # 03:00 + offset
                # Find matching row in after_data
                matching_after = after_data[after_data['Time'] == after_time]
                if not matching_after.empty:
                    # Create synthetic row by averaging before and after values
                    synthetic_row = before_row.copy()
                    synthetic_row['Time'] = fallback_time
                    # Average numeric columns (exclude 'Time')
                    for col in df.columns:
                        if col != 'Time' and pd.api.types.is_numeric_dtype(df[col]):
                            before_val = before_row[col]
                            after_val = matching_after.iloc[0][col]
                            if pd.notna(before_val) and pd.notna(after_val):
                                synthetic_row[col] = (before_val + after_val) / 2
                    synthetic_rows.append(synthetic_row)
            if synthetic_rows:
                synthetic_df = pd.DataFrame(synthetic_rows)
                df = pd.concat([df, synthetic_df], ignore_index=True)
                df.sort_values('Time', inplace=True)
                print(f"Added {len(synthetic_rows)} synthetic rows for DST fallback hour")
        return df
    
    def _process_timestamps(self, df: pd.DataFrame) -> pd.DataFrame:
        print("Processing timestamps...")
        df['Time'] = pd.to_datetime(df['Time'], errors='coerce')  # Coerce parsing errors to NaT
        df.dropna(subset=['Time'], inplace=True)  # Remove rows where time parsing failed

        # Handle DST artifacts before timezone localization
        df = self._handle_dst_artifacts(df)

        # Localize to Estonia time
        # Using 'NaT' for ambiguous times is often safer if 'infer' fails.
        # 'nonexistent' handles the spring-forward gap.
        df['Time'] = df['Time'].dt.tz_localize(
            LOCAL_TIMEZONE,
            ambiguous='NaT',
            nonexistent='NaT'
        )
        # Drop rows that became NaT due to ambiguous or non-existent times
        df.dropna(subset=['Time'], inplace=True)

        # Convert to UTC
        df['Time'] = df['Time'].dt.tz_convert(OUTPUT_TIMEZONE)
        df.set_index('Time', inplace=True)
        print("Timestamps processed.")
        
        return df
    
    def _clean_numeric_column(self, df: pd.DataFrame, column_name: str) -> pd.DataFrame:
        print(f"Converting {column_name} to numeric and cleaning...")
        df[column_name] = pd.to_numeric(df[column_name], errors='coerce')
        df.dropna(subset=[column_name], inplace=True)
        print(f"{column_name} cleaned.")
        
        return df
    
    def _resample_and_calculate_kwh(self, df: pd.DataFrame, column_name: str, output_column: str) -> pd.DataFrame:
        print("Resampling data to 15-minute intervals...")
        # Initial resample on UTC index to align to 15-min grid
        resampled = df[[column_name]].resample('15min').mean()
        print("Data resampled.")

        # Reindex to ensure continuous UTC series
        full_index = pd.date_range(
            start=resampled.index.min(),
            end=resampled.index.max(),
            freq='15min',
            tz=OUTPUT_TIMEZONE
        )
        resampled = resampled.reindex(full_index)
        print("Reindexed to continuous 15-min UTC grid.")

        # Interpolate missing values over time
        print(f"Interpolating missing {column_name} values...")
        resampled[column_name] = resampled[column_name].interpolate(method='time')
        print("Interpolation complete.")

        # Calculate kWh for each 15-min interval
        print(f"Calculating {output_column}...")
        resampled[output_column] = resampled[column_name] * 0.25
        print(f"{output_column} calculated.")

        # Drop any remaining NaN in output_column
        resampled.dropna(subset=[output_column], inplace=True)
        return resampled
    
    def _build_json_payload(self, df: pd.DataFrame, value_column: str, additional_fields: Dict[str, Any] = None) -> str:
        print("Building JSON payload...")
        api_payload: Dict[str, Any] = {
            "data": []
        }
        
        # Add any additional fields
        if additional_fields:
            api_payload.update(additional_fields)

        for timestamp, row in df.iterrows():
            formatted_time = timestamp.strftime('%Y-%m-%dT%H:%M:%SZ')
            api_payload["data"].append({
                "time": formatted_time,
                "household_id": self.household_id,
                value_column: round(row[value_column], 3)
            })
        print("JSON payload built.")

        return json.dumps(api_payload, indent=4)
    
    def process_consumption_data(self) -> Optional[str]:
        """
        Reads and processes energy data from a CSV to a 15-minute resolution JSON.
        """
        for source_file in self.source_files:
            print(f"Starting to process {source_file}...")
            try:
                print("Reading CSV file...")
                df = pd.read_csv(source_file)
                print("CSV file read.")

                # Process timestamps
                df = self._process_timestamps(df)
                
                # Clean numeric data
                df = self._clean_numeric_column(df, 'Total Load')

                if df.empty:
                    print("No valid data after cleaning and conversions.")
                    return json.dumps({"data": [], "simulate_pv_generation": "true"}, indent=4)

                # Resample and calculate consumption
                aggregated_df = self._resample_and_calculate_kwh(df, 'Total Load', 'consumption_kwh')

                # Build JSON payload
                return self._build_json_payload(aggregated_df, 'consumption_kwh')

            except FileNotFoundError:
                print(f"Error: File not found at {source_file}")
                return None
            except Exception as e:
                print(f"An error occurred. Exception type: {type(e).__name__}")
                print(f"Exception message: {str(e)}")
                print("Full Traceback:")
                traceback.print_exc()
                return None
        
        return None

    def process_generation_data(self) -> Optional[str]:
        """
        Reads and processes generation data from a CSV to a 15-minute resolution JSON.
        """
        for source_file in self.source_files:
            print(f"Starting to process generation data from {source_file}...")
            try:
                print("Reading CSV file for generation...")
                df = pd.read_csv(source_file, decimal=',')
                print("CSV file read.")

                # Process timestamps
                df = self._process_timestamps(df)

                generation_column = 'Total PV Gen'
                if generation_column not in df.columns:
                    print("No generation column 'Total PV Gen' found in the CSV.")
                    return json.dumps({"data": []}, indent=4)

                # Clean numeric data
                df = self._clean_numeric_column(df, generation_column)

                if df.empty:
                    print("No valid generation data after cleaning and conversions.")
                    return json.dumps({"data": []}, indent=4)

                # Resample and calculate generation
                aggregated_df = self._resample_and_calculate_kwh(df, generation_column, 'generation_kwh')

                # Build JSON payload
                return self._build_json_payload(aggregated_df, 'generation_kwh')

            except Exception as e:
                print(f"An error occurred processing generation data. Exception type: {type(e).__name__}")
                print(f"Exception message: {str(e)}")
                print("Full Traceback:")
                traceback.print_exc()
                return None
        
        return None

# --- Main execution ---
if __name__ == "__main__":
    # Create preprocessor instance
    preprocessor = Estonia2023Preprocessor(
        source_files=SOURCE_FILENAMES,
        household_id=HOUSEHOLD_ID,
        script_dir=str(Path(__file__).parent)   # Look for source files in same directory as script
    )
    
    # Run the complete preprocessing pipeline
    preprocessor.run_preprocessing(
        consumption_core_name=LOAD_JSON_NAME,
        generation_core_name=GENERATION_JSON_NAME
    )
