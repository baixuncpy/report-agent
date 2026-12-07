# -*- coding: utf-8 -*-
"""LangGraph 版编排：把 runner 里的确定性工具挂成节点，让"下一步走哪"由状态决定。

为什么还要留 runner.py：LangGraph 不在环境里时（部署机没装、版本冲突）能立刻降级，
流程照样跑通。面试被问"为什么用框架"要能答：不是为炫技，是为了让重试与回退显式可见。

运行：
    pip install langgraph
    python graph_langgraph.py data/检测批次-1.xlsx
"""
import sys
from pathlib import Path

import config
from tools.read_table import read_table
from tools.metrics import calc_metrics
from tools.anomaly import screen_anomalies
from tools.chart import make_chart
from tools.fill_docx import fill_template
from tools.verify import verify

try:
    from langgraph.graph import StateGraph, END
    HAS_LG = True
except ImportError:                      # 降级：没有 langgraph 就报错提示，不静默假装成功
    HAS_LG = False


def _n_read(s):
    s["table"] = read_table(s["src"])
    return s

def _n_metrics(s):
    s["metrics"] = calc_metrics(s["table"], config.THRESHOLD)
    return s

def _n_anomaly(s):
    s["anomaly"] = screen_anomalies(s["table"], s["metrics"], config.THRESHOLD)
    return s

def _n_chart(s):
    try:
        s["chart"] = make_chart(s["table"], s["metrics"], s["chart_path"])
        s["chart_ok"] = True
    except Exception as e:
        s["chart_ok"] = False          # 图表是"可降级"步骤，失败不阻断
        s["chart_err"] = str(e)
    return s

def _n_fill(s):
    m, a = s["metrics"], s["anomaly"]
    s["fields"] = {
        "项目名称": Path(s["src"]).stem, "检测日期": "2026-12-07",
        **{k: m.get(k, "") for k in ("样品数量", "平均强度", "最小值", "标准差", "合格率")},
        "异常数量": a["异常数量"],
        "结论": "合格" if a["异常数量"] == 0 else "需复核",
        "建议": "按规范要求补充检测" if a["异常数量"] else "无",
    }
    s["doc"] = fill_template(s["fields"], s["template"], s["out_docx"])["out"]
    s["attempt"] = s.get("attempt", 0) + 1
    return s

def _n_verify(s):
    s["report"] = verify(s["fields"], config.PLACEHOLDERS, s["doc"])
    return s

def _route_after_verify(s):
    """校验不过且重试次数没用完 → 回填；否则结束。这就是"失败重试"的可视化。"""
    if s["report"]["ok"]:
        return "end"
    if s.get("attempt", 0) >= config.RETRY["times"]:
        return "end"
    return "fill"


def build():
    g = StateGraph(dict)
    for name, fn in [("read", _n_read), ("metrics", _n_metrics), ("anomaly", _n_anomaly),
                     ("chart", _n_chart), ("fill", _n_fill), ("verify", _n_verify)]:
        g.add_node(name, fn)
    g.set_entry_point("read")
    g.add_edge("read", "metrics")
    g.add_edge("metrics", "anomaly")
    g.add_edge("anomaly", "chart")
    g.add_edge("chart", "fill")
    g.add_edge("fill", "verify")
    g.add_conditional_edges("verify", _route_after_verify, {"fill": "fill", "end": END})
    return g.compile()


def main(argv):
    if not HAS_LG:
        sys.exit("未安装 langgraph。请 pip install langgraph，或改用 python cli.py（确定性顺序版）")
    src = argv[1] if len(argv) > 1 else "data/检测批次-1.xlsx"
    work = config.OUT_DIR / Path(src).stem
    work.mkdir(parents=True, exist_ok=True)
    out = build().invoke({
        "src": src,
        "template": str(config.TPL_DIR / "报告模板.docx"),
        "out_docx": str(work / "报告.docx"),
        "chart_path": str(work / "chart.png"),
    })
    print("生成：", out.get("doc"))
    print("校验：", out.get("report"))


if __name__ == "__main__":
    main(sys.argv)
