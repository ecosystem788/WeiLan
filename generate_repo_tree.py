# 读取 FILE_TREE_KEY.txt (尝试不同编码)
try:
    with open('FILE_TREE_KEY.txt', 'r', encoding='utf-8') as f:
        key_content = f.read()
except UnicodeDecodeError:
    with open('FILE_TREE_KEY.txt', 'r', encoding='utf-16') as f:
        key_content = f.read()

# 读取 FILE_TREE.txt (尝试不同编码)
try:
    with open('FILE_TREE.txt', 'r', encoding='utf-8') as f:
        full_content = f.read()
except UnicodeDecodeError:
    with open('FILE_TREE.txt', 'r', encoding='utf-16') as f:
        full_content = f.read()

# 写入 REPOSITORY_TREE.md
with open('REPOSITORY_TREE.md', 'w', encoding='utf-8') as f:
    f.write("# Repository Tree\n\n")
    f.write("## Key File Tree\n\n")
    f.write("```text\n")
    f.write(key_content)
    f.write("```\n\n")
    f.write("## Full File Tree\n\n")
    f.write("```text\n")
    f.write(full_content)
    f.write("```\n")

print("REPOSITORY_TREE.md 生成完成")
