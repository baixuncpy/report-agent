# -*- coding: utf-8 -*-
"""工具 1：表格读取。把 Excel/CSV 读成统一结构，屏蔽掉源文件格式差异。"""
from pathlib import Path
import pandas as pd


def read_table(path: str) -> dict:
    p = Path(path)
    if p.suffix.lower() in (".xlsx", ".xls"):
        df = pd.read_excel(p, sheet_name=0)
    else:
        df = pd.read_csv(p, encoding="utf-8-sig")
    df.columns = [str(c).strip() for c in df.columns]
    df = df.dropna(how="all")
    return {
        "path": str(p),
        "columns": list(df.columns),
        "rows": df.to_dict(orient="records"),
        "n": len(df),
    }