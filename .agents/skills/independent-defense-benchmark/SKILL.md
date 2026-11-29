---
name: independent-defense-benchmark
description: Design and score a defensive blind evaluation with immutable inputs, withheld references, negative controls and reproducible error analysis.
---


# 独立盲测、评分与错误分析

输入：来源固定的正例／匹配对照、证据规则、审核人与评分人、预定分母及停止条件。使用 Git 和 SHA-256；用同一云用户时只声称流程隔离。

1. 评分任务先封存题面、版本、标准、分母与评价规则；遮去会泄题的标签，保留真实安全语义及行号。执行者只读题面和必要辅助源码。
2. 执行者记录判定、短证据、因果、边界、修补建议和未决项；冻结文件及校验值后才解封。不要用已知正负数量硬填。
3. 分别评分判定、证据、影响和修复；报 TP、TN、FP、FN 和未完成。正例题集不报告误报率；缺失不默认为真阴性。给出真实分母、样本限制和计时边界。
4. 分类错误：题意错配、控制/数据流误解、证据过宽、影响夸大或缺依赖。仅在有明确改进且另有保留集时重试。不因小样本漂亮或历史结果而外推。
5. 验收：提交前后摘要一致、独立评分能重建、错误能落到具体方法改进；报告工程和 [证据交接](../evidence-handoff/SKILL.md) 已有，不另造模板。

[版本、实测与失败记录](references/field-notes.zh-CN.md)。
