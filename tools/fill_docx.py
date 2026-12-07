# -*- coding: utf-8 -*-
"""工具 5：模板填充。只替换 {{占位符}}，没被替换的必须留下痕迹，不能静默漏填。"""
import re
from pathlib import Path
from docx import Document

PAT = re.compile(r"\{\{\s*([^{}]+?)\s*\}\}")

def fill_template(context: dict, template: str, out_docx: str) -> dict:
    doc = Document(template)
    hit = set()

    def sub(text: str) -> str:
        def repl(m):
            k = m.group(1).strip()
            if k in context:
                hit.add(k)
                return str(context[k])
            return m.group(0)
        return PAT.sub(repl, text)

    for p in doc.paragraphs:
        if "{{" in p.text:
            for r in p.runs:
                r.text = sub(r.text)
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.text = sub(r.text)
    Path(out_docx).parent.mkdir(parents=True, exist_ok=True)
    doc.save(out_docx)
    return {"out": out_docx, "filled": sorted(hit)}