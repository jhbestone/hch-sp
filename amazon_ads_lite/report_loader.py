from __future__ import annotations

import warnings
from pathlib import Path

import pandas as pd

REPORT_PREFIX = "商品推广_搜索词"
REPORT_SUFFIXES = {".xlsx", ".xls", ".csv"}


def find_search_term_report(report_dir: Path) -> tuple[Path, list[str]]:
    report_dir = Path(report_dir)
    if not report_dir.exists():
        raise FileNotFoundError(f"报告文件夹不存在：{report_dir}")
    if not report_dir.is_dir():
        raise NotADirectoryError(f"报告路径不是文件夹：{report_dir}")

    files = [
        path
        for path in report_dir.iterdir()
        if path.is_file() and path.suffix.lower() in REPORT_SUFFIXES and not path.name.startswith("~$")
    ]
    matches = sorted(path for path in files if is_search_term_report(path))
    if not matches:
        folder_label = "reports/" if report_dir.name == "reports" else str(report_dir)
        raise FileNotFoundError(
            f"缺少搜索词报告：请将文件名以「{REPORT_PREFIX}」开头，或包含「搜索词」/「search term」的 xlsx、xls、csv 放入 {folder_label}"
        )

    warnings_list: list[str] = []
    if len(matches) > 1:
        warnings_list.append(f"找到 {len(matches)} 份搜索词报告，已使用：{matches[0].name}")
    return matches[0], warnings_list


def is_search_term_report(path: Path) -> bool:
    name = path.name.lower()
    return path.name.startswith(REPORT_PREFIX) or "搜索词" in path.name or "search term" in name


def read_report(path: Path) -> pd.DataFrame:
    suffix = path.suffix.lower()
    if suffix in {".xlsx", ".xls"}:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return pd.read_excel(path)
    if suffix == ".csv":
        last_error: Exception | None = None
        for encoding in ("utf-8-sig", "utf-8", "gb18030"):
            try:
                return pd.read_csv(path, encoding=encoding)
            except UnicodeDecodeError as exc:
                last_error = exc
        if last_error:
            raise last_error
    raise ValueError(f"不支持的文件格式：{path.name}")
