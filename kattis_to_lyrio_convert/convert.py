import os
import sys
from collections import defaultdict
def scan_test_files(root_dir):
    """递归扫描目录并按顶层子目录收集所有.in和.ans文件"""
    result = defaultdict(list)
    
    # 遍历所有目录和子目录
    for dirpath, dirnames, filenames in os.walk(root_dir):
        # 跳过根目录本身
        if dirpath == root_dir:
            continue
            
        # 获取顶层子目录名称（用作子任务分组）
        rel_path = os.path.relpath(dirpath, root_dir)
        top_level_dir = rel_path.split(os.sep)[0]  # 获取第一层子目录名
        
        # 查找此目录中的所有.in文件
        in_files = [f for f in filenames if f.endswith('.in')]
        for in_file in in_files:
            ans_file = in_file[:-3] + '.ans'
            in_file_path = os.path.join(dirpath, in_file)
            ans_file_path = os.path.join(dirpath, ans_file)
            
            # 检查对应的.ans文件是否存在
            if os.path.exists(os.path.join(dirpath, ans_file)):
                # 获取相对于根目录的路径
                result[top_level_dir].append((in_file, ans_file))
    
    return result

def generate_config(test_files):
    """生成配置文件内容"""
    config = []
    config.append("subtasks:")
    
    for idx, (folder_name, files) in enumerate(sorted(test_files.items())):
        config.append(f"  - scoringType: GroupMin")
        config.append(f"    testcases:")
        
        for in_file_path, ans_file_path in sorted(files):
            config.append(f"      - inputFile: {in_file_path}")
            config.append(f"        outputFile: {ans_file_path}")
    
    return "\n".join(config)

def main():
    root_dir = input()
    if not os.path.isdir(root_dir):
        print(f"Error: '{root_dir}' is not a valid directory")
        sys.exit(1)
    
    test_files = scan_test_files(root_dir)
    
    if not test_files:
        print(f"Warning: No test files found in '{root_dir}' or its subdirectories")
        sys.exit(0)
    
    config = generate_config(test_files)
    print(config)
    
    # 保存到文件
    with open('config.yaml', 'w', encoding='utf-8') as f:
        f.write(config)

if __name__ == "__main__":
    main()