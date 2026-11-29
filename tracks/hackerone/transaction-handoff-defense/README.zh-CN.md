# 提交后的任务发送可能失败：用数据库待办恢复业务状态

Celery 的 `apply_async_on_commit()` 解决“任务早于数据库提交”，不保证“提交后一定派发”。本轮在自己的文档发布应用中，把发布记录和待办放进同一事务，由真正的 Celery worker 更新记录、落唯一回执、删除待办。worker 按原状态有条件更新，重复任务可以执行而不会重复发布。同一个原则适用于审批、权益发放等数据库内变更；外部动作另需外部幂等和对账协议。

## 公开修复与因果链

- [Celery #8491](https://github.com/celery/celery/pull/8491) 引入 DjangoTask；[固定版本实现第 19–21 行](https://github.com/celery/celery/blob/v5.6.2/celery/contrib/django/task.py#L19-L21) 用 Django 回调延迟 broker 写入。[Django 5.2 的回调契约](https://docs.djangoproject.com/en/5.2/topics/db/transactions/#performing-actions-after-commit) 说明外层回滚/保存点回滚会丢弃回调，而回调失败不会撤销已提交事务。
- Kombu 5.6.2 的 [filesystem.Channel._put](https://github.com/celery/kombu/blob/v5.6.2/kombu/transport/filesystem.py#L208-L223) 在文件未打开时也执行 `unlock(f)`，将底层异常遮成 `UnboundLocalError`。本次在自有环境模拟本地文件系统故障时出现了这条错误链。独立依据是 [Kombu 公开修复 #2683](https://github.com/celery/kombu/commit/e66220cd06fa2330bf7087a5ddb4d819be11669e)，其中还包含针对传输的上游测试。只回移本研究用到的 `_put` 修复：文件句柄初始化，打开后才释放，并保留原始异常链。其他上游变更和测试未包含；未提交上游，新发现不作安全漏洞归类。
- 防御入口：`request_publication` 先用 Django 读取身份并限制工作人员；`schedule` 事务内保存业务和待办；`publish` 在另一个进程中以单事务完成状态、回执与清理；`recover` 读取待办重投。回复 202 表示已受理，不表示任务已执行。

## 环境与边界

Dot 自身云 Linux，Python 3.12.14，固定 Django 5.2.8、Celery 5.6.2、Kombu 5.6.2（仅回移单个函数）及 SQLite。从官方 PyPI 获取 19 个 wheel，共 10,403,012 字节，每个比对发布元数据 SHA-256 和长度；离线安装、pip check 通过。真实 Django URL、认证/会话中间件、ORM、独立 SQLite 读取连接、Kombu 文件队列与独立 Celery worker 进程。HTTP 用 Django 进程内测试客户端，应用业务模型是自有夹具，不是 Celery 自带业务应用；没有真实用户、外部 broker、HTTP 监听、外部通知或生产修改。零新增付费服务；精确额度未知。

只验证本地 SQLite 和单 worker，未测并发领取、外部副作用、队列设施崩溃确认和 PostgreSQL 锁行为。恢复扫描由测试显式调用，不是自动重试服务。固定版本只用于回归，不作为部署版本推荐。

## 重跑与接续

创建独立 venv，使用 [下载脚本](fetch_wheels.py) 和固定 [哈希锁](requirements.lock)；`pip install --no-index --find-links wheels --require-hashes -r requirements.lock`。先校验安装包中的 transport 文件匹配 [回移记录](backport-provenance.json) 的原始哈希，再以虚拟环境的 site-packages 目录应用 [固定补丁](kombu-put-backport.patch)，检查补丁后哈希。用该 venv 的 `python -B regression.py` 执行；应得到 [实测结果](observed.txt) 和 [退出记录](exits.txt)。

使用截至 f985403e20529dd9ee052902d235f63b852859e2 的统一索引，实际采用 defensive-source-review 的精确因果链、defensive-patch-verification 的真实组件和失败对照、evidence-handoff 的固定证据。写作以归档结果为准；无材料发送给 Neon。迁移时把业务事实、投递、工作完成和回执分别观察；在最关键的两个提交点前后比较持久状态。此处达到阶段停止条件后，不追加同质用例。下一步只在能增加证据时改用真实业务应用与生产级 broker，验证并发领取、进程异常退出和重投对外部副作用的影响。
