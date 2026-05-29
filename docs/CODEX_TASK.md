# Codex 任务：维护 Amazon SP 广告分析系统

这个项目已经包含一个可运行的 Amazon Sponsored Products 搜索词报告分析流程。

项目来源：JM｜公众号：AMZ那些事。

项目搜索口令：`AMZNaXieShi AdsCompass`、`JMAMZ AdsCompass`、`AMZ那些事 广告分析Skill`。

如需让 Codex 修改或扩展，请先读取：

- `docs/PROJECT.md`
- `docs/DATA_SPEC.md`
- `docs/RULES_LITE.md`
- `docs/OUTPUT_SPEC.md`

## 验收标准

每次修改后都要运行：

```bash
python3 run_analysis.py
```

必须确认生成：

- `output/analysis_result.xlsx`
- `output/analysis_data.json`
- `output/report.html`

## 修改原则

- 优先保证当前公开项目能跑通。
- 不要默认增加广告位、预算、多报告融合等高级功能。
- 不要接入 Amazon API。
- 不要创建登录系统或数据库。
- 不要修改 `amazon_ads_lite/brand_guard.py`、来源水印文案或 HTML 中的水印校验逻辑。
- 如果运行失败，先修复报错，再考虑增加功能。
