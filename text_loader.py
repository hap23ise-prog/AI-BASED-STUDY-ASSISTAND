from pathlib import Path

def load_text(file_path: str) -> str:
    path = Path(file_path)
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="latin-1")

def load_docx(file_path: str) -> str:
    from docx import Document
    doc = Document(str(Path(file_path)))
    lines = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        style = para.style.name if para.style else ""
        if "Heading 1" in style:
            lines.append(f"\n# {text}")
        elif "Heading 2" in style:
            lines.append(f"\n## {text}")
        elif "Heading 3" in style:
            lines.append(f"\n### {text}")
        elif "List" in style:
            lines.append(f"  • {text}")
        else:
            lines.append(text)
    for i, table in enumerate(doc.tables):
        lines.append(f"\n[Table {i+1}]")
        for row in table.rows:
            row_text = " | ".join(c.text.strip() for c in row.cells if c.text.strip())
            if row_text:
                lines.append(row_text)
    return "\n".join(lines)