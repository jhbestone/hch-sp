from __future__ import annotations

import pandas as pd


def demo_search_terms() -> pd.DataFrame:
    common = {
        "开始日期": "2026-05-01",
        "结束日期": "2026-05-31",
        "广告组合名称": "演示广告组合",
        "货币": "USD",
        "零售商": "Amazon",
        "国家/地区": "US",
    }

    def row(
        campaign: str,
        group: str,
        target: str,
        match_type: str,
        search_term: str,
        impressions: int,
        clicks: int,
        spend: float,
        sales: float,
        orders: int,
    ) -> dict[str, object]:
        return {
            **common,
            "广告活动名称": campaign,
            "广告组名称": group,
            "投放": target,
            "匹配类型": match_type,
            "客户搜索词": search_term,
            "展示量": impressions,
            "点击量": clicks,
            "单次点击成本 (CPC)": round(spend / clicks, 2) if clicks else 0,
            "花费": spend,
            "7天总销售额": sales,
            "7天总订单数(#)": orders,
            "7天总销售量(#)": orders,
        }

    rows = [
        row("Kitchen Storage Auto Discovery", "Auto Discovery", "close match", "AUTO", "stackable kitchen storage bins", 18500, 420, 298.00, 1540.00, 51),
        row("Kitchen Storage Broad Expansion", "Broad Scale", "kitchen storage bins", "BROAD", "clear fridge organizer bins", 21400, 480, 331.00, 1685.00, 56),
        row("Kitchen Storage Broad Expansion", "Broad Scale", "pantry storage containers", "BROAD", "pantry storage containers airtight", 17200, 350, 260.00, 1040.00, 34),
        row("Kitchen Storage Phrase Test", "Phrase Test", "under sink organizer", "PHRASE", "under sink organizer rack", 9800, 240, 202.00, 420.00, 14),
        row("Kitchen Storage Auto Discovery", "Auto Discovery", "loose match", "AUTO", "plastic drawer divider replacement", 6100, 90, 58.00, 0.00, 0),
        row("Kitchen Storage Broad Expansion", "Broad Scale", "storage box", "BROAD", "cheap plastic storage box", 8400, 115, 66.00, 0.00, 0),
        row("Kitchen Storage Exact Core", "Exact Core", "clear fridge organizer bins", "EXACT", "clear fridge organizer bins", 7600, 180, 92.00, 760.00, 25),
        row("Cable Management Auto Discovery", "Auto Discovery", "close match", "AUTO", "desk cable management tray", 15600, 330, 238.00, 1130.00, 38),
        row("Cable Management Broad Expansion", "Broad Scale", "cable tray", "BROAD", "under desk cable tray", 12100, 280, 198.00, 820.00, 27),
        row("Cable Management Phrase Test", "Phrase Test", "office drawer organizer", "PHRASE", "office drawer organizer small", 9200, 210, 174.00, 360.00, 12),
        row("Cable Management Auto Discovery", "Auto Discovery", "loose match", "AUTO", "paper tray replacement parts", 4800, 75, 41.00, 0.00, 0),
        row("Cable Management Exact Core", "Exact Core", "under desk cable tray", "EXACT", "under desk cable tray", 6300, 145, 70.00, 560.00, 18),
        row("Pet Grooming Auto Discovery", "Auto Discovery", "close match", "AUTO", "dog grooming brush for shedding", 19400, 390, 255.00, 1260.00, 42),
        row("Pet Grooming Broad Expansion", "Broad Scale", "pet grooming brush", "BROAD", "pet grooming brush", 16800, 340, 232.00, 1010.00, 34),
        row("Pet Grooming Phrase Test", "Phrase Test", "cat grooming comb", "PHRASE", "cat deshedding comb", 10300, 210, 146.00, 610.00, 20),
        row("Pet Grooming Phrase Test", "Phrase Test", "dog nail grinder", "PHRASE", "dog nail grinder quiet", 9800, 220, 176.00, 380.00, 12),
        row("Pet Grooming Auto Discovery", "Auto Discovery", "substitutes", "AUTO", "pet toy replacement part", 5600, 85, 44.00, 0.00, 0),
        row("Pet Grooming Exact Core", "Exact Core", "dog grooming brush for shedding", "EXACT", "dog grooming brush for shedding", 8200, 165, 78.00, 680.00, 22),
        row("Bathroom Storage Auto Discovery", "Auto Discovery", "close match", "AUTO", "adhesive shower caddy", 18300, 380, 249.00, 1180.00, 39),
        row("Bathroom Storage Broad Expansion", "Broad Scale", "shower caddy", "BROAD", "rustproof shower caddy", 16200, 340, 236.00, 980.00, 32),
        row("Bathroom Storage Phrase Test", "Phrase Test", "bathroom wall shelf", "PHRASE", "bathroom wall shelf", 11000, 240, 178.00, 680.00, 22),
        row("Bathroom Storage Broad Expansion", "Broad Scale", "corner shower shelf", "BROAD", "corner shower shelf no drill", 10500, 235, 194.00, 430.00, 14),
        row("Bathroom Storage Auto Discovery", "Auto Discovery", "loose match", "AUTO", "cheap shower hook", 5900, 95, 48.00, 0.00, 0),
        row("Bathroom Storage Exact Core", "Exact Core", "adhesive shower caddy", "EXACT", "adhesive shower caddy", 7200, 155, 72.00, 600.00, 20),
    ]
    return pd.DataFrame(rows)
