import docx
import sys

def docx_to_markdown(docx_path, md_path):
    """将 Word 文档转换为 Markdown 格式"""
    doc = docx.Document(docx_path)
    
    with open(md_path, 'w', encoding='utf-8') as f:
        # 添加文件头
        f.write("# 元寂计划\n\n")
        f.write("Source: 元寂计划.docx\n\n")
        
        # 遍历所有段落
        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                f.write("\n")
                continue
            
            # 根据样式判断标题级别
            style_name = para.style.name.lower() if para.style else ""
            
            if 'heading 1' in style_name or style_name == 'title':
                f.write(f"# {text}\n\n")
            elif 'heading 2' in style_name:
                f.write(f"## {text}\n\n")
            elif 'heading 3' in style_name:
                f.write(f"### {text}\n\n")
            elif 'heading 4' in style_name:
                f.write(f"#### {text}\n\n")
            else:
                # 普通段落
                f.write(f"{text}\n\n")
        
        # 处理表格
        for table in doc.tables:
            f.write("\n| ")
            # 表头
            headers = [cell.text.strip() for cell in table.rows[0].cells]
            f.write(" | ".join(headers))
            f.write(" |\n")
            f.write("| ")
            f.write(" | ".join(["---"] * len(headers)))
            f.write(" |\n")
            
            # 表格内容
            for row in table.rows[1:]:
                cells = [cell.text.strip() for cell in row.cells]
                f.write("| ")
                f.write(" | ".join(cells))
                f.write(" |\n")
            
            f.write("\n")

if __name__ == "__main__":
    docx_path = "元寂计划.docx"
    md_path = "YUANJI_PLAN.md"
    
    try:
        docx_to_markdown(docx_path, md_path)
        print(f"成功转换: {docx_path} -> {md_path}")
    except Exception as e:
        print(f"转换失败: {e}", file=sys.stderr)
        sys.exit(1)
