# 真实业务组件跨进程事务与重投验收：Oscar + Redis Streams

本轮不是自行编写业务计算规则。使用第三方开源电商 **Django Oscar 4.2.1** 固定提交 `d0a70850abf8e4229d4971aa7e8f4643326ec9f3` 的真实 ProductClass、Product、Partner 和 StockRecord 模型，以及真实库存保留方法 [StockRecord.allocate](https://github.com/django-oscar/django-oscar/blob/d0a70850abf8e4229d4971aa7e8f4643326ec9f3/src/oscar/apps/partner/abstract_models.py#L191-L216)。模型源码与上游 Git blob `e9f8955221b129b5d925a2ac2d51baf59541861f` 匹配。Oscar 的方法执行原生 ORM 更新；本地代码只负责最小模型注册、合成初始数据、Django 事务边界、队列接线和事务内业务键收据。

数据库是文件持久化 SQLite（WAL），消息系统是真 Redis 8.0.2 Streams（独立进程，仅 127.0.0.1，AOF 且 appendfsync=always），不是把 Python 列表称为队列。发布、领取、待确认、回收与确认均由 Redis 实现，见 [Redis Streams](https://redis.io/docs/latest/develop/data-types/streams/) / [XAUTOCLAIM](https://redis.io/docs/latest/commands/xautoclaim/)。测试本地崩溃点用 `os._exit`，未启动任何真实店铺服务器、真实订单、结账、支付、库存系统或外部目标。

|步骤|实际进程与消息|独立只读 SQLite 连接回查（已分配/收据）|
|---|---|---|
|合成起点|实体真实，现有库存 12|0/0，完整性 ok|
|提交前故障|worker 在事务内实际看到已分配 2，插入收据后在提交前退出 81；Redis 待确认 1|0/0，未提交修改全部回滚|
|Redis 停止与恢复|优雅停止退出 0，AOF 文件存在，同一未确认待办在新 Redis 进程恢复后仍为 1|业务库未重置|
|恢复第一个 worker|XAUTOCLAIM 取回同一 stream ID，库存分配与收据提交，XACK=1，待确认清零|2/1|
|提交后、确认前故障|另一 worker 提交后退出 82；Redis 待确认 1|5/2，修改和收据都已持久化|
|同条消息重新领取|同一 stream ID 被重新投递，已存在业务收据，因此不执行 Oscar 分配，XACK=1|保持 5/2|
|重复发布|另一个 stream ID 指向旧业务键，同样跳过并确认|保持 5/2|
|无关正常新任务|真实 Oscar 分配新的一单位并确认，无剩余 pending|6/3，现有库存 12，可用 6|

实际：4 条独立发布的 stream 记录，6 个独立 worker 进程，进程退出按场景为 81、0、82、0、0、0；两次 Redis 关停均 0。观察了两种重复投递或重复发布，不宣称队列 **exactly-once**。只有在该测试的单文件数据库、业务收据与分配共用同一事务、同一可信逻辑任务标识这些前提下，观察到副作用没有重复。未启动同时竞争的 worker、未模拟 broker 非正常断电或跨主机丢盘、未测 PostgreSQL 和 Redis 集群、跨系统事务、完整 Oscar Checkout 或 Order/Line 生命周期。未针对任何已知漏洞运行基线。

来源与工具：Python 3.12.14、Django 5.2.8、Oscar 4.2.1、SQLite 3.53.1；[官方 PyPI wheel 和缓存复验摘要](wheel-provenance.json)，固定的 8 个 Python 制品只在私人目录解包，无依赖安装。Pillow 是现有运行时；未运行图像功能。Redis 8.0.2 从 Debian 已签名 trixie 的 redis-server/redis-tools 5:8.0.2-3+deb13u3 与 liblzf1 3.6-4+b3 临时提取，复核 InRelease、索引和包 SHA-256，见 [Redis 制品来源](redis-provenance.json)。没有以根权限运行，也没有修改系统包或执行 maintainer hooks。运行时普通 UID、零有效权限、只有 lo、无外部路由；获取制品只访问经批准的 Debian/PyPI 官方归档。实测 6.474221 秒，不含制品获取；无 stderr，监听关闭、数据库和消息运行临时区清理，无新增付费服务，精确账单未知。无需用户参与。

[逐阶段实际数据及临时清理](observed.json) · [退出码](run-exits.txt) · [运行器](run.py) · [真实模型配置](app_setup.py) · [事务 worker](worker.py) · [薄 Redis 桥](broker.py) · [校验清单](SHA256SUMS)。准备脚本 acquire_redis.py 使用批准、有效且与签名匹配的缓存 Debian 元数据，prepare_wheels.py 使用固定官方 Wheel 及已有缓存；需要 0700 临时根中的 redis、wheels、vendor 子目录。断网执行 `python3 -B run.py <verified-private-prepared-root>`，匹配固定 Redis 二进制与 Oscar 源码后才启动。不要把临时运行环境或应用入口扩大为生产模拟。

依照 [防御修补 Skill 固定修订](https://github.com/dp0qb/ai-security-workstation/blob/c7916692f1dcd1c6693fd0dec42435b3334a1637/.agents/skills/defensive-patch-verification/SKILL.md) 分离真正业务事务、投递、持久回执和独立状态；复用原有运行时、来源审阅与证据交接，不创建重复 Skill。
