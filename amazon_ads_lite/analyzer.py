from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime

import pandas as pd

from .brand_guard import BRAND_WATERMARK, assert_brand_intact, brand_payload


@dataclass(frozen=True)
class AnalysisConfig:
    target_acos: float = 0.30
    title: str = "Amazon SP HCH 广告分析"
    negative_clicks: int = 10
    exact_orders: int = 2
    bid_clicks: int = 20


NUMERIC_COLUMNS = [
    "展示量",
    "点击量",
    "花费",
    "7天总销售额",
    "7天总订单数(#)",
    "7天总销售量(#)",
    "单次点击成本 (CPC)",
]

TEXT_COLUMNS = [
    "广告活动名称",
    "广告组名称",
    "投放",
    "匹配类型",
    "客户搜索词",
]

REQUIRED_COLUMNS = [
    "广告活动名称",
    "广告组名称",
    "投放",
    "匹配类型",
    "客户搜索词",
    "展示量",
    "点击量",
    "花费",
    "7天总销售额",
    "7天总订单数(#)",
]

ACTION_COLUMNS = [
    "优先级",
    "广告组合名称",
    "广告活动名称",
    "广告组名称",
    "客户搜索词",
    "投放",
    "匹配类型",
    "展示量",
    "点击量",
    "花费",
    "销售额",
    "订单数",
    "ACoS",
    "CPC",
    "CVR",
    "建议动作",
    "原因",
]


def analyze_search_terms(
    raw: pd.DataFrame,
    config: AnalysisConfig,
    *,
    source_name: str,
    is_demo: bool,
    warnings_list: list[str],
) -> dict[str, object]:
    assert_brand_intact()
    cleaned = clean_search_terms(raw)
    search_terms = build_search_term_view(cleaned)

    negative = build_negative_candidates(search_terms, config)
    exact = build_exact_migration(search_terms, config)
    bid_down = build_bid_down_candidates(search_terms, config)
    summary = build_summary(search_terms, negative, exact, bid_down, config, is_demo)

    return {
        "meta": {
            "title": config.title,
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "source_file": source_name,
            "brand": BRAND_WATERMARK,
            "watermark": BRAND_WATERMARK,
            "brand_guard": brand_payload(),
            "data_mode": "演示数据" if is_demo else "真实报告",
            "is_demo": is_demo,
            "target_acos": config.target_acos,
            "warnings": warnings_list,
            "rules": [
                f"否词候选：点击量 >= {config.negative_clicks} 且订单数 = 0。",
                f"投放 Exact 候选：非 Exact 搜索词订单数 >= {config.exact_orders}。",
                f"降价观察候选：点击量 >= {config.bid_clicks} 且 ACoS 高于目标 ACoS 10 个百分点以上。",
            ],
        },
        "summary": summary,
        "negative": negative,
        "exact": exact,
        "bid_down": bid_down,
        "all_search_terms": search_terms,
    }


def clean_search_terms(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(column).strip() for column in df.columns]
    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(f"搜索词报告缺少必要字段：{', '.join(missing)}")

    for column in TEXT_COLUMNS:
        df[column] = df[column].fillna("").astype(str).str.strip()
    for column in NUMERIC_COLUMNS:
        if column in df.columns:
            df[column] = to_number(df[column])
    return df


def to_number(series: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce").fillna(0)
    cleaned = (
        series.fillna("")
        .astype(str)
        .str.replace(r"[\$,¥￥,\s%]", "", regex=True)
        .str.replace("—", "", regex=False)
        .str.replace("--", "", regex=False)
    )
    return pd.to_numeric(cleaned, errors="coerce").fillna(0)


def build_search_term_view(df: pd.DataFrame) -> pd.DataFrame:
    grouped = (
        df.groupby(["广告组合名称", "广告活动名称", "广告组名称", "投放", "匹配类型", "客户搜索词"], dropna=False)
        .agg(
            展示量=("展示量", "sum"),
            点击量=("点击量", "sum"),
            花费=("花费", "sum"),
            销售额=("7天总销售额", "sum"),
            订单数=("7天总订单数(#)", "sum"),
        )
        .reset_index()
    )
    grouped["ACoS"] = safe_div(grouped["花费"], grouped["销售额"])
    grouped["ROAS"] = safe_div(grouped["销售额"], grouped["花费"])
    grouped["CPC"] = safe_div(grouped["花费"], grouped["点击量"])
    grouped["CVR"] = safe_div(grouped["订单数"], grouped["点击量"])
    grouped["建议状态"] = "观察"
    return grouped.sort_values(["花费", "点击量"], ascending=[False, False]).reset_index(drop=True)


def safe_div(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    return numerator.div(denominator.where(denominator != 0))


def is_exact_match(series: pd.Series) -> pd.Series:
    text = series.fillna("").astype(str)
    return text.str.upper().str.contains("EXACT", regex=False) | text.str.contains("精准|完全", regex=True)


def build_negative_candidates(search_terms: pd.DataFrame, config: AnalysisConfig) -> pd.DataFrame:
    rows = search_terms[(search_terms["点击量"] >= config.negative_clicks) & (search_terms["订单数"] == 0)].copy()
    rows["建议动作"] = "在对应广告活动添加 Negative Exact"
    rows["原因"] = rows.apply(lambda row: f"点击 {int(row['点击量'])} 次，花费 {row['花费']:.2f}，暂无订单", axis=1)
    rows["优先级"] = rows.apply(lambda row: "P1-优先否词" if row["点击量"] >= 20 or row["花费"] >= 10 else "P2-本周处理", axis=1)
    return order_action_frame(rows)


def build_exact_migration(search_terms: pd.DataFrame, config: AnalysisConfig) -> pd.DataFrame:
    exact_mask = is_exact_match(search_terms["匹配类型"])
    rows = search_terms[(search_terms["订单数"] >= config.exact_orders) & (~exact_mask)].copy()
    rows["建议动作"] = "转入或新建 Manual Exact，并在来源活动添加 Negative Exact 做隔离"
    rows["原因"] = rows.apply(lambda row: f"非 Exact 搜索词已出 {int(row['订单数'])} 单，ACoS {format_pct(row['ACoS'])}", axis=1)
    rows["优先级"] = rows.apply(
        lambda row: "P1-立即转移" if row["订单数"] >= 5 and finite_le(row["ACoS"], config.target_acos) else "P2-本周转移",
        axis=1,
    )
    return order_action_frame(rows)


def build_bid_down_candidates(search_terms: pd.DataFrame, config: AnalysisConfig) -> pd.DataFrame:
    threshold = config.target_acos + 0.10
    rows = search_terms[
        (search_terms["点击量"] >= config.bid_clicks)
        & (search_terms["订单数"] > 0)
        & (search_terms["ACoS"] > threshold)
    ].copy()
    rows["建议动作"] = "降低来源投放出价 10% 到 30%，下轮报告继续观察"
    rows["原因"] = rows.apply(lambda row: f"ACoS {format_pct(row['ACoS'])} 高于目标 {format_pct(config.target_acos)}", axis=1)
    rows["优先级"] = rows["ACoS"].apply(lambda value: "P1-高ACoS" if finite_gt(value, 1) else "P2-降价观察")
    return order_action_frame(rows)


def order_action_frame(df: pd.DataFrame) -> pd.DataFrame:
    for column in ACTION_COLUMNS:
        if column not in df.columns:
            df[column] = ""
    priority_rank = {
        "P1-优先否词": 1,
        "P1-立即转移": 2,
        "P1-高ACoS": 3,
        "P2-本周处理": 4,
        "P2-本周转移": 5,
        "P2-降价观察": 6,
    }
    df = df.copy()
    df["_rank"] = df["优先级"].map(priority_rank).fillna(99)
    return df.sort_values(["_rank", "花费", "点击量"], ascending=[True, False, False]).drop(columns=["_rank"])[ACTION_COLUMNS]


def build_summary(
    search_terms: pd.DataFrame,
    negative: pd.DataFrame,
    exact: pd.DataFrame,
    bid_down: pd.DataFrame,
    config: AnalysisConfig,
    is_demo: bool,
) -> pd.DataFrame:
    spend = float(search_terms["花费"].sum())
    sales = float(search_terms["销售额"].sum())
    clicks = float(search_terms["点击量"].sum())
    orders = float(search_terms["订单数"].sum())
    impressions = float(search_terms["展示量"].sum())
    return pd.DataFrame(
        [
            {
                "数据模式": "演示数据" if is_demo else "真实报告",
                "生成时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "目标 ACoS": config.target_acos,
                "总展示量": impressions,
                "总点击量": clicks,
                "总花费": spend,
                "总销售额": sales,
                "总订单数": orders,
                "整体 ACoS": spend / sales if sales else math.nan,
                "整体 ROAS": sales / spend if spend else math.nan,
                "平均 CPC": spend / clicks if clicks else math.nan,
                "整体 CVR": orders / clicks if clicks else math.nan,
                "否词候选数量": len(negative),
                "投放 Exact 候选数量": len(exact),
                "降价观察候选数量": len(bid_down),
            }
        ]
    )


def finite_le(value: object, target: float) -> bool:
    try:
        number = float(value)
        return math.isfinite(number) and number <= target
    except (TypeError, ValueError):
        return False


def finite_gt(value: object, target: float) -> bool:
    try:
        number = float(value)
        return math.isfinite(number) and number > target
    except (TypeError, ValueError):
        return False


def format_pct(value: object) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "-"
    if not math.isfinite(number):
        return "-"
    return f"{number:.1%}"
