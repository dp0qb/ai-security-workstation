# 长期维护、版本整合与治理待办

快照：2026-11-29，读取 21 个分支与 6 个 PR。链接固定在本次盘点的提交；依赖列区分工作依赖与已核实的直接父提交或 PR 基线，并非完整祖先图。本清单不是合并授权。

## 任务开始和结束

- 开始前先查 [技能索引](skills-index.zh-CN.md)，再查能力矩阵、对应固定证据与已验证程序。授权、输入、目标和停止条件不明时暂停相关操作。Dot、Work 与 Codex Cloud 的现有额度允许正常使用，不以实时余额可见为开工条件；平台实际提示额度耗尽、需额外购买、充值或升级时停止对应操作并通知。未经单独批准不新增付费服务。没有价值增量就进入监督维护。
- 完成后仅在经验解决重复问题、有可核查证据、可减少重工且不改变权限时更新 Skill；否则留在任务/证据记录。继续取消固定课程、考试和学习进度推送；遇实际问题用简明中文解释，专业人审仍保留。
- 每个环境分别登记：**文件存在、可读取、显式调用、自动发现、实际复用**，附固定提交、任务或命令证据。V3 首例在 Codex Cloud 前两项及显式调用、实际复用均有证据；自动发现未证实。Dot 记录其实际路径，不外推为自动发现。参见[验收](acceptance-result.zh-CN.md)。
- 研究需要时记录实际耗时、CPU/RSS 等可观测数据；不以共享余额推算单项费用，不常规逐次汇报额度或余额未知。
- 保留现有四项排程。独立 Work 或 Codex Cloud 的真实完成回传优先触发研发接续；现有研发监督每 60 分钟（Asia/Taipei）只作兜底，不新增或交错排程，不创建重复验收。历史漏执行可能与旧间隔不符合平台限制有关，尚无因果证据。保持云端与隔离防御边界。不得接触真实目标、自动提交、扩权、改用个人电脑或增加付费服务。

## 研发成果整合清单

|分支|用途与成熟度|依赖或基线|未来整合价值|
|---|---|---|---|
|[main](https://github.com/dp0qb/ai-security-workstation/tree/ec66bd11a1ac0c5c04b2f8735cf73b0a81cfd92e)|正式代码；PR #1–#4 已合并|生产基准|只读用于日常验收|
|[ops-state](https://github.com/dp0qb/ai-security-workstation/tree/39482a9dca59e4993da4eaf58c4d3125b169f3c1)|正式回执与 SQLite 恢复状态|依赖锁定正式代码；与 staging 共用演练祖先后分开|数据分支，永不当代码合并|
|[ops-lightweight-runner](https://github.com/dp0qb/ai-security-workstation/tree/80f5d777228ea8168846b3d0603414499e410601)|PR #5 草稿；轻量运行器、冲突和回执约束|目标 main；独立的 staging 写入证据和当前正式回执格式|七天后比较兼容性和实际开销，不直接切换|
|[ops-receipt-staging](https://github.com/dp0qb/ai-security-workstation/tree/32c0a203972b9fbbca8646a6b73bfbc699b2c742)|非生产回执演练；盘点时仅见交互式验收|PR #5 的隔离验证载体，不是生产状态|保留证据，不合并入正式状态、不计七天|
|[v3-workflow-skills](https://github.com/dp0qb/ai-security-workstation/tree/21c24339fb60df4dc494d8891ecee11e234a0785)|V3 规范、索引、evidence-handoff；新任务显式复用已验收，自动发现未知|以能力矩阵为基线，依赖私有固定证据和现有工具|七天后仅挑可审阅的最小文档/Skill 差异，避免带入整个研究历史|
|[research-capability-matrix](https://github.com/dp0qb/ai-security-workstation/tree/3f36cc5e12677d8945c6444edfa2e324373476d7)|能力矩阵；Docker 基础实测、有效限额未确认|引用端到端、报告工程及 Docker 固定证据|保留证据索引；不带入运行逻辑|
|[a2-a3-defensive-digest](https://github.com/dp0qb/ai-security-workstation/tree/a1ebd85f169e4fff51ac6ea2f3b19237e6419664)|KEV 比较和恢复；PR #1 已合并|main 已含正式基线|历史，不重复合并|
|[a4-live-defensive-pilot](https://github.com/dp0qb/ai-security-workstation/tree/a32171d64fc52aee9dd9605d565a124724378116)|公开源试跑和发布版本控制；PR #2 已合并|依赖 A2/A3|历史，不重复合并|
|[hackerone-governance-foundation](https://github.com/dp0qb/ai-security-workstation/tree/b61d725fb7ff42f171a724c84d53ca41e6731257)|离线虚构治理；PR #3 已合并|SQLite 合成状态，不证明真实审批|复用已合并部分，不扩权|
|[stability-commercial-validation](https://github.com/dp0qb/ai-security-workstation/tree/0a10d646aba14bba2646a2c53904cf988dd1cd42)|验收窗口和商业准备；PR #4 已合并|正式运行验收与商业验证分别管理|保留历史；商业转化暂停|
|[asvs-reference-review](https://github.com/dp0qb/ai-security-workstation/tree/f48b915fe9f5db6d441837d074a9d7495c038fc3)|静态头部独立基准 12/13|原始 ASVS 参考及自有合成夹具|固定证据引用，非运行依赖|
|[h1-defensive-e2e](https://github.com/dp0qb/ai-security-workstation/tree/c4503a7a7c1c669c0c654525bab46a8e9c439d02)|合成配置审查和离线工作流|建立在 main、治理 CLI 上|引用既有 Skill，不整支合并|
|[h1-isolated-web-defense](https://github.com/dp0qb/ai-security-workstation/tree/c877b3194e2166080658d3812e557dda0908d3ab)|自有隔离应用、日志和恢复基线|父头为 h1-defensive-e2e|保留研发基线，不触碰生产|
|[h1-socketless-web-app-defense](https://github.com/dp0qb/ai-security-workstation/tree/a1ff584a38312e9dc13b322650d4544d12e62768)|PR #6 草稿；真实开源应用的隔离 WSGI 观测|目标 h1-isolated-web-defense，不是 main|按需复用实验记录，不并入正式 KEV|
|[h1-keyed-log-bench](https://github.com/dp0qb/ai-security-workstation/tree/a2900c0b3a241c1eb818f896fc0ef57d97e041a5)|键关联与证据边界已有实测和合成对照|自有固定输入和离线对照|择证据及方法复用，不整体搬迁|
|[h1-rfc9110-evidence-review](https://github.com/dp0qb/ai-security-workstation/tree/a4968756bd0d5ebe5650b42d3d57ad51c2e27aeb)|HTTP 证据独立盲测 12/12|历史父头为 a8-internal-timed-pilot；执行依据为独立冻结样本|仅引用独立证据，不携带商业历史|
|[h1-report-engineering](https://github.com/dp0qb/ai-security-workstation/tree/fa79bb986e65da7f24165135a7cfb7d4aaa31e00)|报告分流/定级/引用合成 9/9|父头为 h1-keyed-log-bench；需既有审核规范|保留按需引用；不把模板变成生产依赖|
|[h1-defensive-e2e-acceptance](https://github.com/dp0qb/ai-security-workstation/tree/f14ac618babf818dd6114239ee290588d644a5d7)|隔离综合基准 12/13；固定证据冷恢复 3/3|采用既有报告工程和冻结观测|可引用成熟方法，不重跑或整支合并|
|[h1-standards-readiness](https://github.com/dp0qb/ai-security-workstation/tree/336912552d1ddd650eca0a037b02a125de2ce8a0)|标准对照与第三方日志限制|固定日志观测和恢复证据|仅补能力边界说明|
|[a8-blind-comparator-preflight](https://github.com/dp0qb/ai-security-workstation/tree/23c691b131902af43f1e4a23351d218adcd7b0bc)|修补决策包离线预检|固定样本和免费基线|暂停商业转化；不纳入正式运行|
|[a8-internal-timed-pilot](https://github.com/dp0qb/ai-security-workstation/tree/8322583ba6d68f1c07568bd44ed256f2b2362b4c)|内部真人计时样品，待用户有空|父头为 a8-blind-comparator-preflight|独立人工待办，无真实需求或收入证据，不阻塞|

## 治理待办（只登记，不变更设置）

|待办|已有证据与缺口|未来验收条件|
|---|---|---|
|G1 正式分支保护|main、ops-state 列表字段 `protected=false`；详细保护和规则集读取 403。无法证明有服务端强制约束，不把 403 解读为全部设置关闭|获授权后用支持的只读视图确认策略生效范围、被排除身份及最小写权限；不对生产做拒写试验，不改变私密性或付费|
|G2 程序化授权|合成治理 CLI 与人工条目对离线流程有效，不能证明真实授权、防越权或全入口拒写|独立研发中验证过期、范围/目的地不符、无审批和意外写入均默认拒绝；不授新权限，不触生产|
|G3 审批记录完整性|独立评分与哈希可核查；未验证所有路径上的审批主体、有效期、授权范围和修订可追溯|在去标识样本中核对审批来源、时间、范围、绑定版本、撤销/失效、写前校验、回执与责任人；缺项拒绝，人工签核不能由 AI 替代|

**整合门槛**：七天正式运行验收有独立结论后，才比较 PR #5、V3 项目规范和成熟 Skills。先做差异、依赖、兼容性、回滚、并发与权限审查，再提出最小方案供批准；未获批准不合并、不切换正式运行版本、不修改 G1–G3 所涉及的权限或排程。独立 staging 回执和 V3 证据均不计入七天。
