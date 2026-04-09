import json
import yaml

# 读取 JSON 文件
def read_json_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        return json.load(file)

# 生成 YAML 格式的配置文件内容
def generate_yaml_content(data):
    yaml_data = {'subtasks': []}
    for group_id, problems in data.items():
        subtask = {
            'scoringType': 'GroupMin',
            'testcases': [{'inputFile': str(p).zfill(2)+'.in.txt', 'outputFile': str(p).zfill(2)+'.out.txt'} for p in problems]
        }
        yaml_data['subtasks'].append(subtask)
    return yaml.dump(yaml_data, sort_keys=False)

# 从 JSON 文件读取数据
data = read_json_file('subtasks_tests_mapping.json')

# 生成 YAML 数据
yaml_content = generate_yaml_content(data)

# 打印 YAML 数据查看
print(yaml_content)

# 将 YAML 数据写入文件
with open('config.yaml', 'w', encoding='utf-8') as file:
    file.write(yaml_content)
