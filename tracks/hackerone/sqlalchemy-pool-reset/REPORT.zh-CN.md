# SQLAlchemy：连接归还后的回滚与会话状态是两件事

固定 SQLAlchemy 2.0.58、SQLite 3.53.1。使用自有临时数据库和单连接 QueuePool，无监听与外部服务。依据 [SQLAlchemy Reset on Return](https://docs.sqlalchemy.org/en/20/core/pooling.html#reset-on-return) 及[自定义 Reset](https://docs.sqlalchemy.org/en/20/core/pooling.html#custom-reset-on-return-schemes) 所述连接归还语义，核对普通事务、回滚和会话临时资源。

- 四次借用复用同一个物理连接。未提交期间，另开的只读连接看不到新行；归还时记录到事务已重置，重新借用及独立连接均无该行。
- 回滚没有删除之前已经提交的 SQLite 临时表及样例行。显式清理后重新借用未找到该表，正常提交项仍由独立连接读到。
- 这证明回滚与清理连接驻留状态的职责不同；不能从归还事件推导所有会话状态都被清除。本轮未测试 PostgreSQL、并发或真实租户之间的访问，不构成目标安全缺陷。
