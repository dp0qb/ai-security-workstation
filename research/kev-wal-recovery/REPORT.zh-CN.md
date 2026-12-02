# 离线 KEV 批次的 WAL 恢复时点

基于 d6d6909a896f455b17987174b6b217eb740c1486。核对 Skill 索引、当前研究任务、已有 sqlite-backup-wal 与 sqlite-restore-compatibility 报告，以及 9f6d7d7 的业务回滚研究后，本次选择正常业务回执提交后、下一任务入队前的备份时点。

用仓库 kev_digest.py 和两个虚构夹具执行 enqueue --file 与 run。任务 1 导入 baseline，任务 2 入队后在临时源库启用 WAL，保持一个普通连接打开。任务 2 导入 comparison 后，在没有并发写入或显式检查点的窗口保存六张表的完整行，调用 sqlite3.Connection.backup 生成独立备份。随后任务 3 正常导入 baseline。关闭源连接后，从备份通过同一 API 恢复至另一空文件，关闭连接，再启动独立 Python 进程只读核验。

|观测对象|队列及回执|当前业务记录（CVE-2099-）|
|---|---|---|
|恢复库|1、2 都是 done，均有首次 imported 回执；游标 2|1001、1003|
|后续源库|1、2、3 均已完成；游标 3|1001、1002|
|同一静止窗口的主文件单独拷贝|1 完成，2 pending，仅 1 有回执|1001、1002|

恢复库中 queue、snapshots（含完整内容）、current、runs、live_release、sqlite_sequence 与备份时点逐行相等。第二份成功回执保存了与上一快照的关联，新增 1003、变更 1001、移除 1002。三个只读回查均返回 integrity_check=ok，外键检查无行。

**仅拷贝主文件不是受支持的恢复方式。** 此处仅作诊断对照，虽然完整性检查通过，仍遗漏已提交的任务 2 业务更新。

原始执行命令（在本报告目录）：`python3 study.py >raw.stdout 2>raw.stderr`，紧接着 `echo $? >run.exit`。raw.stdout 以 JSON 记录每个子进程的精确 argv、输出、错误及退出码，另含 SQLite/Python 版本、WAL 大小和核对结果。没有使用真实目录状态或外部数据源。未覆盖复制期间并发写入、同时检查点、实际服务切换或断电持久性；以独立进程的业务时点核对通过为停止条件。
