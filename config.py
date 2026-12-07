# -*- coding: utf-8 -*-
"""全局配置：路径、阈值、必填字段。改这里，不用改代码。"""
import os
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "out"
TPL_DIR = BASE / "templates"

# 报告模板里要填的占位符，与 fill_docx 对应
PLACEHOLDERS = [
    "项目名称", "检测日期", "样品数量", "平均强度", "最小值",
    "标准差", "合格率", "异常数量", "结论", "建议",
]

# 指标判定阈值（按实际规范改）
THRESHOLD = {
    "strength_min": 25.0,      # 强度低于此值判异常
    "qualified_rate": 0.90,    # 合格率低于此值判不合格
    "cv_max": 0.15,            # 变异系数上限
}

RETRY = {
    "times": 3,                # 单步失败重试次数
    "backoff": 1.5,            # 重试间隔倍数
}

LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.siliconflow.cn/v1")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "Qwen/Qwen2.5-7B-Instruct")