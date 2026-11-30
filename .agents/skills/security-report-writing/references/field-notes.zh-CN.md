# Report writing field notes

Version 1.0 · 2026-11-29. Reuses the existing report-engineering pack, evaluator and human confirmation gates; the 100-point editing rubric is a narrow internal exercise, not a new reporting template.

- [Official-policy delta](https://github.com/dp0qb/ai-security-workstation/blob/7ac3d54ed2f75d9479d13fe10ec49d2157e192ab/tracks/hackerone/report-engineering/OFFICIAL-SOURCES.zh-CN.md): severity default from 2026-09-21 plus opt-out and accepted-method differences.
- [Writing choices and public examples](https://github.com/dp0qb/ai-security-workstation/blob/7ac3d54ed2f75d9479d13fe10ec49d2157e192ab/tracks/hackerone/report-engineering/writing-practice/WRITING-NOTES.zh-CN.md): name exactly the exposed data, separate maintainer confirmation from reporter retest and unknown material.
- [Report practice and grading](https://github.com/dp0qb/ai-security-workstation/blob/7ac3d54ed2f75d9479d13fe10ec49d2157e192ab/tracks/hackerone/report-engineering/writing-practice/README.zh-CN.md): independent before/after scores and simulated clarification. Typical edits: distinguish the initial filter from the follow-on repair; name the application verifier rather than assigning behavior to storage; separately report a 200 denial page and the failed protected access.

## 1.1 · 2026-11-29：先理解，再评价文风

[匿名双语对照](https://github.com/dp0qb/ai-security-workstation/blob/7ac3d54ed2f75d9479d13fe10ec49d2157e192ab/tracks/hackerone/writing-reader-study/README.zh-CN.md)用相同公开事实，先问读者能否复述变化、必要条件、权限边界和未验证范围，再揭示底稿。简短稿可得高可读分，却漏掉预检的来源维度；术语齐全的稿可全答，却更费扫描。不要从一次样本的总分挑“默认赢家”；合并经过事实复核的优点。

[编辑例](https://github.com/dp0qb/ai-security-workstation/blob/7ac3d54ed2f75d9479d13fe10ec49d2157e192ab/tracks/hackerone/writing-reader-study/EDITED-EXAMPLE.md)：具体地写缓存会按来源分开保存，而不是重复“变体元数据”；标题和第一句回答“发生了什么”，接着补输入条件、四个预检维度和权限边界，来源另列。没有真人计时或长期结果。

## 1.2 · 2026-11-29：Neon 仅做英文编辑，独立 GPT 核实

这是实际英文报告的编辑步骤，不另开同类模型测试。每次新建 Temporary Chat，手动选择并确认界面显示 Neon。不读历史对话、账号记忆或其他个人内容，不修改 Google 全局记忆、个性化设置或订阅。若无法确认临时会话、模型、现有额度或材料许可，就跳过 Neon，研究与写作继续；不要改用普通聊天或其他模型冒充 Neon。

把事实表冻结在内部。只发送本任务明确获准交给第三方模型的最少事实，默认使用公开事实；不发送未获准的内部结果、未公开证据、账号资料、凭据或敏感信息。Temporary Chat 是会话选择，不替代外发审批。固定使用下面的英文提示词；每次只替换末尾的事实材料：

~~~text
You are an independent English-language technical editor. Write the entire output in English only, including headings and notes. Use only the approved facts below. Lead with what happened and why it matters. Make the evidence, prerequisites, tested scope, and material limits easy to find. Preserve technical distinctions and evidence identifiers exactly. Do not add or infer facts, impacts, severity, test results, or validation steps. If a material fact is missing, say that it was not established. Return only the edited report.

APPROVED FACTS
[Insert only the facts approved for this task.]
~~~

把英文编辑稿和内部事实表交给未参与该稿写作的 GPT 任务。先让它只读稿件复述结果、必要条件、证据与未知；再逐项对事实表，记录新增主张、遗漏条件、范围变化、术语或证据编号偏差。发现实质差异须纠正并复核；未通过时用已核实底稿。中文用户汇报由 Dot 撰写，先给结论，再给支撑结论的数字和必要限制。

有实际任务时才记本轮编辑前后差异、漏项和采用理由；保留原稿和审核结果以便追溯。1.1 的对照是方法来源，不能当作 1.2 流程检验或后续每次会话已执行的证明。
