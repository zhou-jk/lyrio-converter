import os
import re
import argparse
import yaml
import sys
from collections import defaultdict

# --- Configuration ---
# Checker configuration remains
CHECKER_CONFIG = {
    'type': 'lines',
    'caseSensitive': False
}

# --- Helper Functions ---
def natural_sort_key(s):
    """Helper for sorting filenames naturally (e.g., pio1a, pio1b, pio10a)."""
    # Split string into parts containing digits and non-digits
    return [int(text) if text.isdigit() else text.lower()
            for text in re.split(r'(\d+)', s)] # Split on digits

# --- Main Logic ---
def generate_config(directory):
    """
    Generates the simplified YAML configuration based on files in the given directory,
    handling arbitrary prefixes and subtask numbers correctly.
    """
    # {subtask_id: [(input_file, output_file), ...]}
    # Using 0 for the first subtask (specific rules)
    subtask_files = defaultdict(list)

    try:
        all_files = os.listdir(directory)
    except FileNotFoundError:
        print(f"Error: Directory not found: {directory}", file=sys.stderr)
        exit(1)
    except Exception as e:
        print(f"Error accessing directory {directory}: {e}", file=sys.stderr)
        exit(1)
    
    in_files = [f for f in all_files if f.endswith('.in')]
    out_files = [f for f in all_files if f.endswith('.out')]
    
    # --- Group files by subtask ---
    for in_filename in sorted(in_files, key=natural_sort_key):

        # --- Rule for matching format like cza1*.in (where * is any string) ---
        # 匹配前缀+数字+任意字符的格式，如cza1abc.in
        # 使用 r'([a-z]+)(\d+)(.*)\.in$' 可以匹配前缀(cza)+数字(1)+任意字符串(*)
        match_any_suffix = re.match(r'([a-z]+)(\d+)([a-z]*)(_.*)?\.in$', in_filename, re.IGNORECASE)
        if match_any_suffix:
            prefix = match_any_suffix.group(1)          # 例如 "pod"
            subtask_id_str = match_any_suffix.group(2)  # 例如 "1"
            letter_suffix = match_any_suffix.group(3)   # 例如 "a"
            underscore_part = match_any_suffix.group(4) # 例如 "_278eVY1" 或 None
            matching_out_files = [f for f in out_files if f.startswith(prefix + subtask_id_str + letter_suffix + "_") or f == prefix + subtask_id_str + letter_suffix + ".out"]
            # print(f"DEBUG: prefix={prefix}, id={subtask_id_str}, suffix={letter_suffix}")
            if matching_out_files:
                out_filename = matching_out_files[0]
                subtask_id = int(subtask_id_str)
                if letter_suffix.endswith('ocen'):
                    subtask_id = 0
                subtask_files[subtask_id].append((in_filename, out_filename))
                out_files.remove(out_filename)
                continue # Go to the next file

        # Optional: Add warning for unmatched .in files if needed
        print(f"Warning: File {in_filename} did not match expected patterns. Skipping.", file=sys.stderr)
        print(out_files)

    # --- Build the YAML structure ---
    config = {
        'subtasks': []
    }

    # Process subtasks in numerical order (0, 1, 2, ..., 10, 11, ...)
    for subtask_id in sorted(subtask_files.keys()):
        if not subtask_files[subtask_id]:
            continue # Should not happen with defaultdict, but safe check

        subtask_data = {
            'scoringType': 'GroupMin',
            # No points or subtask-specific timeLimit
        }

        # Sort testcases naturally within the subtask
        sorted_testcases = sorted(subtask_files[subtask_id], key=lambda pair: natural_sort_key(pair[0]))

        testcase_list = []
        for input_file, output_file in sorted_testcases:
            tc_data = {
                'inputFile': input_file,
                'outputFile': output_file
                # No testcase-specific timeLimit
            }
            testcase_list.append(tc_data)

        subtask_data['testcases'] = testcase_list
        config['subtasks'].append(subtask_data)

    # --- Output YAML ---
    yaml.dump(config, sys.stdout, sort_keys=False, default_flow_style=False, indent=2)

if __name__ == "__main__":
    directory = input()

    generate_config(directory)