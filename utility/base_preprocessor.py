from abc import ABC, abstractmethod
from typing import List, Optional
from pathlib import Path

from .constants import INGEST_API_JSON_PREFIX, INGEST_API_JSON_SUFFIX
from .ingest_format_validator import validate_load_json, validate_pv_generation_json


class BasePreprocessor(ABC):
    """
    Abstract base class for data preprocessors.
    
    This class defines the common interface and behavior for all preprocessors
    that process household energy data into the ingest API format.
    """
    def __init__(self, source_files: List[str], household_id: int, output_dir: Optional[str] = None, script_dir: Optional[str] = None):
        """
        Initialize the preprocessor.
          Args:
            source_files: List of source file paths to process
            household_id: The household ID to assign to the data
            output_dir: Optional output directory (defaults to script directory)
            script_dir: Optional script directory (for resolving relative source file paths)
        """
        self.script_dir = Path(script_dir) if script_dir else Path.cwd()
        # Convert relative source file paths to absolute paths based on script directory
        self.source_files = []
        for source_file in source_files:
            if Path(source_file).is_absolute():
                self.source_files.append(source_file)
            else:
                self.source_files.append(str(self.script_dir / source_file))
        self.household_id = household_id
        # Default output directory to script directory if not specified
        self.output_dir = Path(output_dir) if output_dir else self.script_dir
    
    def _build_filename(self, core_name: str) -> str:
        """
        Build full filename with prefix and suffix.
        
        Args:
            core_name: Core filename (e.g., "api_consumption_output")
            
        Returns:
            Full filename with prefix and suffix
        """
        return INGEST_API_JSON_PREFIX + core_name + INGEST_API_JSON_SUFFIX
        
    @abstractmethod
    def process_consumption_data(self) -> Optional[str]:
        """
        Process the source files and return consumption data as JSON string.
        
        Returns:
            JSON string containing consumption data in the ingest API format,
            or None if processing failed.
        """
        pass
    
    @abstractmethod
    def process_generation_data(self) -> Optional[str]:
        """
        Process the source files and return generation data as JSON string.
        
        Returns:
            JSON string containing generation data in the ingest API format,
            or None if processing failed.
        """
        pass
    
    def validate_and_save_consumption_data(self, json_string: str, output_filename: str) -> bool:
        """
        Validate consumption JSON data and save it to file.
        
        Args:
            json_string: The JSON string to validate and save
            output_filename: The filename to save the data to
            
        Returns:
            True if validation passed and file was saved successfully, False otherwise
        """
        if not json_string:
            print("No consumption data to validate or save.")
            return False
            
        # Validate the JSON format
        if not validate_load_json(json_string):
            print("Consumption data validation failed.")
            return False
            
        # Save to file
        try:
            output_path = self.output_dir / output_filename
            with open(output_path, 'w') as f:
                f.write(json_string)
            print(f"Successfully wrote consumption JSON output to {output_path}")
            return True
        except IOError as e:
            print(f"Error writing consumption JSON to file {output_path}: {e}")
            return False
    
    def validate_and_save_generation_data(self, json_string: str, output_filename: str) -> bool:
        """
        Validate generation JSON data and save it to file.
        
        Args:
            json_string: The JSON string to validate and save
            output_filename: The filename to save the data to
            
        Returns:
            True if validation passed and file was saved successfully, False otherwise
        """
        if not json_string:
            print("No generation data to validate or save.")
            return False
            
        # Validate the JSON format
        if not validate_pv_generation_json(json_string):
            print("Generation data validation failed.")
            return False
            
        # Save to file
        try:
            output_path = self.output_dir / output_filename
            with open(output_path, 'w') as f:
                f.write(json_string)
            print(f"Successfully wrote generation JSON output to {output_path}")
            return True
        except IOError as e:
            print(f"Error writing generation JSON to file {output_path}: {e}")
            return False
    
    def run_preprocessing(self, consumption_core_name: str, generation_core_name: str) -> None:
        """
        Run the complete preprocessing pipeline: process data, validate, and save.
        
        Args:
            consumption_core_name: Core name for consumption data output (e.g., "api_consumption_output")
            generation_core_name: Core name for generation data output (e.g., "api_generation_output")
        """
        print("Starting preprocessing pipeline...")
        
        # Build full filenames
        consumption_filename = self._build_filename(consumption_core_name)
        generation_filename = self._build_filename(generation_core_name)
        
        # Process consumption data
        print("Processing consumption data...")
        consumption_json = self.process_consumption_data()
        if consumption_json:
            consumption_success = self.validate_and_save_consumption_data(
                consumption_json, consumption_filename
            )
            if not consumption_success:
                print("Failed to validate or save consumption data.")
        else:
            print("Failed to process consumption data.")
        
        # Process generation data
        print("Processing generation data...")
        generation_json = self.process_generation_data()
        if generation_json:
            generation_success = self.validate_and_save_generation_data(
                generation_json, generation_filename
            )
            if not generation_success:
                print("Failed to validate or save generation data.")
        else:
            print("Failed to process generation data.")
        
        print("Preprocessing pipeline completed.")
