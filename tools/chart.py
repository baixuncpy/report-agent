# -*- coding: utf-8 -*-
"""工具 4：图表生成。无界面环境必须用 Agg 后端，否则服务器上会崩。"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def make_chart(table: dict, metrics: dict, out_png: str) -> str:
    sc = "抗压强度" if "抗压强度" in table["columns"] else "强度"
    vals = [float(r[sc]) for r in table["rows"] if r.get(sc) not in (None, "")]
    Path(out_png).parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6, 3.2), dpi=150)
    ax.bar(range(1, len(vals) + 1), vals, color="#1a3a5c")
    ax.axhline(metrics["平均强度"], color="#c0392b", ls="--", lw=1, label=f"mean {metrics['平均强度']}")
    ax.set_xlabel("sample"); ax.set_ylabel("strength (MPa)"); ax.legend()
    fig.tight_layout(); fig.savefig(out_png); plt.close(fig)
    return out_png