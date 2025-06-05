import json
import os

# Load the JSON analysis results from the same folder as the script

script_dir = os.path.dirname(os.path.abspath(__file__))
json_path = os.path.join(script_dir, 'ignore_household_range_analysis.json')

with open(json_path, 'r') as f:
    data = json.load(f)

# Map README household names to JSON household IDs
readme_households = {
    'SFH3': 'SFH3',   # Household 1
    'SFH4': 'SFH4',   # Household 2  
    'SFH5': 'SFH5',   # Household 3
    'SFH9': 'SFH9',   # Household 4
    'SFH12': 'SFH12', # Household 5
    'SFH14': 'SFH14', # Household 6
    'SFH16': 'SFH16', # Household 7
    'SFH18': 'SFH18', # Household 8
    'SFH20': 'SFH20', # Household 9
    'SFH26': 'SFH26', # Household 10
    'SFH27': 'SFH27', # Household 11
    'SFH28': 'SFH28', # Household 12
    'SFH29': 'SFH29', # Household 13
    'SFH30': 'SFH30', # Household 14
    'SFH32': 'SFH32', # Household 15
    'SFH33': 'SFH33', # Household 16
}

print("Maximum continuous timespan for README households:")
print("=" * 50)

for readme_sfh, json_sfh in readme_households.items():
    if json_sfh in data['household_results']:
        household_data = data['household_results'][json_sfh]
        if 'continuous_ranges' in household_data and household_data['continuous_ranges']:
            # Find the longest continuous range by duration
            longest_range = max(household_data['continuous_ranges'], key=lambda x: x['duration_hours'])
            start = longest_range['start']
            end = longest_range['end']
            duration = longest_range['duration_hours']
            records = longest_range['record_count']
            print(f"{readme_sfh}: {start} - {end} ({duration:.1f}h, {records} records)")
        else:
            print(f"{readme_sfh}: No continuous ranges available")
    else:
        print(f"{readme_sfh}: Not found in JSON")
