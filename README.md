# 检测数据处理与报告生成 Agent

把「读 Excel → 算指标 → 筛异常 → 画图 → 填 Word 模板 → 校验」串成一条可重跑、可审计的流水线。
替代人工「手工汇总 + 套模板」，单份报告从 30 分钟压到分钟级。

## 为什么叫 Agent，而不是脚本

脚本是一路往下跑，错一步就生成一份错的报告发出去。
这里的每一步都是一个**确定性工具函数**（纯 dict 进、dict 出），编排层负责三件事：

1. **断点续跑**：产物落 `out/<任务名>/`，`step.json` 记状态，重跑时已完成步骤直接跳过。
2. **失败重试**：单步异常按指数退避重试 3 次。
3. **降级**：图表是可选项，失败就跳过；校验不可跳过——校验不过就回填重试，直到次数用完。

模型在这里只做"决定调哪个工具、按什么顺序调"，不做数值计算。凡是能写成 `if` 的判断，都不交给模型猜。

## 快速开始

```bash
python -m pip install -r requirements.txt
python make_sample.py          # 生成 3 份示例数据 + Word 模板
python cli.py "data/*.xlsx"    # 批量跑
```

产物在 `out/检测批次-N/`：`报告.docx`、`chart.png`、`step.json`。

想用 LangGraph 版（带条件回边，校验失败自动回填）：

```bash
pip install langgraph
python graph_langgraph.py data/检测批次-1.xlsx
```

没有 langgraph 时 `graph_langgraph.py` 会明确报错退出，**不会**静默假装成功——`cli.py` 是不依赖框架的降级路径。

## 文件说明

| 文件 | 作用 |
|---|---|
| `config.py` | 阈值、占位符、重试参数，全部集中在这里 |
| `tools/read_table.py` | 表格读取，统一成 `{columns, rows, n}` |
| `tools/metrics.py` | 指标计算（均值 / 标准差 / 变异系数 / 合格率），列名对不上就报错 |
| `tools/anomaly.py` | 规则式异常筛查：缺测、强度不足、批次不合格、离散过大 |
| `tools/chart.py` | 强度分布图，Agg 后端，服务器无界面也能出图 |
| `tools/fill_docx.py` | `{{占位符}}` 替换，段落和表格单元格都覆盖 |
| `tools/verify.py` | 断言式校验：必填字段、文件大小、残留占位符 |
| `runner.py` | 确定性顺序编排 + 断点续跑 + 重试 + 降级 |
| `graph_langgraph.py` | LangGraph 版编排，条件边实现回填重试 |
| `cli.py` | 命令行入口，支持通配符批量 |

## 换成你自己的真数据

1. 把 `data/` 里的示例换成真实检测表，列名改 `config.py` 里的候选列名（`_col()` 支持多个别名）。
2. 阈值 `THRESHOLD` 按你所在项目的规范填——**这三个数字要能说出出处**。
3. Word 模板里用 `{{字段名}}` 占位，字段名必须在 `PLACEHOLDERS` 里，否则校验会拦下来。

## 已知限制

- 只支持单 sheet；多 sheet 需要 `read_table.py` 加参数。
- 模板替换是按 run 做的，如果 Word 里同一个 `{{占位符}}` 被拆到多个 run（编辑过程中常见），会漏填——`verify.py` 会报出来，而不是静默生成。
- 图表中文需要系统字体，服务器上默认 DejaVu Sans 没有中文字形，所以图内文字用英文，正文报告用中文。

## 下一步（对应简历里的"6 类工具"）

检测数据的表格式样各家不同，真正提升鲁棒性的做法是：先用模型生成"列名映射"，再进入确定性计算。
这一步留了扩展点——`read_table.py` 返回的 `columns` 就是映射的输入。
