# Report writing field notes

Version 1.0 · 2026-11-29. Reuses the existing report-engineering pack, evaluator and human confirmation gates; the 100-point editing rubric is a narrow internal exercise, not a new reporting template.

- [Official-policy delta](../../../../tracks/hackerone/report-engineering/OFFICIAL-SOURCES.zh-CN.md): severity default from 2026-09-21 plus opt-out and accepted-method differences.
- [Writing choices and public examples](../../../../tracks/hackerone/report-engineering/writing-practice/WRITING-NOTES.zh-CN.md): name exactly the exposed data, separate maintainer confirmation from reporter retest and unknown material.
- [Report practice and grading](../../../../tracks/hackerone/report-engineering/writing-practice/README.zh-CN.md): independent before/after scores and simulated clarification. Typical edits: distinguish the initial filter from the follow-on repair; name the application verifier rather than assigning behavior to storage; separately report a 200 denial page and the failed protected access.

## 1.1 · 2026-11-29：先理解，再评价文风

[匿名双语对照](../../../../tracks/hackerone/writing-reader-study/README.zh-CN.md)用相同公开事实，先问读者能否复述变化、必要条件、权限边界和未验证范围，再揭示底稿。简短稿可得高可读分，却漏掉预检的来源维度；术语齐全的稿可全答，却更费扫描。不要从一次样本的总分挑“默认赢家”；合并经过事实复核的优点。

[编辑例](../../../../tracks/hackerone/writing-reader-study/EDITED-EXAMPLE.md)：具体地写缓存会按来源分开保存，而不是重复“变体元数据”；标题和第一句回答“发生了什么”，接着补输入条件、四个预检维度和权限边界，来源另列。没有真人计时或长期结果。
