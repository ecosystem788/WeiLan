#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
自动生成 REPOSITORY_TREE.md
扫描当前仓库目录结构并生成文档
"""

import os
import sys
from pathlib import Path

# 需要限制展开深度的大目录
SHALLOW_DIRS = {
    'corpus',
    '_archive_unused',
    'checkpoints',
    '微澜过程代码文件备份'
}

# 忽略的文件和目录
IGNORE_PATTERNS = {
    '.git',
    '.claude',
    '__pycache__',
    '.DS_Store',
    'observatory.html',
}

def should_ignore(name):
    """判断是否应该忽略该文件或目录"""
    if name in IGNORE_PATTERNS:
        return True
    if name.endswith('.pyc'):
        return True
    return False

def get_sorted_entries(path):
    """获取排序后的目录条目：目录在前，文件在后，同类按名称排序"""
    entries = []
    try:
        for entry in os.listdir(path):
            if should_ignore(entry):
                continue
            full_path = os.path.join(path, entry)
            is_dir = os.path.isdir(full_path)
            entries.append((entry, is_dir))
    except PermissionError:
        return []
    
    # 排序：目录在前，文件在后；同类按名称排序
    dirs = sorted([e[0] for e in entries if e[1]])
    files = sorted([e[0] for e in entries if not e[1]])
    
    return [(name, True) for name in dirs] + [(name, False) for name in files]

def generate_tree_structure(root_path, prefix='', is_last=True, depth=0, max_depth=None):
    """生成树形结构字符串"""
    lines = []
    entries = get_sorted_entries(root_path)
    
    for i, (name, is_dir) in enumerate(entries):
        is_last_item = (i == len(entries) - 1)
        
        # 确定当前行的前缀
        if depth == 0:
            current_prefix = ''
        else:
            connector = '└── ' if is_last_item else '├── '
            current_prefix = prefix + connector
        
        # 添加条目
        display_name = name + '/' if is_dir else name
        lines.append(current_prefix + display_name)
        
        # 如果是目录，递归处理
        if is_dir:
            full_path = os.path.join(root_path, name)
            
            # 检查是否需要限制深度
            if max_depth is not None and depth >= max_depth:
                # 达到最大深度，不再展开
                continue
            
            # 计算新的前缀
            if depth == 0:
                new_prefix = ''
            else:
                extension = '    ' if is_last_item else '│   '
                new_prefix = prefix + extension
            
            # 对于大目录，只展开一层
            if name in SHALLOW_DIRS:
                sub_lines = generate_tree_structure(
                    full_path, 
                    new_prefix, 
                    is_last_item, 
                    depth + 1, 
                    max_depth=1  # 限制只展开一层
                )
            else:
                sub_lines = generate_tree_structure(
                    full_path, 
                    new_prefix, 
                    is_last_item, 
                    depth + 1,
                    max_depth=None  # 其他目录正常递归
                )
            
            lines.extend(sub_lines)
    
    return lines

def generate_root_list(root_path):
    """生成根目录一级文件和目录列表"""
    entries = get_sorted_entries(root_path)
    lines = []
    
    for name, is_dir in entries:
        display_name = name + '/' if is_dir else name
        lines.append(display_name)
    
    return lines

def main():
    # 获取脚本所在目录作为仓库根目录
    repo_root = os.path.dirname(os.path.abspath(__file__))
    
    print(f"扫描目录: {repo_root}")
    
    # 生成根目录列表
    root_entries = generate_root_list(repo_root)
    
    # 生成树形结构
    tree_lines = generate_tree_structure(repo_root)
    
    # 构建 REPOSITORY_TREE.md 内容
    output_lines = []
    output_lines.append('# Repository Tree')
    output_lines.append('')
    output_lines.append('本文件由 generate_repo_tree.py 自动生成。')
    output_lines.append('')
    output_lines.append('## Current Root')
    output_lines.append('')
    output_lines.append('```')
    output_lines.extend(root_entries)
    output_lines.append('```')
    output_lines.append('')
    output_lines.append('## Tree')
    output_lines.append('')
    output_lines.append('```')
    output_lines.extend(tree_lines)
    output_lines.append('```')
    output_lines.append('')
    
    # 写入文件
    output_path = os.path.join(repo_root, 'REPOSITORY_TREE.md')
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(output_lines))
    
    print(f"REPOSITORY_TREE.md 已生成: {output_path}")
    print(f"根目录条目数: {len(root_entries)}")
    print(f"树形结构行数: {len(tree_lines)}")

if __name__ == '__main__':
    main()
