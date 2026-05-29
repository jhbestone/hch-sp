#!/usr/bin/env python3
from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    from amazon_ads_lite import (
        AnalysisConfig,
        analyze_search_terms,
        demo_search_terms,
        find_search_term_report,
        read_report,
        write_outputs,
    )
except ModuleNotFoundError as exc:
    if exc.name in {"pandas", "openpyxl", "xlrd"}:
        print("缺少运行依赖，请先执行：python3 -m pip install -r requirements.txt", file=sys.stderr)
        raise SystemExit(1) from exc
    raise


def parse_args() -> argparse.Namespace:
    base_dir = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="分析 Amazon SP 搜索词报告并生成 Lite 分析结果。")
    parser.add_argument("--reports", default=str(base_dir / "reports"), help="存放搜索词报告的文件夹")
    parser.add_argument("--output", default=str(base_dir / "output"), help="输出结果文件夹")
    parser.add_argument("--target-acos", type=float, default=0.30, help="目标 ACoS，例如 0.30 表示 30%%")
    parser.add_argument("--title", default="Amazon SP 广告分析 Lite", help="HTML 报告标题")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    report_dir = Path(args.reports).expanduser().resolve()
    output_dir = Path(args.output).expanduser().resolve()
    config = AnalysisConfig(target_acos=args.target_acos, title=args.title)

    source_name = "演示数据"
    is_demo = False
    warnings_list: list[str] = []

    try:
        report_path, warnings_list = find_search_term_report(report_dir)
        source_name = report_path.name
        raw = read_report(report_path)
    except FileNotFoundError as exc:
        is_demo = True
        raw = demo_search_terms()
        warnings_list = [
            "当前 reports/ 文件夹为空，已使用内置 Mock 数据生成演示报告。",
            "把真实搜索词报告放进 reports/ 后再次运行，即可切换为真实分析。",
        ]
    except Exception as exc:
        print(f"读取报告失败：{exc}", file=sys.stderr)
        return 1

    try:
        result = analyze_search_terms(
            raw,
            config,
            source_name=source_name,
            is_demo=is_demo,
            warnings_list=warnings_list,
        )
        paths = write_outputs(result, output_dir)
    except Exception as exc:
        print(f"分析失败：{exc}", file=sys.stderr)
        return 1

    print("分析完成")
    print(f"数据模式：{'演示数据' if is_demo else '真实报告'}")
    print(f"Excel：{paths['excel']}")
    print(f"JSON：{paths['json']}")
    print(f"HTML：{paths['html']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
