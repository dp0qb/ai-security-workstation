# 现场记录

版本 1.0 · 2026-11-29 · 合并应用控制和修补验证方法；保留既有专用会话/配置练习不复制。

- [真实 Juice Shop 应用](https://github.com/dp0qb/ai-security-workstation/blob/090a32946efd789ac71a13e0ae086228e689abdb/tracks/hackerone/juice-shop-integration/application/README.zh-CN.md)：同时保护作者写入和所有权更新，实际 HTTP 与 MarsDB 回读一致。首次关闭 SQLite 过早导致异步查询仍在进行，退出 1；修正清理流程，只有实际退出 0 的那次作为通过。
- [真实 WordPress 会话](https://github.com/dp0qb/ai-security-workstation/blob/a4acd044c8e814e5254285b35ff7e5c90fd23e2a/tracks/hackerone/wp-cli-defensive/local-defense/session/README.zh-CN.md)：角色、登录、撤销与会话条目不是一回事；200 也可以是拒绝登录页。查真实受保护页状态与会话记录，不以一个 HTTP 状态码代替。
- 依赖验收分层：镜像、包、编译产物只是准备；实际“构建成功、真实数据层、业务状态、清理均成功”四者须独立注明。

## 1.1 · 2026-11-29：业务事务与异步任务交接

- 先列不变量和观察点：原始业务记录与待办应当一起提交/回滚；提交后任务可能没发出；worker 的业务变更、唯一回执与清除待办应在一致的持久状态中留下可核验结果。消息取走、确认和业务成功分别记录。没有 outbox 或回执的应用，指出可以用哪条真实持久事实代替，以及缺了哪一层保障。
- 对同一业务键检查线程或进程是否真的重叠，标明故障发生在数据库提交、发布、消费/确认、业务写入的哪一侧。重投后用独立读连接核对已完成唯一性、应保留与应清空的记录；另报投递次数，不从业务幂等推导消息恰好一次。外部副作用需要该系统自己的回执或独立对账证据，不能从本地数据库推断。
- [已实测的 Django/Celery 案例](https://github.com/dp0qb/ai-security-workstation/blob/a2794ea66d37ce31067dd8d1ee063d5c5f110329/tracks/hackerone/transaction-handoff-defense/README.zh-CN.md)：发布失败保留待办，worker 回执写入失败时整个业务变更回滚，重投后只有一次业务结果。Kombu 文件传输的清理异常曾掩盖原始错误；固定回移官方修复后按真实错误链归因。本例没有证明多 worker、真实外部副作用或生产 broker 恢复。

## 1.2 · 2026-11-30：版本账本不能替代真实 DDL

迁移故障后用独立连接分别读版本标记、表结构和关键数据。另在迁移步骤内确认驱动层确实进入事务，而不只相信框架的逻辑事务对象。[Alembic / SQLite 固定对照](https://github.com/dp0qb/ai-security-workstation/blob/488aa7e0c51fd8ba4cfc79fb3bbe3873f7914211/tracks/hackerone/alembic-revision-transaction/REPORT.zh-CN.md)：传统模式异常后版本号不变但新列保留；真实 BEGIN 模式结构与数据一同回滚，正常重跑三者才一起前进。该对照不适用于所有数据库和 DDL。
