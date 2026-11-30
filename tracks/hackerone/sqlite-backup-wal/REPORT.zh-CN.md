# SQLite WAL 备份：提交边界与实际恢复

固定实际 SQLite 3.53.1。按 [SQLite 在线备份 API](https://www.sqlite.org/backup.html) 与 [Python 3.12 sqlite3.backup](https://docs.python.org/3.12/library/sqlite3.html#sqlite3.Connection.backup) 从只读连接向独立目的库复制。一个虚构写入者以 WAL 模式持有未提交的事务时备份一次，提交后再备份一次。两份备份分别实际恢复到新库，再用独立只读连接核对逻辑状态。

- 未提交期间：原本一行、版本 1；尚未提交的新行和版本变更均未进入备份。
- 提交后：两行、版本 2；源库和该备份、实际恢复库完全一致。
- 四次备份/恢复 API 都明确返回 SQLITE_DONE 且剩余 0 页。各库 integrity_check 为 ok，外键检查为空。实验结束临时数据库全部清理。

不能从 API 结束或完整性检查推断恢复符不符合业务时点；需要独立验证数据与预期版本。本次明确以事务前后定序，没有测试复制期间有连续写入、断电、多数据库原子快照、实际恢复服务或性能。
