---
name: defensive-patch-verification
description: Verify a defensive patch on an owned isolated application with ordinary business and denial controls, choosing between component and genuine application tests.
---


# 自有应用的防御控制与修补回归

输入：获准的自有隔离副本、来源固定的修补件、业务允许／拒绝矩阵、最少依赖、预期状态和清理条件。复用现有 [运行时管理](https://github.com/dp0qb/ai-security-workstation/blob/7ac3d54ed2f75d9479d13fe10ec49d2157e192ab/.agents/skills/user-runtime-management/SKILL.md)，会话专案使用 [会话生命周期](https://github.com/dp0qb/ai-security-workstation/blob/7ac3d54ed2f75d9479d13fe10ec49d2157e192ab/.agents/skills/owned-app-session-lifecycle/SKILL.md)。

1. 追踪可信身份、记录创建、变更授权与实际存储；读取的数据如果可由别的流程无约束地写入，检查整个防御边界，而非只改读取或更新处。
2. 把明确修复和普通业务检查接到与结论匹配的一层。只运行受控环境的修补版；用正常允许及策略拒绝、真实状态读回和未受影响对照。依赖替身、真实组件、全应用和浏览器分别列出，不互相代替。
3. 保存固定补丁、执行版本、输入契约、最小重跑入口、状态码和存储事实、清理结果。业务通过但进程非零不得算通过；不要保存凭据或原始敏感响应。
4. 验收：防御生效且合法业务保持；所用身份和存储证据可追；临时服务、数据和依赖边界可核对。未批准的外部目标和漏洞复现不属于此流程。

涉及异步工作时，分别验证业务事务、可恢复待办、实际投递、最终业务状态与持久回执；`202`、任务 ID 或 worker 日志都不等于完成。用独立连接读回关键状态，重复投递按同一业务键核对副作用，而非按任务次数判断。按 [事务交接检查](references/field-notes.zh-CN.md) 选择必要的故障边界。

[版本、实测与失败记录](references/field-notes.zh-CN.md)。
