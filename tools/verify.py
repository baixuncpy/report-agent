# -*- coding: utf-8 -*-
"""工具 6：结果校验。断言式检查，任何一条不过就重跑，别让错的报告发出去。"""
import re
from pathlib import Path
from docx import Document

def verify(context: dict, required: list, out_docx: str) -> dict:
    problems = []
    for k in required:
        v = context.get(k)
        if v in (None, ""):
            problems.append(f"字段缺失：{k}")
    p = Path(out_docx)
    if not p.exists() or p.stat().st_size < 2000:
        problems.append("输出文件不存在或过小，模板可能没填进去")
        return {"ok": False, "problems": problems}
    text = "\n".join(x.text for x in Document(out_docx).paragraphs)
    left = re.findall(r"\{\{[^{}]+\}\}", text)
    if left:
        problems.append(f"还有未替换的占位符：{sorted(set(left))}")
    return {"ok": not problems, "problems": problems}