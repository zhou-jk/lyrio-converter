#!/usr/bin/env python3
import os
import re
import yaml
from collections import defaultdict

def scan_testcases(data_dir):
    """扫描测试数据目录，按编号分组"""
    subtasks = defaultdict(list)

    for filename in sorted(os.listdir(data_dir)):
        match = re.match(r'^(\d+)-(\d+)\.in$', filename)
        if match:
            subtask_id = match.group(1)
            out_file = filename.replace('.in', '.out')
            testcase = {'inputFile': filename}
            if os.path.exists(os.path.join(data_dir, out_file)):
                testcase['outputFile'] = out_file
            subtasks[subtask_id].append(testcase)

    return subtasks

def convert_joi_to_lyrio(data_dir, output_path):
    """将 joi 测试数据转换为 lyrio 格式"""
    testcases = scan_testcases(data_dir)

    lyrio_config = {
        'runSamples': True,
        'checker': {
            'type': 'lines',
            'caseSensitive': False
        },
        'subtasks': []
    }

    for subtask_id in sorted(testcases.keys()):
        subtask = {
            'scoringType': 'GroupMin',
            'testcases': testcases[subtask_id]
        }
        lyrio_config['subtasks'].append(subtask)

    with open(output_path, 'w', encoding='utf-8') as f:
        yaml.dump(lyrio_config, f, allow_unicode=True, default_flow_style=False)

if __name__ == '__main__':
    import sys

    if len(sys.argv) > 1:
        data_dir = sys.argv[1]
    else:
        data_dir = input('请输入测试数据目录: ').strip()

    output = 'config.yaml'
    convert_joi_to_lyrio(data_dir, output)
    print(f'转换完成！输出文件：{output}')
