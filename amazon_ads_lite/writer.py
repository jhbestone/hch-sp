from __future__ import annotations

import html
import json
from pathlib import Path

import pandas as pd

from .brand_guard import assert_brand_intact


def write_outputs(result: dict[str, object], output_dir: Path) -> dict[str, Path]:
    assert_brand_intact(result.get("meta", {}))
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    excel_path = output_dir / "analysis_result.xlsx"
    json_path = output_dir / "analysis_data.json"
    html_path = output_dir / "report.html"

    frames = {
        "Summary": result["summary"],
        "NegativeCandidates": result["negative"],
        "PlacementExact": result["exact"],
        "BidDownCandidates": result["bid_down"],
        "AllSearchTerms": result["all_search_terms"],
    }
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        for sheet_name, frame in frames.items():
            frame.to_excel(writer, sheet_name=sheet_name, index=False)

    serializable = {
        "meta": result["meta"],
        "summary": frame_records(result["summary"]),
        "negative": frame_records(result["negative"]),
        "exact": frame_records(result["exact"]),
        "bid_down": frame_records(result["bid_down"]),
        "all_search_terms": frame_records(result["all_search_terms"]),
    }
    json_path.write_text(json.dumps(serializable, ensure_ascii=False, indent=2), encoding="utf-8")

    template_path = Path(__file__).parent / "templates" / "report.html"
    template = template_path.read_text(encoding="utf-8")
    html_path.write_text(render_html(template, serializable), encoding="utf-8")

    return {"excel": excel_path, "json": json_path, "html": html_path}


def frame_records(df: pd.DataFrame) -> list[dict]:
    cleaned = df.replace({pd.NA: None})
    return json.loads(cleaned.to_json(orient="records", force_ascii=False))


def render_html(template: str, data: dict[str, object]) -> str:
    title = html.escape(str(data.get("meta", {}).get("title", "Amazon SP 广告分析 Lite")))
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return template.replace("__TITLE__", title).replace("__REPORT_DATA__", payload)
