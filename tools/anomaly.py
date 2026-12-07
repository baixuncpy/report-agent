# -*- coding: utf-8 -*-
"""工具 3：异常筛查。规则先于模型：能用一条 if 判断的，不要交给大模型猜。"""
def screen_anomalies(table: dict, metrics: dict, threshold: dict) -> dict:
    issues = []
    sc = "抗压强度" if "抗压强度" in table["columns"] else ("强度" if "强度" in table["columns"] else None)
    if sc:
        for i, r in enumerate(table["rows"], 1):
            v = r.get(sc)
            if v in (None, ""):
                issues.append({"行": i, "类型": "缺测", "说明": "强度为空"})
            elif float(v) < threshold["strength_min"]:
                issues.append({"行": i, "类型": "强度不足", "说明": f"{v} < {threshold['strength_min']}"})
    if metrics["合格率"] < threshold["qualified_rate"]:
        issues.append({"行": "-", "类型": "批次不合格", "说明": f"合格率 {metrics['合格率']}"})
    if metrics.get("变异系数", 0) > threshold["cv_max"]:
        issues.append({"行": "-", "类型": "离散过大", "说明": f"变异系数 {metrics['变异系数']}"})
    return {"issues": issues, "异常数量": len(issues)}