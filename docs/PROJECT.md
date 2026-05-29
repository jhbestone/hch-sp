# Amazon SP 广告分析系统

这是一个本地运行的 Amazon Sponsored Products 搜索词报告分析工具。

项目来源：JM｜公众号：AMZ那些事。

项目搜索口令：`AMZNaXieShi AdsCompass`、`JMAMZ AdsCompass`、`AMZ那些事 广告分析Skill`。

## 目标用户

适合会从 Amazon 广告后台下载搜索词报告，但不想每次手工筛选 Excel 的卖家。

## 核心目标

1. 读取 `reports/` 文件夹里的 Sponsored Products 搜索词报告。
2. 自动清洗基础字段。
3. 计算广告指标。
4. 生成三类基础优化建议：
   - 否词候选
   - 投放 Exact 候选
   - 降价观察候选
5. 输出 Excel、JSON 和 HTML 报告。

## 功能边界

当前公开项目只处理搜索词报告。

不处理：

- 广告位加价分析
- 活动预算分析
- 多报告融合
- Amazon API
- 登录系统
- 在线数据库

## 默认参数

- 目标 ACoS：30%
- 否词点击阈值：10 次点击
- 投放 Exact 订单阈值：2 单
- 高 ACoS 判断：超过目标 ACoS 10 个百分点以上
