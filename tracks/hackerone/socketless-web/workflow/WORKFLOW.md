# 自有合成防御流程端到端验收 / End-to-end owned synthetic defensive workflow

本次实际运行了范围与批准门禁、固定证据与源码绑定、当前离线检查、双语交接、SQLite 备份和独立只读恢复。输入仅为私有实验数据。审批记录本身是本地演练数据，不代表用户或真实平台的外测批准。本次不发送 HTTP、不测试真实目标、不复现漏洞、不提交报告。

|真实执行路径 / Actual branch|结果 / Result|
|---|---|
|未批准、错误范围|2/2 在范围/批准门禁停止，内部分支代码 10；没有读取下游证据或启动评估器。|
|批准但证据缺失、内容变化|2/2 在证据门禁停止，内部分支代码 11；未产生实测判定或交接。|
|批准范围及正确证据|1/1 通过，内部分支代码 0；实际下游评估器只运行一次，退出 0。合成配置禁用审计，不符合实验策略，不能推断真实运行影响、漏洞或赏金。|
|证据复核|核对既有 C1 观测的类型、键、字节哈希和实际应用源码 SHA；未称本阶段重新执行 C1。核对 C2 评估器和使用的单一合成配置 SHA，再实跑当前离线检查。|
|恢复 / Restore|父进程使用 SQLite Backup API 生成副本，子进程以只读方式恢复，完整性检查通过、退出 0；事件、批准记录、双语 Markdown 与 JSON 的序列化字节完全一致。临时目录删除。|

[上一阶段 C1 固定证据](../encoding-observed.json) · [C2 合成配置](../review-fixtures/config/c03.json) · [本次运行数据](workflow-observed.json) · [审核事件账](workflow-ledger.json) · [双语交接](HANDOFF.md) · [机器交接](handoff.json) · [SHA-256](WORKFLOW-SHA256SUMS)。

Tools: Python 3.12.14, SQLite 3.53.1, hashlib SHA-256, and the pinned offline JSON evaluator. The workflow reports internal return codes separately from actual evaluator and restore process exits. Timing is recorded in the retained result. No added dependencies or paid services; precise billing unknown. The handoff is for internal defensive review, not submission. No external target, reproduced vulnerability, browser behavior, ASVS-wide coverage, bounty or commercial result was tested. No user action required to close the bounded experiment.

Run from a scratch checkout as the command updates outputs beside the script:
```sh
sha256sum -c WORKFLOW-SHA256SUMS
python3 -B accept-workflow.py > workflow-observed.json
```
