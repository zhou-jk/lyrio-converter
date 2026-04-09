def convert_to_yaml(config):
    # Extract groups and weights
    groups = config.get('groups', '').split(',')
    weights_str = config.get('weights', '').split(',')
    weights = [int(w) for w in weights_str if w]
    
    # Skip first weight if it's 0
    if len(weights) > 0 and weights[0] == 0:
        weights = weights[1:]
        groups = groups[1:]
    
    # Convert time from seconds to milliseconds
    time_ms = int(float(config.get('time', '1.0')) * 1000)
    test_name = config.get('test_name', '')
    
    # Start building the YAML
    yaml = f"timeLimit: {time_ms}\n"
    yaml += f"memoryLimit: {int(float(config.get('memory', '256.0')))}\n"
    yaml += "runSamples: true\n"
    yaml += "checker:\n"
    yaml += "  type: lines\n"
    yaml += "  caseSensitive: false\n"
    yaml += "subtasks:\n"
    
    # Add subtasks
    for i, (group, weight) in enumerate(zip(groups, weights)):
        test_cases = group.split(';')
        yaml += "  - scoringType: GroupMin\n"
        yaml += f"    points: {weight}\n"
        yaml += "    testcases:\n"
        
        for test_case in test_cases:
            yaml += f"      - inputFile: {test_case}-{test_name}.in\n"
            yaml += f"        outputFile: {test_case}-{test_name}.ok\n"
    
    return yaml

def read_properties_file(file_path):
    config = {}
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            for line in file:
                line = line.strip()
                if line and not line.startswith('#'):
                    try:
                        key, value = line.split('=', 1)
                        config[key.strip()] = value.strip()
                    except ValueError:
                        # Skip lines that don't have '='
                        continue
    except FileNotFoundError:
        print(f"Error: File '{file_path}' not found.")
        exit(1)
    except Exception as e:
        print(f"Error reading file: {e}")
        exit(1)
    
    return config

def write_yaml_file(yaml_content, file_path):
    try:
        with open(file_path, 'w', encoding='utf-8') as file:
            file.write(yaml_content)
        print(f"YAML content has been written to '{file_path}' successfully.")
    except Exception as e:
        print(f"Error writing to file: {e}")
        exit(1)

def main():
    input_file = "grader.properties"
    output_file = "config.yaml"
    
    # Read properties file
    config = read_properties_file(input_file)
    
    # Convert to YAML
    yaml_content = convert_to_yaml(config)
    
    # Write to YAML file
    write_yaml_file(yaml_content, output_file)

if __name__ == "__main__":
    main()