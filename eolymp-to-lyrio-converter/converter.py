#!/usr/bin/env python3
"""
Script to convert config.json format to config.yaml format
for competitive programming problem configurations.
"""

import json
import yaml
import argparse
import sys
from pathlib import Path


def convert_scoring_mode(scoring_mode):
    """Convert JSON scoring mode to YAML scoring type."""
    mapping = {
        'ALL': 'GroupMin',
        'EACH': 'GroupMin',
        'MIN': 'GroupMin',
        'SUM': 'GroupSum'
    }
    return mapping.get(scoring_mode, 'GroupMin')


def convert_checker(json_checker):
    """Convert JSON checker format to YAML checker format."""
    checker_type = json_checker.get('Type', 'LINES')
    location = json_checker.get('Location', '')
    
    # For program-based checkers
    if checker_type == 'PROGRAM' and location:
        yaml_checker = {
            'type': 'custom',
            'interface': 'testlib',
            'language': 'cpp',
            'compileAndRunOptions': {
                'compiler': 'g++',
                'std': 'gnu++20',
                'O': '2',
                'm': '64'
            },
            'filename': location
        }
            
        return yaml_checker
    
    yaml_checker = {
        'type': 'lines',
        'caseSensitive': json_checker.get('CaseSensitive', False)
    }
    
    return yaml_checker


def convert_tests_to_testcases(tests, group_index):
    """Convert JSON tests to YAML testcases format."""
    testcases = []
    
    for i, test in enumerate(tests):
        # Extract test number from input location
        # Format: tests/X-Y.in -> use Y as test number
        input_location = test.get('InputLocation', '')
        input_file = ''
        if '/' in input_location:
            input_file = input_location.split('/')[-1]
        else:
            input_file = input_location
        output_location = test.get('AnswerLocation', '')
        output_file = ''
        if '/' in output_location:
            output_file = output_location.split('/')[-1]
        else:
            output_file = output_location
        
        testcase = {
            'inputFile': input_file,
            'outputFile': output_file
        }
        
        testcases.append(testcase)
    
    return testcases


def convert_json_to_yaml(json_config):
    """Convert JSON config to YAML config format."""
    
    # Extract basic settings from first group or use defaults
    first_group = json_config.get('Groups', [{}])[0]
    time_limit = first_group.get('TimeLimit', 1000)
    memory_limit = first_group.get('MemoryLimit', 268435456) // (1024 * 1024)  # Convert bytes to MB
    
    # Convert checker
    checker = convert_checker(json_config.get('Checker', {}))
    
    # Convert groups to subtasks
    subtasks = []
    
    for group in json_config.get('Groups', []):
        # Calculate points based on test scores
        total_points = sum(test.get('Score', 0) for test in group.get('Tests', []))
        
        subtask = {
            'scoringType': convert_scoring_mode(group.get('ScoringMode', 'ALL')),
            'points': total_points,
            'testcases': convert_tests_to_testcases(group.get('Tests', []), group.get('Index', 0))
        }
        
        # Add dependencies if present
        dependencies = group.get('Dependencies', [])
        if dependencies:
            subtask['dependencies'] = dependencies
        
        subtasks.append(subtask)
    
    # Build YAML config
    yaml_config = {
        'timeLimit': time_limit,
        'memoryLimit': memory_limit,
        'checker': checker,
        'subtasks': subtasks
    }
    
    return yaml_config


def main():
    parser = argparse.ArgumentParser(description='Convert config.json to config.yaml format')
    parser.add_argument('-input_file', help='Input JSON config file')
    parser.add_argument('-o', '--output', help='Output YAML config file (default: config.yaml)')
    parser.add_argument('--dry-run', action='store_true', help='Print output without writing file')
    
    args = parser.parse_args()
    
    # Read input JSON file
    input_path = Path(args.input_file) if args.input_file else Path('config.json')
    if not input_path.exists():
        print(f"Error: Input file '{args.input_file}' not found", file=sys.stderr)
        sys.exit(1)
    
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            json_config = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in '{args.input_file}': {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading '{args.input_file}': {e}", file=sys.stderr)
        sys.exit(1)
    
    # Convert to YAML format
    try:
        yaml_config = convert_json_to_yaml(json_config)
    except Exception as e:
        print(f"Error converting config: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Generate YAML output
    yaml_output = yaml.dump(yaml_config, default_flow_style=False, indent=2, sort_keys=False)
    
    if args.dry_run:
        print("Generated YAML config:")
        print("=" * 50)
        print(yaml_output)
    else:
        # Write output file
        output_path = Path(args.output) if args.output else Path('config.yaml')
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(yaml_output)
            print(f"Successfully converted '{args.input_file if args.input_file else 'config.json'}' to '{output_path}'")
        except Exception as e:
            print(f"Error writing to '{output_path}': {e}", file=sys.stderr)
            sys.exit(1)


if __name__ == '__main__':
    main()