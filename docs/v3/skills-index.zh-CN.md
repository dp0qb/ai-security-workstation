# 研发复用入口 · 整合一期

本目录只集成经本次审核的四项通用 Skill，不复制活的任务队列、验收状态、原始任务通知或历史实验脚本。

|用途|Skill|
|---|---|
|精确源码及公开修补证据|[防御源码审阅](../../.agents/skills/defensive-source-review/SKILL.md)|
|自有组件的防御回归|[防御修补验收](../../.agents/skills/defensive-patch-verification/SKILL.md)|
|可核查的证据交接|[证据交接](../../.agents/skills/evidence-handoff/SKILL.md)|
|内部审阅报告|[专业报告写作](../../.agents/skills/security-report-writing/SKILL.md)|

经审阅 checkout：`python3 -B docs/v3/load-research-skills.py --list` 查看入口，再用 `source`、`application`、`resume` 或 `report` 读取文本与 SHA-256。装载不执行 Markdown，不写状态，不验证授权，也不启用自动发现。

未移入的历史资料请从[固定证据索引](https://github.com/dp0qb/ai-security-workstation/blob/7ac3d54ed2f75d9479d13fe10ec49d2157e192ab/docs/v3/research-continuity-status.zh-CN.md)打开；活动状态仍属于既有运行分支。精确恢复前读[分支规则](branch-lifecycle.zh-CN.md)。
