# Oscar 库存并发：PostgreSQL 实测

在 Dot 云端用同一条虚构商品库存，验证两个独立消费者真正争用同一条 PostgreSQL 记录时，实验适配器能否避免重复分配和超量分配。没有运行完整商城，也没有测试外部系统。

| 场景 | 独立只读连接在事务未提交时 | 解锁、提交、确认消息后 |
|---|---|---|
| 同一业务键，两条不同 Redis Stream 消息，各要 2 件 | 已分配 0；回执 0；待确认 2 | 已分配 2；回执 1；待确认 0。第二进程读到回执，不再分配 |
| 不同业务键抢同一库存，容量 12，已有分配 2，两条分别要 6 和 5 | 已分配 2；回执 1；待确认 2 | 已分配 8；回执 2；待确认 0。第二进程看到只有 4 件可用，不分配 |

两轮各有两个不同操作系统进程和数据库后端；第二后端实际被第一后端阻塞，独立连接以 `pg_blocking_pids`、`pg_stat_activity.wait_event_type=Lock` 及 `state=active` 确认，而不是从等待时间推断。测试让第一个事务在已建立行锁后暂停，再启动第二个 worker；这可重复地制造真正的重叠，不代表自然命中率。每轮结束，两条消息均在事务后确认，其中缺货只作为本实验的终态决定，不写分配回执。待确认数量不等于整个流的长度。

## 实现和边界

- 实际软件：Oscar 4.2.1（[官方库存方法](https://github.com/django-oscar/django-oscar/blob/d0a70850abf8e4229d4971aa7e8f4643326ec9f3/src/oscar/apps/partner/abstract_models.py#L191-L216)，实际文件 Git blob 与固定源码匹配）、Django 5.2.8、PostgreSQL 17.12、Redis 8.0.2 Streams、系统自带 Python 3.13.5 和 psycopg2 2.9.10。PostgreSQL 和 Redis 取自先前验签的 Debian 包，见 provenance 与可执行文件校验值。未安装系统包。
- 行锁 `select_for_update`、容量判断、回执表、确认消息和暂停信号由实验适配器负责；库存实体、库存方法、SQL 事务、Redis 消息行为来自真实组件。观察连接只读、独立于消费者。PostgreSQL 的事务模式是 Read Committed，fsync 和 synchronous_commit 已开启。
- 环境实际只有回环接口、无外部路由、普通 UID、有效 capability 为零；两个服务仅监听 127.0.0.1 临时端口。PostgreSQL Unix socket 普通启动被环境拒绝（EPERM）；成功执行禁用 Unix socket、使用已支持的回环 TCP，与 Redis 方式一致。PostgreSQL 使用临时 SCRAM 随机口令；未保留口令或路径。服务退出后实际验证了两个端口不可连接，临时目录已删除。没有改变平台权限或实施外部测试。
- 2/2 场景；4 个消费进程、4 条 Redis 消息。应用、进程和关闭退出码均为 0，stderr 为空；优化模式已确认拒绝执行（退出 1），耗时 6.200702 秒。无新增付费服务，平台额度实际消耗未知。
- 这不等于 Oscar 生产结账天然受相同保护，也不等于消息恰好投递一次。未测多库存行锁顺序、死锁/重试、PostgreSQL 崩溃恢复、真实数据库副本或业务端到端。先前 SQLite 崩溃恢复结果不能直接外推到 PostgreSQL。

## 复跑

使用已有已验证的 Oscar/Python wheel 与 Redis 提取目录，以及已验证的 PostgreSQL 17 Debian 普通用户提取目录；由系统 Python（已带 psycopg2）执行：

```sh
/usr/bin/python3 -B run_race.py PREPARED_OSCAR_REDIS_ROOT PREPARED_POSTGRES_BIN
```

`observed.json` 是实际执行结果，`run-exits.txt` 和 `observed.stderr` 补充退出证据。环境边界不正确时运行器直接停止。
