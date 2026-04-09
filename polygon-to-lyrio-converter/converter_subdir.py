import os
import shutil
from collections import defaultdict

# 指定要遍历的根目录
print("请输入根目录位置：")
root_dir = input()

# 初始化配置模板
template = """timeLimit: 1000
memoryLimit: 512
checker:
  type: lines
  caseSensitive: false
subtasks:
"""

subtask_index = 1

# 遍历目录
test_files = defaultdict(list)

for subdir, dirs, files in os.walk(root_dir):
    if subdir == root_dir:
        continue
    if any(file.endswith('.a') or file.endswith('.out') or file.endswith('.ans') for file in files):
        # 创建subtask的内容
        subtask_content = f"  - scoringType: GroupMin\n    testcases:\n"
        
        # 遍历每个文件，查找 *.a 文件
        for file in files:
            if file.endswith(".out"):
                # 获取对应的输入文件和 .a 文件（假设输入文件名称与 .a 文件匹配）
                input_file = file.replace(".out", ".in")
                output_file = file
                
                # 原文件路径
                input_file_path = os.path.join(subdir, input_file)
                output_file_path = os.path.join(subdir, output_file)
                top_level_dir = subdir.split(os.sep)[-1]
                #input_new_file_name = top_level_dir + "_" + input_file
                #output_new_file_name = top_level_dir + "_" + output_file
                input_new_file_name = input_file
                output_new_file_name = output_file
                print(input_new_file_name)
                if os.path.exists(os.path.join(root_dir, input_new_file_name)):
                    print(os.path.join(root_dir, input_new_file_name) + ' Exists')
                if os.path.exists(os.path.join(root_dir, output_new_file_name)):
                    print(os.path.join(root_dir, output_new_file_name) + ' Exists')
                # 复制到 root_dir
                if os.path.exists(input_file_path):
                    shutil.copy(input_file_path, os.path.join(root_dir, input_new_file_name))
                if os.path.exists(output_file_path):
                    shutil.copy(output_file_path, os.path.join(root_dir, output_new_file_name))
                test_files[top_level_dir].append((input_new_file_name, output_new_file_name))
                
                # 将文件格式转换为指定的 testcases 形式
                subtask_content += f"      - inputFile: \"{input_file}\"\n        outputFile: \"{output_file}\"\n"
            elif file.endswith(".a"):
                # 获取对应的输入文件和 .a 文件（假设输入文件名称与 .a 文件匹配）
                input_file = file.replace(".a", "")
                output_file = file
                
                # 原文件路径
                input_file_path = os.path.join(subdir, input_file)
                output_file_path = os.path.join(subdir, output_file)
                top_level_dir = subdir.split(os.sep)[-1]
                #input_new_file_name = top_level_dir + "_" + input_file
                #output_new_file_name = top_level_dir + "_" + output_file
                input_new_file_name = input_file
                output_new_file_name = output_file
                print(input_new_file_name)
                if os.path.exists(os.path.join(root_dir, input_new_file_name)):
                    print(os.path.join(root_dir, input_new_file_name) + ' Exists')
                if os.path.exists(os.path.join(root_dir, output_new_file_name)):
                    print(os.path.join(root_dir, output_new_file_name) + ' Exists')
                # 复制到 root_dir
                if os.path.exists(input_file_path):
                    shutil.copy(input_file_path, os.path.join(root_dir, input_new_file_name))
                if os.path.exists(output_file_path):
                    shutil.copy(output_file_path, os.path.join(root_dir, output_new_file_name))
                test_files[top_level_dir].append((input_new_file_name, output_new_file_name))
                
                # 将文件格式转换为指定的 testcases 形式
                subtask_content += f"      - inputFile: \"{input_file}\"\n        outputFile: \"{output_file}\"\n"

        # 拼接每个 subtask 的内容
        template += subtask_content
        subtask_index += 1

config = []
config.append("subtasks:")

for idx, (folder_name, files) in enumerate(sorted(test_files.items())):
    config.append(f"  - scoringType: GroupMin")
    config.append(f"    testcases:")
    
    for in_file_path, ans_file_path in sorted(files):
        config.append(f"      - inputFile: \"{in_file_path}\"")
        config.append(f"        outputFile: \"{ans_file_path}\"")

# 输出最终结果
with open('config_legacy.yaml', 'w', encoding='utf-8') as f:
    f.write("\n".join(config))

print("配置文件已生成并且文件已复制到根目录！")
