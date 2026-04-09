#!/usr/bin/env python3
import re
import yaml
import os
import sys

def parse_rules_string(rules_str):
    """解析规则字符串 [[分数, "正则"], ...]"""
    try:
        rules_list = eval(rules_str.strip())
        parsed_rules = []
        for score, regex in rules_list:
            parsed_rules.append({
                'score': int(score),
                'regex': regex
            })
        return parsed_rules
    except Exception as e:
        print(f"解析规则出错: {e}")
        return None

def scan_test_directory(directory, input_ext='.in', output_ext='.out'):
    """扫描目录获取所有测试点文件"""
    test_files = {}
    
    if not os.path.exists(directory):
        print(f"错误：目录 {directory} 不存在")
        return test_files
    
    for file in sorted(os.listdir(directory)):
        if file.endswith(input_ext):
            base_name = file[:-len(input_ext)]
            input_file = base_name + input_ext
            output_file = base_name + output_ext
            
            if os.path.exists(os.path.join(directory, output_file)):
                test_files[base_name] = {
                    'input': input_file,
                    'output': output_file
                }
        elif file.startswith('input'):
            base_name = file.split('.')[-1]
            input_file = 'input.' + base_name
            output_file = 'output.' + base_name
            if os.path.exists(os.path.join(directory, output_file)):
                test_files[base_name] = {
                    'input': input_file,
                    'output': output_file
                }
    
    return test_files

def match_testcase_name(testcase_name, regex_pattern):
    """检查测试点名称是否匹配正则表达式"""
    try:
        return re.search(regex_pattern, testcase_name) is not None
    except:
        return False

def process_rules(rules, test_files):
    """处理规则，每个规则对应一个subtask"""
    subtasks = []
    
    # 按规则顺序处理，每个规则创建一个subtask
    for rule in rules:
        matched_testcases = []
        
        # 找出匹配当前规则且未被分配的测试点
        for testcase_name, file_info in sorted(test_files.items()):
            if match_testcase_name(testcase_name, rule['regex']):
                matched_testcases.append({
                    'name': testcase_name,
                    'input': file_info['input'],
                    'output': file_info['output']
                })
        
        # 即使没有匹配的测试点，也创建subtask（分数为0）
        subtasks.append({
            'score': rule['score'],
            'testcases': matched_testcases,
            'regex': rule['regex']  # 保存规则用于报告
        })
    
    return subtasks

def generate_lyrio_config(subtasks):
    """生成Lyrio配置"""
    config = {
        'subtasks': []
    }
    
    for subtask in subtasks:
        testcases = []
        for tc in subtask['testcases']:
            testcases.append({
                'inputFile': tc['input'],
                'outputFile': tc['output']
            })
        
        subtask_config = {
            'scoringType': 'GroupMin',
            'points': subtask['score'],
            'testcases': testcases
        }
        
        config['subtasks'].append(subtask_config)
    
    return config

def save_yaml_config(config, filename='config.yaml'):
    """保存YAML配置文件"""
    class CustomDumper(yaml.SafeDumper):
        def increase_indent(self, flow=False, indentless=False):
            return super(CustomDumper, self).increase_indent(flow, False)
    
    def str_presenter(dumper, data):
        if '\n' in data:
            return dumper.represent_scalar('tag:yaml.org,2002:str', data, style='|')
        return dumper.represent_scalar('tag:yaml.org,2002:str', data, style="'")
    
    CustomDumper.add_representer(str, str_presenter)
    
    with open(filename, 'w', encoding='utf-8') as f:
        yaml.dump(config, f, Dumper=CustomDumper, 
                  default_flow_style=False, 
                  allow_unicode=True,
                  sort_keys=False)

def main():
    print("CMS到Lyrio配置转换器")
    print("="*50)
    
    # 输入规则
    print("\n请输入规则（一行）：")
    print("格式: [[分数, \"正则\"], [分数, \"正则\"], ...]")
    print("例如: [[0, \".*s.*\"], [14, \".*a.*\"], [6, \".*b.*\"]]")
    rules_str = input("\n规则: ").strip()
    
    # 输入目录
    test_dir = input("测试点目录 [默认: 当前目录]: ").strip()
    
    # 其他参数
    output_file = "config.yaml"

    input_ext = '.in'
    output_ext = '.out'
    
    # 解析规则
    rules = parse_rules_string(rules_str)
    if not rules:
        print("错误：无法解析规则")
        return 1
    
    print(f"\n解析到 {len(rules)} 条规则")
    
    # 扫描测试点
    print(f"正在扫描目录: {test_dir}")
    test_files = scan_test_directory(test_dir, input_ext, output_ext)
    
    if not test_files:
        print("错误：未找到任何测试点")
        return 1
    
    print(f"找到 {len(test_files)} 个测试点对")
    
    # 处理规则
    subtasks = process_rules(rules, test_files)
    
    if not subtasks:
        print("警告：没有测试点匹配任何规则")
        return 1
    
    # 生成配置
    config = generate_lyrio_config(subtasks)
    
    # 保存配置
    save_yaml_config(config, output_file)
    
    # 输出报告
    print(f"\n生成报告：")
    print(f"{'='*50}")
    
    total_matched = 0
    for i, subtask in enumerate(subtasks, 1):
        test_count = len(subtask['testcases'])
        total_matched += test_count
        print(f"Subtask {i}: {subtask['score']}分, {test_count}个测试点")
        
        # 显示前几个测试点
        if test_count <= 5:
            for tc in subtask['testcases']:
                print(f"  - {tc['name']}")
        else:
            for tc in subtask['testcases'][:3]:
                print(f"  - {tc['name']}")
            print(f"  ... 还有 {test_count - 3} 个")
    
    print(f"\n总计: {total_matched}/{len(test_files)} 个测试点被分配")
    
    # 显示未匹配的测试点
    all_matched = set()
    for subtask in subtasks:
        all_matched.update(tc['name'] for tc in subtask['testcases'])
    
    unmatched = set(test_files.keys()) - all_matched
    if unmatched:
        print(f"\n未匹配的测试点 ({len(unmatched)}个):")
        unmatched_list = sorted(unmatched)
        if len(unmatched_list) <= 10:
            for name in unmatched_list:
                print(f"  - {name}")
        else:
            for name in unmatched_list[:5]:
                print(f"  - {name}")
            print(f"  ... 还有 {len(unmatched_list) - 5} 个")
    
    print(f"\n配置已保存到: {output_file}")
    return 0

if __name__ == "__main__":
    sys.exit(main())