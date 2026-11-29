# V3 技能与程序索引（研发分支）

盘点日期：2026-11-29。依据为私有仓库 **20** 个分支的非截断固定 Git 树。未发现根/子目录 AGENTS.md；已有 3 个去重的 SKILL.md，未发现相同角色需拆成多个 Skill 的证据。以下 GitHub 链接均固定到提交。不得将本索引当成运行许可。

|技能／路径|用途、独立证据与适用环境|处置|
|---|---|---|
|[defensive-kev-digest](https://github.com/dp0qb/ai-security-workstation/blob/ec66bd11a1ac0c5c04b2f8735cf73b0a81cfd92e/.agents/skills/defensive-kev-digest/SKILL.md)|公开 KEV Python/SQLite；有既有跨任务和正式回执。原 Skill 部分指令仅适用于固定夹具，不替代 08:00 正式链路。|不改；新任务不调用正式状态写入。|
|[offline-config-review](https://github.com/dp0qb/ai-security-workstation/blob/a1ff584a38312e9dc13b322650d4544d12e62768/.agents/skills/offline-config-review/SKILL.md)|研发分支已有合成配置、模拟授权及离线报告。它依赖同分支额外命令；矩阵分支不能直接运行。|保留原分支；不复制 Skill 或移植程序。|
|[isolated-defense-evidence](https://github.com/dp0qb/ai-security-workstation/blob/f14ac618babf818dd6114239ee290588d644a5d7/tracks/hackerone/defensive-e2e/skill/SKILL.md)|已有实际隔离观测、盲评和人工交接；位于案例目录，不在项目 Skill 自动扫描路径。|保留案例和冻结分数，索引明确按需读取。|
|[evidence-handoff](../../.agents/skills/evidence-handoff/SKILL.md)|本轮只做证据找回、完整性核验、状态恢复与交接。首轮本地只读成功不等于安装或自动发现。|合并 evidence-recovery 与 session-handoff；不复制独立审核/报告流程。|

## 复用而非重建

- 范围、有效期、审批及状态：复用 [governance.py](https://github.com/dp0qb/ai-security-workstation/blob/ec66bd11a1ac0c5c04b2f8735cf73b0a81cfd92e/tracks/hackerone/governance.py) 的合成机制；不将其当真实授权系统。源码的合成队列和账本不证明真实资产、严重度、提交或收入。
- 证据审核、分流、独立评分和人工交接：[既有报告工程](https://github.com/dp0qb/ai-security-workstation/blob/fa79bb986e65da7f24165135a7cfb7d4aaa31e00/tracks/hackerone/report-engineering/README.zh-CN.md)。不新增报告模板和评分器。
- 工具、原始证据与平台限制：[统一能力矩阵](https://github.com/dp0qb/ai-security-workstation/blob/3f36cc5e12677d8945c6444edfa2e324373476d7/tracks/hackerone/capabilities/能力矩阵.zh-CN.md)。Docker 两份原始日志已独立恢复并交付，逐容器限额仍未验证。
- 研究流程不再被旧版[教学队列](https://github.com/dp0qb/ai-security-workstation/blob/ec66bd11a1ac0c5c04b2f8735cf73b0a81cfd92e/tracks/hackerone/队列.md)中的逐项学习条件阻塞。学习从实际案例按需展开，不代表实战资格。实验资料仍保留。
- [官方 Codex Skills](https://learn.chatgpt.com/docs/build-skills)、[AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)、[云环境](https://learn.chatgpt.com/docs/environments/cloud-environments)和 [Dot 云任务](https://learn.chatgpt.com/docs/dots/tasks-and-memory)于 2026-11-29 查阅。Codex 的仓库发现应在正确工作目录实证；Dot 可从固定版本明确读取和调用，尚无证据表明根线程会自动安装或发现仓库 Skill。区分文件存在、可读、元数据发现、完整加载、实际使用五件事。

## 只登记真实缺口

|差距|现有控制与剩余限制|本轮处置|
|---|---|---|
|任务入口散落，证据可能滞留临时环境|过去已冷恢复成功，但未形成通用仓库入口；部分历史资料仅在研究分支|新增一个可复用 Skill、一个索引与一份限定验收记录；不再专门重复旧实验|
|外部内容可混入指令，权限与研发分支混用风险|已有托管权限、隔离、正式锁和 SQLite 事务；未验证所有入口都能强制约束|根规范记录默认拒绝、证据不授权、写入边界；不声称 Markdown 可强制|
|资源预算、重试、并发和回退|已有 KEV 读取上限、超时、失败恢复、验收中；PR #5 是隔离候选，不是正式 runner|不改现有脚本、数据或排程；七天验收照旧|
|供应链和 Skill 完整性|固定 SHA 可核验内容，无法单凭内容哈希证明发布者；仓库没有独立 Skill 签名或全入口策略审计证据|固定版本，审变更；不引入依赖或开启新容器|
|发现、证据、授权、影响、评级、人审、提交、收入|合成工具覆盖部分状态；未发现横贯所有八维的真实工作台、签核或收入证据|保持多维记录，待实际获准需求时再评估；不迁移数据库|
|跨表面 Skills 实际加载|Dot 云只读明确调用可验证；新 Codex 任务启动后的自动发现不可由文件路径证明|新任务限一次、单一历史案例；记录发现、读取或显式回退，不将缺证据包装成通过|

## 在使用的研发分支增加

- [user-runtime-management](../../.agents/skills/user-runtime-management/SKILL.md)：普通用户、发行版信任链、最小工具与独立前缀恢复。Dot 显式读取及手工流程复用已观察；新的 Skill 自动发现与无缓存新 VM 恢复未验证。不改正式分支的索引。

## 2026-11-29 研究能力整合 · 1.0

复读 V3 索引和当前研发分支实际内容：另有 [WP-CLI 既有基线](../../.agents/skills/wp-cli-offline-baseline/SKILL.md)、[自有会话生命周期](../../.agents/skills/owned-app-session-lifecycle/SKILL.md)；原隔离 E2E Skill 保留。KEV、配置练习、运行时、会话及证据交接均原样复用。新增范围：

|缺口|路由|保留边界|
|---|---|---|
|源码、短语句、跨文件因果及厂商历史修复|[defensive-source-review](../../.agents/skills/defensive-source-review/SKILL.md)|不替代授权或运行事实|
|自有应用业务控制、防御补丁与真实组件对照|[defensive-patch-verification](../../.agents/skills/defensive-patch-verification/SKILL.md)|既有会话专项和运行时仍单独按需加载|
|独立选题、冻结评分与错误分析|[independent-defense-benchmark](../../.agents/skills/independent-defense-benchmark/SKILL.md)|已有 E2E 证据与报告工程仍作为例子与交接|

统一入口和有增量才更新的规则见 [研发闭环](research-workflow.zh-CN.md)。此索引属于研发分支；不合并生产分支或改排程。
