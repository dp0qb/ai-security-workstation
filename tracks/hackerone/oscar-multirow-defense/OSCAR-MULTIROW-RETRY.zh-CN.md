# 多行库存并发与 PostgreSQL 整事务重试

两项独立的云端防御／可靠性实测。真实组件：Oscar 4.2.1、Django 5.2.8、PostgreSQL 17.12、Redis 8.0.2 Streams；使用既有验签 Debian 包、固定 wheel 和系统 Python 3.13.5 / psycopg2 2.9.10，不安装系统包。三个 provenance 文件列出来源、版本和哈希。

## 1. Oscar 库存：调用端对两条库存记录统一加锁顺序

队列两条独立消息的输入分别为 [1,2] 和 [2,1]；两个真实进程都由实验适配器排序，逐行执行 Django `select_for_update`，调用 Oscar 实际的 [StockRecord.allocate](https://github.com/django-oscar/django-oscar/blob/d0a70850abf8e4229d4971aa7e8f4643326ec9f3/src/oscar/apps/partner/abstract_models.py#L191-L216)。两个进程实际记录的顺序都是 [1,2]。PostgreSQL 确认后端 57 被 53 阻塞（`pg_blocking_pids`、Lock / active），不是按延迟猜测。在释放之前，独立只读连接看到每行分配 0、回执 0，Redis 有 2 条待确认。提交后两行各分配 2（容量各 12），每笔业务各 1 条回执，待确认为 0。排序、回执、消息确认由实验适配器提供；并非已经验收 Oscar 生产结账或上游锁顺序修复。

## 2. 独立的 PostgreSQL 冲突恢复：客户端收到 40P01 并整事务重试

两普通进程只更新两行虚构计数器，不调用 Oscar、不连接 Redis。它们各自持有一行写锁时，独立连接看到两行计数为 0、回执为空。接着真实数据库检测到循环等待：一个客户端第一次提交，另一个客户端收到 SQLSTATE 40P01；连接上下文回滚整个失败事务，包括先前的计数更新和回执插入。仅对该错误允许一次整事务重试，并采用固定行序。失败和成功事务 ID 分别为 751 与 752；另一个成功事务为 750。最终独立读取得到两行计数均为 2，且每个业务键恰有一条回执。Oscar 内容和 Redis 状态没有改变。没有为了触发错误而使用旧版 Oscar 或移除其保护。

## 证据和限制

两项检查通过，4 个独立 worker 均退出 0；runner、PostgreSQL 初始化与关闭、Redis 关闭均为 0，标准错误为空；优化模式拒绝执行（退出 1）。实测 6.312923 秒。普通 UID、有效特权 0、仅回环、无外部路由；临时 SCRAM 口令、两个回环监听和临时目录已清理。无新增付费服务，平台额度未知。未验证生产结账、队列恰好投递一次、数据库断电、其他错误码或高并发压力。未对外测试。

用已有固定依赖目录复跑：`/usr/bin/python3 -B run_race.py PREPARED_OSCAR_REDIS_ROOT PREPARED_POSTGRES_BIN`。`observed.json` 是实际测量，`run-exits.txt` 记录进程退出，`SHA256SUMS` 固定本目录内容。
