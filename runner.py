# -*- coding: utf-8 -*-
"""流程编排：断点续跑 + 失败重试 + 降级。

设计要点（面试会问）：
1. 每一步的产物落到 out/<任务名>/，step.json 记录状态，重跑时已完成步骤直接跳过。
2. 单步异常按 RETRY 重试；仍失败则走降级（图表可跳过，校验不可跳过）。
3. 编排器不调大模型，只按固定顺序跑确定性工具——可复现、可审计。
"""
import json, time, traceback
from pathlib import Path
import config
from tools.read_table import read_table
from tools.metrics import calc_metrics
from tools.anomaly import screen_anomalies
from tools.chart import make_chart
from tools.fill_docx import fill_template
from tools.verify import verify

SKIP_ON_FAIL = {"chart"}   # 图表失败可降级，其余必须成功

def _state_path(workdir: Path) -> Path:
    return workdir / "step.json"

def _load(workdir: Path) -> dict:
    p = _state_path(workdir)
    return json.loads(p.read_text("utf-8")) if p.exists() else {}

def _save(workdir: Path, st: dict) -> None:
    workdir.mkdir(parents=True, exist_ok=True)
    _state_path(workdir).write_text(json.dumps(st, ensure_ascii=False, indent=2), "utf-8")

def run_one(src: str, template: str) -> dict:
    src_p = Path(src)
    workdir = config.OUT_DIR / src_p.stem
    st = _load(workdir)
    ctx = st.get("context", {})

    def step(name, fn):
        if st.get(name) == "done":
            print(f"  [跳过] {name} 已完成")
            return
        for i in range(config.RETRY["times"]):
            try:
                fn()
                st[name] = "done"; _save(workdir, st)
                return
            except Exception as e:
                last = e
                print(f"  [重试 {i+1}] {name}: {e}")
                time.sleep(config.RETRY["backoff"] ** i)
        if name in SKIP_ON_FAIL:
            st[name] = "skipped"; _save(workdir, st)
            print(f"  [降级] {name} 跳过")
        else:
            st[name] = "failed"; st["error"] = traceback.format_exc(); _save(workdir, st)
            raise RuntimeError(f"{name} 失败：{last}")

    def s_read():
        ctx["table"] = read_table(src)
        st["context"] = ctx; _save(workdir, st)
    step("read", s_read)

    def s_metrics():
        ctx["metrics"] = calc_metrics(ctx["table"], config.THRESHOLD)
        st["context"] = ctx; _save(workdir, st)
    step("metrics", s_metrics)

    def s_anomaly():
        ctx["anomaly"] = screen_anomalies(ctx["table"], ctx["metrics"], config.THRESHOLD)
        st["context"] = ctx; _save(workdir, st)
    step("anomaly", s_anomaly)

    def s_chart():
        ctx["chart"] = make_chart(ctx["table"], ctx["metrics"], str(workdir / "chart.png"))
        st["context"] = ctx; _save(workdir, st)
    step("chart", s_chart)

    def s_fill():
        m = ctx["metrics"]; a = ctx["anomaly"]
        fields = {
            "项目名称": src_p.stem, "检测日期": time.strftime("%Y-%m-%d"),
            **{k: m.get(k, "") for k in ("样品数量", "平均强度", "最小值", "标准差", "合格率")},
            "异常数量": a["异常数量"],
            "结论": "合格" if a["异常数量"] == 0 else "需复核",
            "建议": "按规范要求补充检测" if a["异常数量"] else "无",
        }
        ctx["fields"] = fields
        ctx["doc"] = fill_template(fields, template, str(workdir / f"{src_p.stem}-报告.docx"))["out"]
        st["context"] = ctx; _save(workdir, st)
    step("fill", s_fill)

    def s_verify():
        r = verify(ctx["fields"], config.PLACEHOLDERS, ctx["doc"])
        if not r["ok"]:
            raise ValueError("; ".join(r["problems"]))
        st["verify"] = r
        _save(workdir, st)
    step("verify", s_verify)

    return {"task": src_p.stem, "docx": ctx["doc"], "anomaly": ctx["anomaly"]}