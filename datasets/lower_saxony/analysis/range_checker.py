import sys
from pathlib import Path
import json
from typing import Dict, List, Tuple
from datetime import datetime
import pandas as pd
import h5py

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

# Source files for the Lower Saxony dataset (HDF5 format)
SOURCE_FILENAMES_HDF5 = ["../downloaded_2018_data_15min.hdf5",
                         "../downloaded_2019_data_15min.hdf5", 
                         "../downloaded_2020_data_15min.hdf5"]

# Households to analyze (SFH3 through SFH40)
HOUSEHOLDS_TO_ANALYZE = [f"SFH{i}" for i in range(3, 41)]

# PV categorization
WITH_PV_HOUSEHOLDS = ["SFH13", "SFH15", "SFH26", "SFH33"]
NO_PV_HOUSEHOLDS = [h for h in HOUSEHOLDS_TO_ANALYZE if h not in WITH_PV_HOUSEHOLDS]

# Gap threshold: if gap between consecutive timestamps is more than this, consider it a break
MAX_GAP_MINUTES = 30  # 15 minutes (should be 15 for continuous data)


class LowerSaxonyRangeChecker:
    """
    Analyzes HDF5 files to find continuous time ranges for Lower Saxony households.
    """

    def __init__(self, source_files: List[str], script_dir: str):
        """
        Initialize the range checker.
        
        Args:
            source_files: List of HDF5 filenames (relative to script_dir)
            script_dir: Directory containing the script and source files
        """
        self.script_dir = Path(script_dir)
        self.source_files = [self.script_dir / filename for filename in source_files]
        
        # Verify source files exist
        for file_path in self.source_files:
            if not file_path.exists():
                raise FileNotFoundError(f"Source file not found: {file_path}")

    def _get_household_identifier(self, household: str) -> str:
        """
        Get the full identifier for a household based on PV status.
        
        Args:
            household: Base household name (e.g., "SFH3")
            
        Returns:
            Full identifier (e.g., "NO_PV/SFH3" or "WITH_PV/SFH13")
        """          
        if household in WITH_PV_HOUSEHOLDS:
            return f"WITH_PV/{household}"
        else:
            return f"NO_PV/{household}"

    def _load_timestamps_and_data_from_hdf5(self, hdf5_path: Path, household_identifier: str) -> Tuple[List[pd.Timestamp], List[pd.Timestamp]]:
        """
        Load all timestamps and valid data timestamps for a given household from an HDF5 file.
        
        Args:
            hdf5_path: Path to the HDF5 file
            household_identifier: Full household identifier (e.g., "NO_PV/SFH3")
            
        Returns:
            Tuple of (all_timestamps, valid_data_timestamps)
        """
        all_timestamps = []
        valid_timestamps = []
        
        try:
            with h5py.File(hdf5_path, 'r') as hf:
                # Check if the household exists in this file
                if household_identifier not in hf:
                    return all_timestamps, valid_timestamps
                
                # Look for HOUSEHOLD data (all households should have this)
                household_key = f"{household_identifier}/HOUSEHOLD"
                if household_key in hf:
                    dataset = hf[household_key]['table']
                    
                    # Handle different field name combinations for timestamp
                    if 'index' in dataset.dtype.names:
                        time_field = 'index'
                    elif 'idx' in dataset.dtype.names:
                        time_field = 'idx'
                    else:
                        print(f"Warning: No timestamp field found in {household_key} in {hdf5_path.name}")
                        return all_timestamps, valid_timestamps
                    
                    # Handle different field name combinations for power (should be P_TOT)
                    if 'P_TOT' in dataset.dtype.names:
                        power_field = 'P_TOT'
                    else:
                        print(f"Warning: No P_TOT field found in {household_key} in {hdf5_path.name}")
                        print(f"Available fields: {list(dataset.dtype.names)}")
                        return all_timestamps, valid_timestamps
                    
                    # Extract data
                    data_array = dataset[:]
                    
                    # Convert to pandas for easier handling
                    df = pd.DataFrame({
                        'timestamp': pd.to_datetime(data_array[time_field], unit='s', utc=True),
                        'power': data_array[power_field]
                    })
                    
                    # All timestamps (regardless of data validity)
                    all_timestamps = df['timestamp'].tolist()
                    
                    # Filter out NaN values and zeros for valid data
                    valid_data = df.dropna(subset=['power'])
                    valid_data = valid_data[valid_data['power'] != 0]  # Remove zero values too
                    
                    if not valid_data.empty:
                        valid_timestamps = valid_data['timestamp'].tolist()
                    
                    # Debug info for problematic households
                    if household_identifier.endswith('SFH20'):
                        total_records = len(df)
                        nan_records = df['power'].isna().sum()
                        zero_records = (df['power'] == 0).sum()
                        valid_records = len(valid_data)
                        
                        print(f"  DEBUG {hdf5_path.name} - Total: {total_records}, NaN: {nan_records}, Zero: {zero_records}, Valid: {valid_records}")
                        
                        # Monthly breakdown for 2018
                        if '2018' in hdf5_path.name:
                            df['month'] = df['timestamp'].dt.month
                            monthly_stats = df.groupby('month').agg({
                                'power': ['count', lambda x: x.isna().sum(), lambda x: (x == 0).sum()]
                            }).round(2)
                            monthly_stats.columns = ['total', 'nan_count', 'zero_count']
                            print(f"  Monthly 2018 breakdown:\n{monthly_stats}")
                
        except Exception as e:
            print(f"Error reading {hdf5_path.name} for {household_identifier}: {e}")
            return all_timestamps, valid_timestamps
        
        return sorted(all_timestamps), sorted(valid_timestamps)

    def _find_continuous_ranges(self, timestamps: List[pd.Timestamp]) -> List[Tuple[pd.Timestamp, pd.Timestamp, int]]:
        """
        Find continuous time ranges in a list of timestamps.
        
        Args:
            timestamps: Sorted list of timestamps
            
        Returns:
            List of tuples (start_time, end_time, count) for continuous ranges
        """
        if not timestamps:
            return []
        
        ranges = []
        current_start = timestamps[0]
        current_end = timestamps[0]
        current_count = 1
        
        for i in range(1, len(timestamps)):
            current_ts = timestamps[i]
            prev_ts = timestamps[i-1]
            
            # Calculate gap between consecutive timestamps
            gap_minutes = (current_ts - prev_ts).total_seconds() / 60
            
            if gap_minutes <= MAX_GAP_MINUTES:
                # Still continuous
                current_end = current_ts
                current_count += 1
            else:
                # Gap found, save current range and start new one
                ranges.append((current_start, current_end, current_count))
                current_start = current_ts
                current_end = current_ts
                current_count = 1
          # Add the last range
        ranges.append((current_start, current_end, current_count))
        
        return ranges

    def _find_missing_data_periods(self, all_timestamps: List[pd.Timestamp], 
                                   valid_timestamps: List[pd.Timestamp]) -> List[Tuple[pd.Timestamp, pd.Timestamp, int]]:
        """
        Find periods where data is missing (NaN or zero values) within the expected timeline.
        
        Args:
            all_timestamps: All timestamps from the files (including NaN data points)
            valid_timestamps: Only timestamps with valid (non-NaN, non-zero) data
            
        Returns:
            List of tuples (start_time, end_time, missing_count) for missing data periods
        """
        if not all_timestamps or not valid_timestamps:
            return []
        
        # Convert to sets for faster lookup
        valid_set = set(valid_timestamps)
        missing_periods = []
        
        # Find continuous periods of missing data
        missing_start = None
        missing_count = 0
        
        for ts in all_timestamps:
            if ts not in valid_set:
                # This timestamp has missing/invalid data
                if missing_start is None:
                    missing_start = ts
                    missing_count = 1
                else:
                    missing_count += 1
            else:
                # Valid data point - end any current missing period
                if missing_start is not None:
                    missing_end = all_timestamps[all_timestamps.index(ts) - 1] if all_timestamps.index(ts) > 0 else missing_start
                    missing_periods.append((missing_start, missing_end, missing_count))
                    missing_start = None
                    missing_count = 0
        
        # Handle case where missing period extends to the end
        if missing_start is not None:
            missing_periods.append((missing_start, all_timestamps[-1], missing_count))
        
        return missing_periods

    def analyze_household(self, household: str) -> Dict:
        """
        Analyze a single household across all HDF5 files.
        
        Args:
            household: Base household name (e.g., "SFH3")
            
        Returns:
            Dictionary with analysis results
        """
        household_identifier = self._get_household_identifier(household)
        print(f"Analyzing {household} ({household_identifier})...")
        
        all_timestamps = []
        valid_timestamps = []
        file_info = {}
        
        # Collect timestamps from all files
        for hdf5_path in self.source_files:
            print(f"  Reading {hdf5_path.name}...")
            file_all_ts, file_valid_ts = self._load_timestamps_and_data_from_hdf5(hdf5_path, household_identifier)
            
            file_info[hdf5_path.name] = {
                "total_records": len(file_all_ts),
                "valid_records": len(file_valid_ts),
                "missing_records": len(file_all_ts) - len(file_valid_ts),
                "date_range": {
                    "start": file_all_ts[0].strftime('%Y-%m-%d %H:%M:%S') if file_all_ts else None,
                    "end": file_all_ts[-1].strftime('%Y-%m-%d %H:%M:%S') if file_all_ts else None
                } if file_all_ts else None
            }
            
            all_timestamps.extend(file_all_ts)
            valid_timestamps.extend(file_valid_ts)
        
        # Remove duplicates and sort
        all_timestamps = sorted(list(set(all_timestamps)))
        valid_timestamps = sorted(list(set(valid_timestamps)))
        
        # Find continuous ranges of valid data
        continuous_ranges = self._find_continuous_ranges(valid_timestamps)
        
        # Find missing data periods
        missing_periods = self._find_missing_data_periods(all_timestamps, valid_timestamps)
        
        # Format results
        ranges_info = []
        for start_time, end_time, count in continuous_ranges:
            duration_hours = (end_time - start_time).total_seconds() / 3600
            ranges_info.append({
                "start": start_time.strftime('%Y-%m-%d %H:%M:%S'),
                "end": end_time.strftime('%Y-%m-%d %H:%M:%S'),
                "duration_hours": round(duration_hours, 2),
                "record_count": count,
                "expected_records": int(duration_hours * 4) + 1,  # 4 records per hour for 15-min data
                "completeness_percent": round((count / (int(duration_hours * 4) + 1)) * 100, 2) if duration_hours > 0 else 100
            })
        
        # Format missing periods
        missing_info = []
        for start_time, end_time, missing_count in missing_periods:
            duration_hours = (end_time - start_time).total_seconds() / 3600
            missing_info.append({
                "start": start_time.strftime('%Y-%m-%d %H:%M:%S'),
                "end": end_time.strftime('%Y-%m-%d %H:%M:%S'),
                "duration_hours": round(duration_hours, 2),
                "missing_count": missing_count
            })
        
        return {
            "household": household,
            "identifier": household_identifier,
            "pv_status": "WITH_PV" if household in WITH_PV_HOUSEHOLDS else "NO_PV",
            "total_records": len(all_timestamps),
            "valid_records": len(valid_timestamps),
            "missing_records": len(all_timestamps) - len(valid_timestamps),
            "overall_date_range": {
                "start": all_timestamps[0].strftime('%Y-%m-%d %H:%M:%S') if all_timestamps else None,
                "end": all_timestamps[-1].strftime('%Y-%m-%d %H:%M:%S') if all_timestamps else None
            } if all_timestamps else None,
            "file_breakdown": file_info,
            "continuous_ranges": ranges_info,
            "missing_data_periods": missing_info,
            "number_of_gaps": len(continuous_ranges) - 1 if continuous_ranges else 0,
            "number_of_missing_periods": len(missing_periods)
        }

    def analyze_all_households(self) -> Dict:
        """
        Analyze all households and generate a comprehensive report.
        
        Returns:
            Dictionary with complete analysis results
        """
        print("=" * 60)
        print("LOWER SAXONY HOUSEHOLD DATA RANGE ANALYSIS")
        print("=" * 60)
        print(f"Analyzing households: {HOUSEHOLDS_TO_ANALYZE[0]} through {HOUSEHOLDS_TO_ANALYZE[-1]}")
        print(f"WITH_PV households: {', '.join(WITH_PV_HOUSEHOLDS)}")
        print(f"NO_PV households: {len(NO_PV_HOUSEHOLDS)} households")
        print(f"Source files: {', '.join([f.name for f in self.source_files])}")
        print()
        
        results = {
            "analysis_timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "source_files": [f.name for f in self.source_files],
            "households_analyzed": HOUSEHOLDS_TO_ANALYZE,
            "pv_classification": {
                "with_pv": WITH_PV_HOUSEHOLDS,
                "no_pv": NO_PV_HOUSEHOLDS
            },
            "household_results": {},
            "summary": {}
        }
        
        household_results = {}
        successful_analyses = 0
        failed_analyses = 0
        
        for household in HOUSEHOLDS_TO_ANALYZE:
            try:
                result = self.analyze_household(household)
                household_results[household] = result
                successful_analyses += 1
                  # Print summary for this household
                if result["continuous_ranges"]:
                    best_range = max(result["continuous_ranges"], key=lambda x: x["record_count"])
                    missing_info = f", {result['missing_records']} missing" if result['missing_records'] > 0 else ""
                    print(f"  ✓ {household}: Best range {best_range['start']} to {best_range['end']} "
                          f"({best_range['record_count']} records, {best_range['duration_hours']}h{missing_info})")
                    
                    # Show missing data periods for households with significant missing data
                    if result['missing_records'] > 1000 and result["missing_data_periods"]:
                        print(f"    Missing data periods: {len(result['missing_data_periods'])}")
                        for period in result["missing_data_periods"][:3]:  # Show first 3 periods
                            print(f"      {period['start']} to {period['end']} ({period['missing_count']} records)")
                        if len(result["missing_data_periods"]) > 3:
                            print(f"      ... and {len(result['missing_data_periods']) - 3} more periods")
                else:
                    print(f"  ✗ {household}: No data found")
                    
            except Exception as e:
                print(f"  ✗ {household}: Error - {e}")
                failed_analyses += 1
                household_results[household] = {
                    "household": household,
                    "error": str(e)
                }
        
        results["household_results"] = household_results
        
        # Generate summary statistics
        valid_results = [r for r in household_results.values() if "error" not in r and r["continuous_ranges"]]
        
        if valid_results:
            # Find longest continuous range across all households
            all_ranges = []
            for result in valid_results:
                for range_info in result["continuous_ranges"]:
                    all_ranges.append({
                        "household": result["household"],
                        **range_info
                    })
            
            longest_range = max(all_ranges, key=lambda x: x["duration_hours"]) if all_ranges else None
            most_complete_range = max(all_ranges, key=lambda x: x["completeness_percent"]) if all_ranges else None
            
            results["summary"] = {
                "total_households_analyzed": len(HOUSEHOLDS_TO_ANALYZE),
                "successful_analyses": successful_analyses,
                "failed_analyses": failed_analyses,
                "households_with_data": len(valid_results),
                "households_without_data": len(HOUSEHOLDS_TO_ANALYZE) - len(valid_results),
                "longest_continuous_range": longest_range,
                "most_complete_range": most_complete_range,
                "average_gaps_per_household": round(
                    sum(r["number_of_gaps"] for r in valid_results) / len(valid_results), 2
                ) if valid_results else 0
            }
        
        print("\n" + "=" * 60)
        print("ANALYSIS SUMMARY")
        print("=" * 60)
        if "longest_continuous_range" in results["summary"] and results["summary"]["longest_continuous_range"]:
            longest = results["summary"]["longest_continuous_range"]
            print(f"Longest continuous range: {longest['household']} - {longest['duration_hours']} hours")
            print(f"  From: {longest['start']}")
            print(f"  To: {longest['end']}")
            print(f"  Records: {longest['record_count']}")
        
        print(f"Households with data: {results['summary'].get('households_with_data', 0)}/{len(HOUSEHOLDS_TO_ANALYZE)}")
        print(f"Average gaps per household: {results['summary'].get('average_gaps_per_household', 0)}")
        
        return results

    def save_results(self, results: Dict, output_filename: str = None):
        """
        Save analysis results to a JSON file.
        
        Args:
            results: Analysis results dictionary
            output_filename: Output filename (optional)
        """
        if output_filename is None:
            output_filename = "ignore_household_range_analysis.json"
        
        output_path = self.script_dir / output_filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\nResults saved to: {output_path}")
        return output_path


def main():
    """Main execution function."""
    script_dir = str(Path(__file__).resolve().parent)
    
    try:
        # Initialize the range checker
        checker = LowerSaxonyRangeChecker(SOURCE_FILENAMES_HDF5, script_dir)
        
        # Run the analysis
        results = checker.analyze_all_households()
        
        # Save results
        output_path = checker.save_results(results)
        
        print(f"\n{'='*60}")
        print("ANALYSIS COMPLETE")
        print(f"{'='*60}")
        print(f"Results saved to: {output_path}")
        
        return results
        
    except Exception as e:
        print(f"Error during analysis: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    results = main()