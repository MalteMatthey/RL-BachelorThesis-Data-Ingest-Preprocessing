import sys
from pathlib import Path
import json
from typing import Optional, Any

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utility.base_preprocessor import BasePreprocessor

# --- Constants ---
SOURCE_FILENAMES = ["downloaded_template_data.csv"]  # List of source files to process
HOUSEHOLD_ID = 1  # Default household ID
LOAD_JSON_NAME = "api_consumption_output"  # Core name, prefix and suffix will be added automatically
GENERATION_JSON_NAME = "api_generation_output"  # Core name, prefix and suffix will be added automatically


class TemplatePreprocessor(BasePreprocessor):
    """
    Template preprocessor implementation.
    
    This serves as a template/example for implementing specific preprocessors
    that inherit from BasePreprocessor. Replace the TODO sections with actual
    data processing logic specific to your dataset.
    """
    
    def process_consumption_data(self) -> Optional[str]:
        """
        Process consumption data from source files.
        
        Returns:
            JSON string containing consumption data or None if processing failed.
        """
        print("Processing consumption data...")
        
        try:
            # Initialize the API payload structure
            api_payload: dict[str, Any] = {
                "data": [],
                "simulate_pv_generation": "true"  # Optional field
            }
            
            for source_file in self.source_files:
                print(f"Processing file: {source_file}")
                
                # Check if file exists
                if not Path(source_file).exists():
                    print(f"Warning: Source file {source_file} does not exist. Skipping.")
                    continue
                
                # TODO: Replace this section with actual data processing logic
                # Typical steps include:
                # 1. Read data file (CSV, Excel, etc.)
                # 2. Parse and clean timestamps
                # 3. Convert to UTC timezone
                # 4. Resample data to required resolution (e.g., 15 minutes)
                # 5. Convert power values to kWh
                # 6. Build API payload with proper format
                
                pass  # Remove this when implementing actual logic
            
            return json.dumps(api_payload, indent=4)
            
        except Exception as e:
            print(f"Error processing consumption data: {e}")
            return None
    
    def process_generation_data(self) -> Optional[str]:
        """
        Process generation data from source files.
        
        Returns:
            JSON string containing generation data or None if processing failed.
        """
        print("Processing generation data...")
        
        try:
            # Initialize the API payload structure
            api_payload: dict[str, Any] = {
                "data": []
            }
            
            for source_file in self.source_files:
                print(f"Processing file for generation: {source_file}")
                
                # Check if file exists
                if not Path(source_file).exists():
                    print(f"Warning: Source file {source_file} does not exist. Skipping.")
                    continue
                
                # TODO: Replace this section with actual generation data processing logic
                # Similar steps to consumption processing but for generation data
                # Look for generation/PV columns in your data files
                
                pass  # Remove this when implementing actual logic
            
            return json.dumps(api_payload, indent=4)
            
        except Exception as e:
            print(f"Error processing generation data: {e}")
            return None


# --- Main execution ---
if __name__ == "__main__":
    # Create preprocessor instance
    preprocessor = TemplatePreprocessor(
        source_files=SOURCE_FILENAMES,
        household_id=HOUSEHOLD_ID,
        script_dir=str(Path(__file__).parent)   # Look for source files and save output in same directory as script
    )
    # Run the preprocessing pipeline
    # This will process data, validate format, and save to files
    preprocessor.run_preprocessing(
        consumption_core_name=LOAD_JSON_NAME,
        generation_core_name=GENERATION_JSON_NAME
    )
