#!/usr/bin/env python3
import sys
import os
import yaml

class QuotedString(str):
    pass

def quoted_representer(dumper, data):
    return dumper.represent_scalar('tag:yaml.org,2002:str', data, style="'")

yaml.add_representer(QuotedString, quoted_representer)

conf_file = 'problem.conf'

# 确保 conf_file 存在
if not os.path.exists(conf_file):
    print(f"Error: {conf_file} does not exist.")
    sys.exit(1)

# 生成 yaml_file：替换 .conf 为 .yaml，在同一目录
conf_dir = os.path.dirname(os.path.abspath(conf_file))
conf_base = os.path.basename(conf_file)
yaml_base = conf_base.replace('.conf', '.yaml')
yaml_file = os.path.join(conf_dir, yaml_base)

# 读取 conf 文件
data = {}
with open(conf_file, 'r', encoding='utf-8') as f:
    for line in f:
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split(maxsplit=1)
        key = parts[0]
        value = parts[1] if len(parts) > 1 else ''
        data[key] = value

# 提取基本配置
time_limit = int(float(data['time_limit']) * 1000)
memory_limit = int(data['memory_limit'])

# 检查器配置（假设 default 为 lines 比较）
checker = {
    'type': 'lines',
    'caseSensitive': False
}

# 子任务数量
n_subtasks = int(data['n_subtasks'])

# 解析子任务结束点和分数
ends = [0] * (n_subtasks + 1)
scores = [0] * (n_subtasks + 1)
for i in range(1, n_subtasks + 1):
    ends[i] = int(data[f'subtask_end_{i}'])
    scores[i] = int(data[f'subtask_score_{i}'])

# 计算起始点
starts = [0] * (n_subtasks + 1)
starts[1] = 1
for i in range(2, n_subtasks + 1):
    starts[i] = ends[i - 1] + 1

# 解析依赖
deps = [[] for _ in range(n_subtasks)]
for i in range(1, n_subtasks + 1):
    dep_key = f'subtask_dependence_{i}'
    if dep_key in data:
        dep_val = data[dep_key]
        if dep_val == 'strict':
            # strict: 依赖前一个子任务 (i-1, 0-based: i-2)
            if i > 1:
                deps[i - 1].append(i - 2)
        elif dep_val == 'many':
            k = 1
            while True:
                sub_key = f'subtask_dependence_{i}_{k}'
                if sub_key not in data:
                    break
                dep_num = int(data[sub_key])
                deps[i - 1].append(dep_num - 1)
                k += 1
        else:
            # 数字依赖
            try:
                dep_num = int(dep_val)
                deps[i - 1].append(dep_num - 1)
            except ValueError:
                print(f"Warning: Invalid dependency value '{dep_val}' for {dep_key}, skipping.")
                continue

# 输入/输出前缀和后缀
input_pre = data.get('input_pre', '')
input_suf = data.get('input_suf', 'in')
output_pre = data.get('output_pre', '')
output_suf = data.get('output_suf', 'ans')

# 构建子任务列表
subtasks = []
for i in range(1, n_subtasks + 1):
    st = {
        'scoringType': 'GroupMin',
        'points': scores[i]
    }
    # 测试用例
    testcases = []
    for t in range(starts[i], ends[i] + 1):
        t_str = str(t)
        # 构建 inputFile
        if input_pre and input_suf:
            in_name = f"{input_pre}{t_str}.{input_suf}"
        elif input_pre:
            in_name = f"{input_pre}{t_str}"
        elif input_suf:
            in_name = f"{t_str}.{input_suf}"
        else:
            in_name = t_str
        # 构建 outputFile
        if output_pre and output_suf:
            out_name = f"{output_pre}{t_str}.{output_suf}"
        elif output_pre:
            out_name = f"{output_pre}{t_str}"
        elif output_suf:
            out_name = f"{t_str}.{output_suf}"
        else:
            out_name = t_str
        tc = {
            'inputFile': QuotedString(in_name),
            'outputFile': out_name
        }
        testcases.append(tc)
    st['testcases'] = testcases
    # 添加依赖（如果有）
    if deps[i - 1]:
        st['dependencies'] = deps[i - 1]
    subtasks.append(st)

# YAML 字典
yaml_dict = {
    'timeLimit': time_limit,
    'memoryLimit': memory_limit,
    'checker': checker,
    'subtasks': subtasks
}

# 写入 YAML 文件
with open(yaml_file, 'w', encoding='utf-8') as f:
    yaml.dump(yaml_dict, f, default_flow_style=False, sort_keys=False)

print(f"已转换 {conf_file} 到 {yaml_file}")