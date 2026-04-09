#!/usr/bin/env python3
import xml.etree.ElementTree as ET
import yaml
import re
import sys

def parse_time_limit(time_str):
    """Convert time limit from XML format to milliseconds"""
    if time_str.endswith('s'):
        return int(float(time_str[:-1]) * 1000)
    return int(time_str)

def parse_memory_limit(mem_str):
    """Convert memory limit from XML format to MB"""
    if mem_str.endswith('GiB'):
        return int(float(mem_str[:-3]) * 1024)
    elif mem_str.endswith('MiB'):
        return int(float(mem_str[:-3]))
    return int(mem_str) / 1024 / 1024

def parse_dependencies(require_groups):
    """Parse dependencies from require-groups attribute"""
    if not require_groups or require_groups.strip() == "":
        return []
    # Remove extra spaces and split
    deps = require_groups.strip().split()
    return [int(d) - 1 for d in deps if d]  # Convert to 0-based index

def convert_xml_to_yaml(xml_file, output_file=None):
    """Convert problem.xml to YAML format"""
    tree = ET.parse(xml_file)
    root = tree.getroot()
    
    # Find the testset element
    testset = root.find('.//testset[@name="main"]')
    if testset is None:
        raise ValueError("Could not find main testset in XML")
    
    # Extract time and memory limits
    time_limit = parse_time_limit(testset.get('time-limit', '0s'))
    memory_limit = parse_memory_limit(testset.get('memory-limit', '0MiB'))
    
    # Process test groups to build the structure manually
    test_groups = testset.findall('test-group')
    test_number = 1
    
    # Build the output manually for consistent formatting
    output_lines = []
    output_lines.append(f"timeLimit: {time_limit}")
    output_lines.append(f"memoryLimit: {memory_limit}")
    output_lines.append("checker:")
    output_lines.append("  type: lines")
    output_lines.append("  caseSensitive: false")
    output_lines.append("subtasks:")
    
    for idx, group in enumerate(test_groups):
        points = int(group.get('group-bonus', '0'))
        deps = parse_dependencies(group.get('require-groups', ''))
        
        output_lines.append(f"  - scoringType: GroupMin")
        output_lines.append(f"    points: {points}")
        
        if deps:
            output_lines.append("    dependencies:")
            for dep in deps:
                output_lines.append(f"      - {dep}")
        
        # Add test cases
        tests = group.findall('test')
        if tests:
            output_lines.append("    testcases:")
            for test in tests:
                test_num_str = f"{test_number:02d}"
                output_lines.append(f"      - inputFile: '{test_num_str}'")
                output_lines.append(f"        outputFile: {test_num_str}.a")
                test_number += 1
    
    yaml_str = '\n'.join(output_lines)
    
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(yaml_str)
    else:
        print(yaml_str)
    
    return yaml_str

def main():
    xml_file = 'problem.xml'
    output_file = 'config.yaml'
    
    try:
        convert_xml_to_yaml(xml_file, output_file)
        if output_file:
            print(f"Successfully converted {xml_file} to {output_file}")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()