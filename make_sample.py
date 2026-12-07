# -*- coding: utf-8 -*-
"""生成 3 份示例检测数据 + 一份 Word 模板，方便先跑通再换真数据。"""
import random
from pathlib import Path
import pandas as pd
from docx import Document
import config

def main():
    random.seed(7)
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    config.TPL_DIR.mkdir(parents=True, exist_ok=True)
    for i, n in enumerate([18, 24, 12], 1):
        rows = []
        for j in range(n):
            v = round(random.gauss(30 - i, 3), 1)
            if j == 1:
                v = 22.4          # 故意造一条不合格
            rows.append({"样品编号": f"C{i}-{j+1:02d}", "抗压强度": v, "龄期(天)": 28})
        pd.DataFrame(rows).to_excel(config.DATA_DIR / f"检测批次-{i}.xlsx", index=False)

    doc = Document()
    doc.add_heading("混凝土抗压强度检测报告", level=1)
    doc.add_paragraph("项目名称：{{项目名称}}")
    doc.add_paragraph("检测日期：{{检测日期}}")
    t = doc.add_table(rows=4, cols=2)
    pairs = [("样品数量", "{{样品数量}}"), ("平均强度", "{{平均强度}}"),
             ("最小值", "{{最小值}}"), ("合格率", "{{合格率}}")]
    for r, (k, v) in zip(t.rows, pairs):
        r.cells[0].text = k
        r.cells[1].text = v
    doc.add_paragraph("异常数量：{{异常数量}}")
    doc.add_paragraph("结论：{{结论}}")
    doc.add_paragraph("建议：{{建议}}")
    doc.save(config.TPL_DIR / "报告模板.docx")
    print("已生成 3 份示例数据与模板")

if __name__ == "__main__":
    main()