# 研发执行状态

状态名只描述证据：**运行中** = 已启动执行；**等待回传** = 已有任务身份但还没有终态证据；**已完成** = 验收且已回读固定 GitHub 证据；**待恢复** = 曾实际运行或有回传，但需恢复原件或接续；**实际阻塞** = 允许的恢复/替代路径已经查完，并明确恢复条件。计划和排队另列。

## 2026-11-29 · 接续检查

|任务|状态|证据与接续|
|---|---|---|
|Oscar 多库存行锁顺序、独立死锁重试|已完成|[实测](../../tracks/hackerone/oscar-multirow-defense/OSCAR-MULTIROW-RETRY.zh-CN.md)已回读。库存适配层与独立数据库死锁样本不能代表完整 checkout。|
|Oscar 上游结账业务流程|已完成|[固定上游验收与 SQL 证据](../../tracks/hackerone/oscar-checkout-defense/CHECKOUT.zh-CN.md)：3 个通过，12.51 秒；是测试事务内可见，不代表跨进程持久提交。|
|Oscar 结账提交后独立读取|已完成|[实测证据](../../tracks/hackerone/oscar-checkout-durable/DURABLE-Checkout.zh-CN.md)：写入进程提交并退出，独立只读进程核对订单、库存、篮子和回执，13.029 秒；未验证断电。|
|Oscar 原生结账故障回滚|已完成|[实际回滚与原篮子重试](../../tracks/hackerone/oscar-checkout-rollback/ROLLBACK.zh-CN.md)。数据库写入失败后订单、明细、库存分配均为零，原篮子可重试，重新提交后各一，15.971 秒。|
|Oscar 原生订单取消与释放库存|已完成|[独立数据库回查](../../tracks/hackerone/oscar-cancellation/CANCELLATION.zh-CN.md)：取消状态不释放库存，单独调用原生释放只影响目标订单，不影响相邻订单。Oscar 这一轮阶段收束，不重复现有覆盖。|
|Gitleaks 归档前脱敏验证|已完成|[离线脱敏验证](../../tracks/hackerone/gitleaks-practical/REPORT.zh-CN.md)：2 正例拦截，3 对照通过，真实秘密或历史不在范围；已纳入证据交接 Skill，不自动扫工作区或部署新任务。|
|Semgrep / Hypothesis / PHPStan 原始报告|实际阻塞：找不到可校验原件|历史任务有实测回传，工具报告没有核实到私有 GitHub，当前云工作区和临时目录搜索未命中。独立检查了已连接的唯一云环境、临时目录、旧基准目录与私有研究分支；只找到更早的 Bandit 记录。Library 精确文件检索未开放，备用搜索受限，不能根据无返回断言 Library 无文件。恢复条件是可访问的原始文件或获准的归档，且匹配已存摘要。没有重跑，也没有从回传摘要拼原件。此线不阻塞 Oscar。|

现有完成回传用于本轮直接衔接。没有完成证据时保留真实状态；如果本轮回传丢失，由现有每 60 分钟（Asia/Taipei）的监督兜底重读本页和项目队列，先查重，不把它当作研发启动闸门。当前不改正式分支、PR 或四项排程。普通日志纳入周报；有实质成果、无法恢复、停顿或需要用户决定时主动报告。

本阶段各可执行任务已达停止点，目前无在跑的子任务。旧工具回传原件仍阻塞；现有监督任务照常，恢复条件为找到可校验的原件，或出现一项有独立价值且符合授权的研究或证据工作。不要把监督状态写成正在研发。


接续规则：下一项获准且有价值的研究，在产出任务退出前按 [证据交接 v0.3](../../.agents/skills/evidence-handoff/SKILL.md) 移交脱敏原件与摘要清单。完成回传携带固定提交和清单路径；若执行已完但归档未核实，分别记为「执行完成／归档待确认」。本次只更新交接规则，不改变旧工具原件的阻塞状态，也未启动新实验。

## 2026-11-30 · 新阶段：原生 Checkout 并发

|任务|状态|下一步|
|---|---|---|
|Oscar 原生 Checkout 与 PostgreSQL 并发|实际阻塞|独立执行任务终止于平台安全检查；工作区未找到本轮可校验的运行回执或结果。现有 SQLite 原生流程和 PostgreSQL 库存适配器不代替它。共享库存、死锁、重投及退出后运行状态均未验；不重试受阻任务。|
|旧工具原件|实际阻塞，继续保留|仅在出现获准的新档案入口或原始载体时按已有摘要比对；不重跑旧题，不阻塞结账研究。|

只读核对发现：[原生 OrderCreator](https://github.com/django-oscar/django-oscar/blob/d0a70850abf8e4229d4971aa7e8f4643326ec9f3/src/oscar/apps/order/utils.py#L76-L137) 在订单事务内按库存 ID 更新库存；[Checkout 外层](https://github.com/django-oscar/django-oscar/blob/d0a70850abf8e4229d4971aa7e8f4643326ec9f3/src/oscar/apps/checkout/mixins.py#L90-L177) 随后才提交购物篮、处理成功事件。源码只证明这些边界，不能替代运行结果。接续限于独立有价值、平台允许的防御工作；不将原问题改写后重试。正式情报、PR #5 与四项监督排程不变。

## 2026-11-30 · Django 文件退役与中断恢复

**已完成。** [状态、实测和逐文件摘要](../../tracks/hackerone/django-file-retirement/REPORT.zh-CN.md)：12 个独立进程，5 次只读状态核对。删除后、提交回执前中断，恢复后只写一条回执，重复请求没有多建待办，邻居文件不变。实际使用 Django 5.2.8 的 FileSystemStorage 与 SQLite；8.933403 秒，不含准备和归档。尚未验证多 worker 同时认领、远端存储及实际下载控制。自有样本已达停止条件；仅明确接入需求时再扩展。旧工具原件和被拦截的 Oscar 任务状态未变。正式情报及其它排程不变。


## 2026-11-30 · 跨会话实证接续（11:10 台北时间）

既有监督从已保存检查点接续；以下为已跑完的批次，不是运行队列。

- [Alembic](../../tracks/hackerone/alembic-revision-transaction/REPORT.zh-CN.md)：DDL、数据与迁移账本可能分离；对照真实事务和正常恢复。已即时向用户回报。
- [Click](../../tracks/hackerone/click-option-provenance/REPORT.zh-CN.md)：6/6 配置来源对照，异常高优先级值不静默回落。已即时回报。
- [Symfony](../../tracks/hackerone/symfony-contextual-platform/REPORT.zh-CN.md)：用 Debian 签名包补足 XML 扩展，Composer 锁定平台检查退出 0；完整安装达到测试时限退出 124，真实容器和 PHPStan 尚未跑。
- [DRF](../../tracks/hackerone/drf-list-object-scope/REPORT.zh-CN.md)：5/5，列表范围和对象权限分别调用；受控身份不代表验证真实认证。
- [Pydantic Settings](../../tracks/hackerone/pydantic-typed-startup/REPORT.zh-CN.md)：5/5，记录嵌套默认差异和配置失败未到启动占位回调。

ASGI 官方规范已核对；继续项和条件待办见[滚动队列](rolling-defensive-queue.zh-CN.md)。正式情报与其他排程不受影响。


## 2026-11-30 · 11:40 监督接续

- [ASGI 生命周期](../../tracks/hackerone/asgi-lifespan-controls/REPORT.zh-CN.md)：3 个受控用例，协议消息之外实测关闭 5 条连接；部分启动失败未就绪，关停报错也完成其余已注册清理。未测试真实服务器接纳流量。
- [Django 双库提交回调](../../tracks/hackerone/django-oncommit-alias/REPORT.zh-CN.md)：3 个对照与新建只读连接回查。省略 alias 可能早于真实业务连接提交，另一连接回滚不会取消已经发生的工作库提交与回调；同连接回滚时回调为零。

原始证据与第二进程回执已归档；本轮常规受控结果纳入周报。下一项 HTTPX 的上游契约已核对，已知前置条件及证据见滚动队列。无量产运行或其他排程变更。


## 2026-11-30 · 12:10 监督接续

- [HTTPX 异步流](../../tracks/hackerone/httpx-stream-ownership/REPORT.zh-CN.md)：4 项本地内存传输对照，实测底层文件各关闭一次。由此进入[自有真传输](../../tracks/hackerone/httpx-uvicorn-uds/REPORT.zh-CN.md)，当前环境返回 EPERM；无就绪证据，未重试，也未换端口。已通知。
- [SQLite WAL 快照与恢复](../../tracks/hackerone/sqlite-backup-wal/REPORT.zh-CN.md)：4 次实际复制/恢复，5 个来源各独立回读；未提交内容不入第一份备份，后续提交及版本在第二份和恢复库一致。已随阻塞告知。
- [pip 离线完整性闸门](../../tracks/hackerone/pip-offline-hash-gate/REPORT.zh-CN.md)：匹配摘要落盘 30 文件，不匹配退出 1 且落盘 0。例行成果纳入周报。

没有后台进程正在运行。下一项是独立池归还和再借出，见[滚动队列](rolling-defensive-queue.zh-CN.md)。


## 2026-11-30 · 12:40 研发与分支治理并行

[SQLAlchemy 连接池](../../tracks/hackerone/sqlalchemy-pool-reset/REPORT.zh-CN.md)已实跑：同一物理连接借用四次，12 个池事件；未提交行归还时回滚，正式提交独立读回。已提交的连接专属临时表不能靠事务回滚消失，本地用显式清理验证。普通结果纳入周报。本提交是既有研发接续，不是分支归档或治理草稿的一部分。


## 2026-11-30 · 13:10 监督接续

[Jinja](../../tracks/hackerone/jinja-output-contract/REPORT.zh-CN.md) 四项输出对照通过；按 HTML、JSON 的各自消费者回读。 [SQLite 恢复门禁](../../tracks/hackerone/sqlite-restore-compatibility/REPORT.zh-CN.md) 五个对照，错误版本、表不符或无效库不覆盖目标；兼容快照实际恢复并读回。普通成果纳入周报。后续 Django 请求事务/延迟流与 SQLite 连接外键对照属不同待办。未改正式状态、排程或已批准但尚未到七天门槛的 #7。

## 2026-11-30 · 13:40 监督接续

[Django 延迟正文](../../tracks/hackerone/django-streaming-atomic-boundary/REPORT.zh-CN.md)：两条路径、十次事务观察，视图提交后才迭代正文，失败视图无残留。 [SQLite 外键](../../tracks/hackerone/sqlite-fk-enforcement/REPORT.zh-CN.md)：分别实测每连接开关、历史关系和新写入；修复后独立进程确认三条关系。本轮均为正常控制边界，不记为漏洞。继续 Django 多数据库迁移放置；只做新的实际控制验证。未修改正式运行和排程。

## 2026-11-30 · 14:10 监督接续

[两库迁移与物理落点](../../tracks/hackerone/django-migration-router-placement/REPORT.zh-CN.md)：两次原生 migrate 均报 OK 且有迁移记录，但业务表和正常测试行只在允许库，另起只读进程实查。属于框架预期行为，纳入周报。下一项核对父进程预初始化、子进程独立建池，不再次研究同一进程的归还回滚。四项排程和正式运行均未修改。

## 2026-11-30 · 14:40 监督接续

[SQLAlchemy 进程池归属](../../tracks/hackerone/sqlalchemy-worker-pool-ownership/REPORT.zh-CN.md)已实测：子进程替换自己的池并新建连接，父进程仍使用原连接；独立读者实查两条业务记录。属于预期隔离配置，未测网络数据库或异常退出。列入周报。下一项为 pytest 归档分类，Python 日志随后，保持四项既有排程。

## 2026-11-30 · 15:10 监督接续

[pytest 证据分类](../../tracks/hackerone/pytest-evidence-classification/REPORT.zh-CN.md)：3 次真实执行，4 项绿色控制只含 1 次普通通过；XML 聚合计 2 次（另一次是非严格 XPASS），严格 XPASS 为失败。原件终端、退出及 XML 都保存。只读核对当天正式 CISA 回执存在且版本匹配，未重采或给晚审计数。继续已排队日志交接，并转向跨模块业务链。没有新增排程或即时通知。

## 2026-11-30 · 15:40 监督接续

[Python 队列日志](../../tracks/hackerone/python-queue-file-handoff/REPORT.zh-CN.md)：两个真实生产进程，监听收 8 条，6 条应入档逐项匹配，2 条是配置过滤，0 非预期缺失/重复。未测异常终止，也不重复同类。已核当天 CISA 回执的状态沿用 15:10，不再次读取或重采。下一项是 Django ORM 提交到 Celery worker 的跨模块业务验证。

## 2026-11-30 · 16:10 监督接续

[Django → Celery 跨模块交接](../../tracks/hackerone/django-celery-commit-handoff/REPORT.zh-CN.md)：实际两个提交各投递一次，事务回滚无投递；不同数据库连接的 worker 和独立复核进程以同业务键确认两条订单及两条回执。是内存传输的不同线程，不是生产跨进程；正常控制证明，不是已证漏洞。下一项按第三方 Import Export 的独立参考作应用级运行与专业工具协作。CISA 已在 15:10 核验，不再旁查。

## 2026-11-30 · 16:40 监督接续

[Django Import Export](../../tracks/hackerone/django-import-export-confirmation/REPORT.zh-CN.md)：真实 BookAdmin 两步 CSV，预览 0、确认 2、含非法日期不新增。Bandit 扫描 3 文件 2046 LOC，两项同一标记点，固定依赖代码的输出语境复核后未确认漏洞。首次测试架错误一次恢复、原件保留。下一项仍用这个第三方应用，但换到不同的一步管理导入批量边界。CISA 只读当日已查，不重复。


## CISA 修复独立审查试点（2026-12-01）

- [原独立 Work 任务](https://chatgpt.com/c/6b0e58df-4af4-83ec-b409-bf5da9cb202a)，任务 ID `6b0e58df-4af4-83ec-b409-bf5da9cb202a`，执行 ID `01a2300b-3ae9-7073-ab16-b9ae86cc5952`，已入场并从原线程确认 inProgress、支持继续发消息。运行于 Dot 托管云端 Work，不是原生 Codex Cloud；两种独立环境均可按任务适配选择，适用下文的现有额度授权。固定输入 `d10e844b14bc716319f35345e2bf219a6e539497`。仅离线防御性审查，不重复正式采集。执行/归档/回传分别核验，阶段成果尽早保存。

- 独立 Work 终态实际回传；原证据已归档在 `docs/v3/supervision/cisa-offline-pilot/`。同一原线程下一个实际执行 ID `01a2300f-9798-7493-b899-2e91efe50f2b`，验证唯一重试所有者。

- 原 Work 接续实测完成，六项故障对照见 `docs/v3/supervision/cisa-offline-pilot/single-owner/`；实际生产调用方禁止叠加重试仍为接入门槛。


### 2026-12-01：CISA 正式接入门控

- [草稿 PR #8](https://github.com/dp0qb/ai-security-workstation/pull/8)，固定候选 [1daef8fe](https://github.com/dp0qb/ai-security-workstation/commit/1daef8fe1089a043eecc54a57aa8becf0082e59e)；正式版本不变。真实私有 GitHub 同日重叠创建 1 成功、1 GitHub 422；不是双云证明。新增入口及全量离线 39/39；独立 Agent 审查已归档。
- CISA 正式接入：等待受支持的认证、真正双云争抢及现行发布器验收，不重复已有 HTTPS 和监督演练。后续资源授权与任务启动见下方增量。


### 2026-12-01：资源授权与独立供应链研究

- 现有 Dot、Work、Codex Cloud 额度允许正常使用，不要求预查实时余额，也不常规汇报额度。平台实际提示耗尽、购买、充值或升级时才发资源通知；不新增付费承诺。
- [Python 锁文件依赖验收](https://chatgpt.com/c/6b0e74b3-8030-83ec-981b-e7edf67ea0a6) 已通过 Codex Cloud 保存环境实际启动并读到 inProgress。执行 ID `01a23077-f515-764a-b6f0-e200ba8792ab`，固定仓库输入 `10f4466b7797ce7952035c51424d30e3418384ff`。依赖标记、目标平台和具体 wheel 的准入结果仍待任务回传与验收。


### 2026-12-01：独立依赖研究完成 / PR #8 实验待启动

- [Python 锁文件研究](https://github.com/dp0qb/ai-security-workstation/blob/e5a4fa33d70570d253be70a7597d6596f0679044/tracks/hackerone/pylock-artifact-admission/REPORT.md) 的原始 Codex turn 回传 completed（365.888 秒）。远端研究分支和 13 个原件大小均回读，父侧独立核对清单和测试输出 SHA-256；二进制原件的内容哈希由产出任务核验。两个 CPython 3.12 目标选出同版本不同 wheel，Windows 额外一项条件依赖，实际 4 个原件字节与上游摘要一致。只针对锁子集，没有安装或执行 wheel。
- [PR #8 双 runner 工作流草稿](https://github.com/dp0qb/ai-security-workstation/blob/9a99f4b3e4404883fdcd74b21dbd4e2c75b8a8d8/docs/stability/pr8-native-ref-lab/README.zh-CN.md) 已在私有测试分支以惰性 `.example` 保存，实际 workflow runs = 0。一次实验已批准，等待 GitHub 防超额扣费确认；继续保持正式不变。


### 2026-12-01：简化 CISA 恢复接续

- 已取消从未启动的 Actions 实验，运行数 0；[停用记录](https://github.com/dp0qb/ai-security-workstation/commit/514627a806df243cbbdedff74784323fe3bcf891)。不再以原生认证、日期锁或 Rulesets 为门槛。以前的代码和证据留在固定归档。
- [CISA 隔离采集](https://chatgpt.com/c/6b0e791b-dd60-83ec-9f70-3911dd7ab0ab)：Codex Cloud 已终态回传，指定 HTTPS 和真实九步成功，1,810 条，恢复逐字节一致；原件持久归档待接手，正式未发布。
- [npm 来源研究](https://chatgpt.com/c/6b0e7908-c8f0-83ec-8255-4a17fa27d0ac)：Codex Cloud 已终态回传，固定锁 1,202 条记录；两份公开 tarball SHA-512 SRI 验证通过，四次负对照拒绝。原件移交请求已发出，不重跑。

- [简化 PR #8](https://github.com/dp0qb/ai-security-workstation/pull/8) 已提交部署审核（固定 f04075f0de1baffbef0fc29a5d2089973a6627d1）。[隔离发布验收](https://github.com/dp0qb/ai-security-workstation/blob/f04075f0de1baffbef0fc29a5d2089973a6627d1/docs/stability/kev-simple-publication-staging.json)实际只接受一个竞争写入；丢确认后读回三件，精确重复零写入。31 项离线回归通过。[HTTPS 原件](https://github.com/dp0qb/ai-security-workstation/tree/16d7c568fa8cc1df71112872456937fa8f00176e/docs/stability/kev-simplified-shadow)中四份已由父任务验证 SHA-256 和回读。正式状态与排程不变。


### 2026-12-01：PR #8 已合并并原位切换

- [合并提交](https://github.com/dp0qb/ai-security-workstation/commit/d33bd7ae2f11d10ea9aed4661bc4a79613f88d96) 的树与获准 PR #8 固定头完全一致；正式状态仍为 d5feae462fc6ff52e021954a81f73d751dbbe837。原有 08:00 自动化仅更新执行说明并回读核验：已验证的 Codex Cloud 采集和现有 GitHub 连接器发布。四个排程保持。
- 首轮是 2026-12-02 08:00 Asia/Taipei，须回读完整原件和正式三件套；现有 18:00 独立核验。此项是配置切换而非正式日更通过，也不更改既有七天验收。

- [npm 研究原件](https://github.com/dp0qb/ai-security-workstation/blob/a9475ba89a5bf45898993aee9934fe4ccb47fcf6/research/npm-lock-source-admission-20261201/REPORT.md)已逐份核对 3 份原件 SHA-256 并从固定 GitHub 提交回读，原生产者全量 ZIP 未由父侧物化。不重跑研究。

- [npm 捆绑依赖实测](https://github.com/dp0qb/ai-security-workstation/blob/e6b45e14bb2e2f8e4d67aef089c2c9c80590bbd1/research/npm-bundled-artifact-20261201/REPORT.md)；真实 Codex Cloud 终态，父归档 3,072,353 字节经产出任务验证 SRI；abbrev 三个文件与独立包字节相同但缺 README；另一个无独立摘要的成员实际随父包交付。父任务从固定提交重新验证三个文件的字节数与 SHA-256。不声称验证发布者身份。

## 2026-12-01 · 研发监督频率更正

平台已回读同一监督任务为启用、每 60 分钟（Asia/Taipei）。保存时的下一次为 23:10:25（UTC+8）；这是排程，不是已执行回执。其余三项排程及正式 CISA 不变。独立任务实际完成回传优先；小时监督只兜底，不增设、交错或重复演练。旧 30 分钟配置不符合[官方频率限制](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)，可能与历史漏执行相关，尚不能归因；历史 10:10、10:41 无实际执行证据，状态仍未知。通过正常研发观察回传、归档和异常接管。
