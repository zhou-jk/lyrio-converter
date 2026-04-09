#!/usr/bin/env python3
"""
简化版JSON到config.yaml转换器
直接运行即可，会提示输入目录路径
"""

import os
import json
import glob


def convert_testcase(testcase):
    """转换测试用例格式"""
    #if testcase.startswith("hack-"):
    #    number = testcase.split("-")[1].lstrip("0") or "1"
    #    return f"hack-{number}.in", f"hack-{number}.out"
    #else:
    #    parts = testcase.split("-")
    #    if len(parts) == 2:
    #        prefix = parts[0]
    #        number = parts[1].lstrip("0") or "1"
    #        return f"{prefix}-{number}.in", f"{prefix}-{number}.out"
    #    else:
    #        return f"{testcase}.in", f"{testcase}.out"
    return f"{testcase}.in", f"{testcase}.out"


def generate_config_yaml(directory_path):
    """生成config.yaml文件"""
    
    # 检查目录是否存在
    if not os.path.exists(directory_path):
        print(f"错误：目录 '{directory_path}' 不存在")
        return
    
    # 查找所有JSON文件
    json_pattern = os.path.join(directory_path, "*.json")
    json_files = glob.glob(json_pattern)
    
    if not json_files:
        print(f"在目录 '{directory_path}' 中没有找到JSON文件")
        return
    
    json_files.sort()
    print(f"找到 {len(json_files)} 个JSON文件")
    
    # 生成YAML内容
    yaml_content = "'subtasks':\n"
    
    for json_file in json_files:
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            score = data.get('score', 0)
            testcases = data.get('testcases', [])
            
            print(f"处理文件: {os.path.basename(json_file)} (分数: {score}, 测试用例: {len(testcases)})")
            
            # 添加注释
            yaml_content += f"  # {os.path.basename(json_file)}\n"
            yaml_content += "  - 'scoringType': 'GroupMin'\n"
            yaml_content += f"    'points': {score}\n"
            yaml_content += "    'testcases':\n"
            
            # 添加测试用例
            for testcase in testcases:
                input_file, output_file = convert_testcase(testcase)
                yaml_content += f"      - 'inputFile': '{input_file}'\n"
                yaml_content += f"        'outputFile': '{output_file}'\n"
            
            yaml_content += "\n"
            
        except Exception as e:
            print(f"处理文件 {json_file} 时出错: {e}")
            continue
    
    # 写入config.yaml文件
    output_file = os.path.join(directory_path, "config.yaml")
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(yaml_content)
        print(f"\n✓ 成功生成配置文件: {output_file}")
    except Exception as e:
        print(f"写入配置文件时出错: {e}")


def main():
    print("JSON到config.yaml转换器")
    print("=" * 30)
    
    # 获取用户输入的目录路径
    while True:
        directory = input("请输入包含JSON文件的目录路径 (输入 'q' 退出): ").strip()
        
        if directory.lower() == 'q':
            print("退出程序")
            break
        
        if directory == '':
            directory = '.'  # 默认当前目录
        
        print(f"\n扫描目录: {os.path.abspath(directory)}")
        generate_config_yaml(directory)
        
        print("\n" + "=" * 50)
        
        # 询问是否继续
        continue_choice = input("是否处理其他目录? (y/n): ").strip().lower()
        if continue_choice != 'y':
            break


if __name__ == "__main__":
    main()