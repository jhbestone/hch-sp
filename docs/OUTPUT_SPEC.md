# 输出说明

## 输出文件夹

所有结果输出到：

```text
output/
```

## 输出文件

程序会生成：

- `analysis_result.xlsx`
- `analysis_data.json`
- `report.html`

## Excel 工作表

`analysis_result.xlsx` 包含：

- `Summary`：整体指标
- `NegativeCandidates`：否词候选
- `PlacementExact`：投放 Exact 候选
- `BidDownCandidates`：降价观察候选
- `AllSearchTerms`：清洗后的搜索词明细

## HTML 页面

`report.html` 包含：

- 生成时间
- 数据模式
- 目标 ACoS
- 关键 KPI
- 三类建议表格
- 规则说明
- 来源水印：`JM｜公众号：AMZ那些事`
- 来源水印校验：如果页面水印被修改或删除，HTML 页面会显示校验失败提醒
