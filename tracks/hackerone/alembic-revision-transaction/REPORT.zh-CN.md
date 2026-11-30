# SQLite 迁移中断：版本号、表结构与数据必须分别核对

接续同一研究的[成功对照](../alembic-batch-controls/REPORT.zh-CN.md)。使用 Alembic 1.17.2、SQLAlchemy 2.0.58、SQLite 3.53.1。创建两个独立的本地虚构数据库，实际调用 Alembic upgrade；第二个迁移先加字段再更新数据，随后用已知的测试异常停止。关闭写入连接后，用新的只读连接核对版本表、列、记录和完整性。最后对显式事务样本再执行一次正常迁移。

| 对照 | 版本表 | 表结构 | 实际行 |
|---|---|---|---|
| 传统驱动模式中断 | 仍是 base01 | 已保留新列 | 数据更新回滚 |
| 真实 SQL BEGIN 与 transactional_ddl 中断 | 仍是 base01 | 恢复旧结构 | 恢复旧数据 |
| 真实事务正常重跑 | 前进至 note02 | 新列存在 | 预期更新持久化 |

传统模式下驱动在 DDL 前后都报告未进入事务，DML 才开启事务。显式模式在 DDL 前已开启真实数据库事务。故障后不能只看 alembic_version 判定可直接重跑；升级流程应核对实际结构与关键数据。本轮只是 SQLite 指定模式的受控对照，不外推其他数据库、所有 SQLite DDL、硬退出或恢复生产数据。

独立参考：[SQLAlchemy SQLite 驱动事务文档](https://docs.sqlalchemy.org/en/20/dialects/sqlite.html#transactions-with-sqlite-and-the-sqlite3-driver)、[Alembic EnvironmentContext](https://alembic.sqlalchemy.org/en/latest/api/runtime.html#alembic.runtime.environment.EnvironmentContext.configure)。第二个进程核验原始回执；所有临时数据库已清理。未引入付费服务，平台额度未知。
