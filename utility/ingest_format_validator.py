import json
from datetime import datetime, timedelta

def _parse_time(time_str):
    """Helper function to parse ISO 8601 time strings (expecting 'Z' for UTC)."""
    if not isinstance(time_str, str) or not time_str.endswith('Z'):
        return None
    try:
        return datetime.fromisoformat(time_str.replace('Z', '+00:00'))
    except ValueError:
        return None

def _validate_data_points(data_points, expected_key):
    """Helper function to validate common aspects of data points."""
    if not isinstance(data_points, list):
        print("[FormatValidator] Error: 'data' field must be a list.")
        return False

    if not data_points:
        print("[FormatValidator] Warning: 'data' list is empty.")
        return True

    household_ids = set()
    timestamps = []
    min_time = None
    max_time = None

    for i, point in enumerate(data_points):
        if not isinstance(point, dict):
            print(f"[FormatValidator] Error: Data point at index {i} is not a dictionary.")
            return False

        required_keys = {"time", "household_id", expected_key}
        if not required_keys.issubset(point.keys()):
            print(f"[FormatValidator] Error: Data point at index {i} is missing one or more required keys: {required_keys - set(point.keys())}.")
            return False

        # Validate time
        time_val = point.get("time")
        parsed_time = _parse_time(time_val)
        if parsed_time is None:
            print(f"[FormatValidator] Error: Data point at index {i} has an invalid time format: {time_val}. Expected ISO 8601 format (e.g., '2022-12-31T22:00:00Z').")
            return False
        timestamps.append(parsed_time)
        if min_time is None or parsed_time < min_time:
            min_time = parsed_time
        if max_time is None or parsed_time > max_time:
            max_time = parsed_time

        # Validate household_id
        household_id = point.get("household_id")
        if not isinstance(household_id, int):
            print(f"[FormatValidator] Error: Data point at index {i} has a non-integer household_id: {household_id}.")
            return False
        household_ids.add(household_id)

        # Validate expected_key (consumption_kwh or generation_kwh)
        value = point.get(expected_key)
        if not isinstance(value, (int, float)):
            print(f"[FormatValidator] Error: Data point at index {i} has a non-numeric '{expected_key}': {value}.")
            return False

    # Print general information
    print(f"[FormatValidator] Data timeframe: {min_time.isoformat() if min_time else 'N/A'} to {max_time.isoformat() if max_time else 'N/A'}")
    
    unique_household_ids = list(household_ids)
    print(f"[FormatValidator] Household ID(s): {unique_household_ids}")
    if len(household_ids) > 1:
        print("[FormatValidator] Warning: Multiple household IDs found in the data.")
    elif not household_ids:
        print("[FormatValidator] Warning: No household IDs found in the data.")

    # Validate timeslot resolution
    if len(timestamps) > 1:
        timestamps.sort()
        expected_resolutions = set()
        initial_resolution = timestamps[1] - timestamps[0]
        expected_resolutions.add(initial_resolution)

        if initial_resolution > timedelta(0):
            print(f"[FormatValidator] Initial timeslot resolution candidate: {initial_resolution}")
        else:
            print(f"[FormatValidator] Warning: Initial timeslot difference is not positive: {initial_resolution} (between {timestamps[0].isoformat()} and {timestamps[1].isoformat()}).")

        consistent_resolution = True
        for i in range(len(timestamps) - 1):
            diff = timestamps[i+1] - timestamps[i]
            if diff <= timedelta(0):
                print(f"[FormatValidator] Warning: Timestamps are not strictly increasing or contain duplicates around index {i} (value: {diff}).")
                consistent_resolution = False
                expected_resolutions.add(diff)
            if diff not in expected_resolutions:
                print(f"[FormatValidator] Warning: Varying timeslot resolution detected. Expected consistency (e.g., around {initial_resolution if initial_resolution > timedelta(0) else 'a positive value'}), but found {diff} between {timestamps[i].isoformat()} and {timestamps[i+1].isoformat()}.")
                consistent_resolution = False
                expected_resolutions.add(diff)

        if consistent_resolution:
            print(f"[FormatValidator] Timeslot resolution appears consistent: {initial_resolution}.")
        else:
            positive_diffs = sorted([res for res in expected_resolutions if res > timedelta(0)])
            non_positive_diffs_exist = any(res <= timedelta(0) for res in expected_resolutions)

            if not expected_resolutions:
                print("[FormatValidator] Timeslot resolution: Inconsistent, but no specific resolutions captured (check warnings).")
            elif positive_diffs:
                if len(positive_diffs) > 1:
                    print(f"[FormatValidator] Timeslot resolution: Inconsistent. Multiple distinct positive resolutions detected: {positive_diffs}.")
                else:
                    print(f"[FormatValidator] Timeslot resolution: Inconsistent. While a primary positive resolution of {positive_diffs[0]} was observed, other issues (like non-positive differences or ordering problems) were detected.")
                if non_positive_diffs_exist:
                    print(f"[FormatValidator]   Details: Non-positive or zero time differences also found: {[res for res in expected_resolutions if res <= timedelta(0)]}.")
            elif non_positive_diffs_exist:
                print(f"[FormatValidator] Timeslot resolution: Inconsistent. Only non-positive or zero time differences found: {sorted(list(expected_resolutions))}.")
            else:
                print(f"[FormatValidator] Timeslot resolution: Inconsistent (check previous warnings). All unique resolutions found: {sorted(list(expected_resolutions)) if expected_resolutions else 'None'}.")

    elif len(timestamps) == 1:
        print("[FormatValidator] Only one data point found, cannot determine timeslot resolution.")

    print(f"[FormatValidator] Total data points: {len(data_points)}")
    if data_points:
        sample_point = data_points[0]
        print(f"[FormatValidator] Sample data point: {sample_point}")
        if expected_key in sample_point:
            values = [p[expected_key] for p in data_points if expected_key in p and isinstance(p[expected_key], (int, float))]
            if values:
                print(f"[FormatValidator] Min {expected_key}: {min(values)}")
                print(f"[FormatValidator] Max {expected_key}: {max(values)}")
                print(f"[FormatValidator] Avg {expected_key}: {sum(values)/len(values):.3f}")
    return True


def validate_load_json(json_string):
    """
    Validates the structure of a load JSON string.
    Expected format:
    {
        "data": [
            {"time": "YYYY-MM-DDTHH:MM:SSZ", "household_id": int, "consumption_kwh": float},
            ...
        ],
        "simulate_pv_generation": "true" (optional)
    }
    """
    print("[FormatValidator] \n--- Validating Load JSON ---")
    try:
        parsed_json = json.loads(json_string)
    except json.JSONDecodeError as e:
        print(f"[FormatValidator] Error: Invalid JSON format. {e}")
        return False

    if not isinstance(parsed_json, dict):
        print("[FormatValidator] Error: Root of JSON must be a dictionary.")
        return False

    if "data" not in parsed_json:
        print("[FormatValidator] Error: Missing 'data' field in JSON.")
        return False
    
    valid_data = _validate_data_points(parsed_json["data"], "consumption_kwh")
    if not valid_data:
        return False

    if "simulate_pv_generation" in parsed_json:
        simulate_pv = parsed_json["simulate_pv_generation"]
        print(f"[FormatValidator] 'simulate_pv_generation' field is present with value: {simulate_pv}")
        if not isinstance(simulate_pv, (str, bool)):
             print("[FormatValidator] Warning: 'simulate_pv_generation' should ideally be a boolean (true/false) or string 'true'/'false'.")
        elif isinstance(simulate_pv, str) and simulate_pv.lower() not in ["true", "false"]:
            print(f"[FormatValidator] Warning: 'simulate_pv_generation' has an unexpected string value: {simulate_pv}. Expected 'true' or 'false'.")

    else:
        print("[FormatValidator] 'simulate_pv_generation' field is not present. Will default to false.")

    print("[FormatValidator] --- Load JSON Validation Complete ---")
    return True


def validate_pv_generation_json(json_string):
    """
    Validates the structure of a PV generation JSON string.
    Expected format:
    {
        "data": [
            {"time": "YYYY-MM-DDTHH:MM:SSZ", "household_id": int, "generation_kwh": float},
            ...
        ]
    }
    """
    print("[FormatValidator] \n--- Validating PV Generation JSON ---")
    try:
        parsed_json = json.loads(json_string)
    except json.JSONDecodeError as e:
        print(f"[FormatValidator] Error: Invalid JSON format. {e}")
        return False

    if not isinstance(parsed_json, dict):
        print("[FormatValidator] Error: Root of JSON must be a dictionary.")
        return False

    if "data" not in parsed_json:
        print("[FormatValidator] Error: Missing 'data' field in JSON.")
        return False

    valid_data = _validate_data_points(parsed_json["data"], "generation_kwh")
    if not valid_data:
        return False
    
    print("[FormatValidator] --- PV Generation JSON Validation Complete ---")
    return True
