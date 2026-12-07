# -*- coding: utf-8 -*-
"""命令行入口：python cli.py data/*.xlsx --template templates/报告模板.docx"""
import argparse, glob, json, sys
import config
from runner import run_one

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--template", default=str(config.TPL_DIR / "报告模板.docx"))
    a = ap.parse_args()

    files = []
    for pat in a.inputs:
        files += glob.glob(pat)
    if not files:
        sys.exit("没有匹配到输入文件")

    ok, fail = [], []
    for f in files:
        print(f"[处理] {f}")
        try:
            ok.append(run_one(f, a.template))
        except Exception as e:
            fail.append({"file": f, "error": str(e)})
    print(json.dumps({"成功": len(ok), "失败": len(fail), "失败明细": fail}, ensure_ascii=False, indent=2))
    sys.exit(0 if not fail else 1)

if __name__ == "__main__":
    main()