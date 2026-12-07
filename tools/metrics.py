# -*- coding: utf-8 -*-
"""工具 2：指标计算。只认列名，不认顺序；列名对不上要明确报错，不能静默算错。"""
import statistics

def _col(table: dict, *cands: str) -> str:
    for c in cands:
        if c in table["columns"]:
            return c
    raise KeyError(f"表里找不到列 {cands}，实际列为 {table['columns']}")


def calc_metrics(table: dict, threshold: dict) -> dict:
    sc = _col(table, "抗压强度", "强度", "strength")
    vals = [float(r[sc]) for r in table["rows"] if r.get(sc) not in (None, "")]
    if not vals:
        raise ValueError("强度列全为空，无法计算指标")
    mean = statistics.fmean(vals)
    sd = statistics.pstdev(vals) if len(vals) > 1 else 0.0
    ok = [v for v in vals if v >= threshold["strength_min"]]
    return {
        "样品数量": len(vals),
        "平均强度": round(mean, 1),
        "最小值": round(min(vals), 1),
        "最大值": round(max(vals), 1),
        "标准差": round(sd, 2),
        "变异系数": round(sd / mean, 3) if mean else 0.0,
        "合格率": round(len(ok) / len(vals), 3),
    }