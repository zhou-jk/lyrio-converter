#!/usr/bin/env python3
import os
import re
import sys
from collections import defaultdict, OrderedDict

PATTERN = re.compile(r"""
    ^(?P<base>[^.]+)\.
    (?:(?P<dummy>dummy)\.)?
    (?P<io>in|out)\.
    (?P<id>.+)$
""", re.VERBOSE)

def split_numeric_id(id_str: str):
    m = re.match(r"^(\d+)(.*)$", id_str)
    if not m:
        return None, id_str  # 非数字开头，少见；放到末尾
    return int(m.group(1)), m.group(2)  # (数字部分, 余下后缀如 a/b/c/… 或空串)

def main():
    directory = input()
    only_prefix = None
    if len(sys.argv) >= 4 and sys.argv[2] == "--prefix":
        only_prefix = sys.argv[3]

    try:
        files = os.listdir(directory)
    except Exception as e:
        f.write(f"Error: cannot list dir: {e}", file=sys.stderr)
        sys.exit(2)

    inputs = defaultdict(list)   # base -> list of dicts: {fname,id,group_key,is_dummy,num,suffix}
    outputs_lookup = {}          # (base,is_dummy,id) -> fname

    for fname in files:
        m = PATTERN.match(fname)
        if not m:
            continue
        base = m.group("base")
        if only_prefix and base != only_prefix:
            continue
        is_dummy = m.group("dummy") == "dummy"
        io = m.group("io")
        id_str = m.group("id")

        if io == "out":
            outputs_lookup[(base, is_dummy, id_str)] = fname
        else:
            num, suf = split_numeric_id(id_str)
            group_key = "dummy" if is_dummy else (str(num) if num is not None else "other")
            inputs[base].append({
                "fname": fname,
                "id": id_str,
                "group_key": group_key,
                "is_dummy": is_dummy,
                "num": num if num is not None else 10**9,  # 非数字放末尾
                "suffix": suf
            })

    # 若没有任何输入，输出空结构
    any_input = any(inputs.values())
    if not any_input:
        f.write("subtasks: []")
        return

    # 收集所有 base（题目前缀）
    bases = sorted(inputs.keys())

    with open('config.yaml', 'w', encoding='utf-8') as f:
        f.write("subtasks:\n")
        for base in bases:
            # 组内：先 dummy，再数字升序，再其他
            by_group = defaultdict(list)
            for item in inputs[base]:
                by_group[item["group_key"]].append(item)

            def group_sort_key(gk):
                if gk == "dummy":
                    return (0, -1)
                try:
                    return (1, int(gk))
                except ValueError:
                    return (2, gk)

            for group in sorted(by_group.keys(), key=group_sort_key):
                group_items = by_group[group]
                # 测试用例排序：数字相同按后缀字母序，纯数字优先
                group_items.sort(key=lambda x: (x["num"], x["suffix"]))
                # YAML 输出
                f.write("  - scoringType: GroupMin\n")
                f.write("    testcases:\n")
                for it in group_items:
                    in_name = it["fname"]
                    out_name = outputs_lookup.get(
                        (base, it["is_dummy"], it["id"])
                    )
                    f.write(f"      - inputFile: {in_name}\n")
                    if out_name:
                        f.write(f"        outputFile: {out_name}\n")
    f.close()

if __name__ == "__main__":
    main()
