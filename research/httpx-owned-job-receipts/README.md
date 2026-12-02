# 自有离线任务的 HTTP 回执

运行 `python research/httpx-owned-job-receipts/regression.py`。使用已安装的 HTTPX，Python 断言须启用。父提交固定了自有工作站 CLI 和 tests/fixtures/baseline.json。每次创建并清理临时 SQLite 文件，两个任务共用同一份虚构输入。

新增的 WSGI 夹具通过子进程调用已有 enqueue、run、status；run 代表正常处理一步。已有 SQLite 回滚实验没有 HTTP 观察点。真实 HTTPX 在同进程调用 WSGI，无网络连接、监听或安装。每个 HTTP 响应均与另一条只读 SQLite 连接按任务号联查 queue、runs、snapshots 的结果比对。

五次请求见 raw.stdout。任务 1 和 2 都先受理。任务 1 已提交后，夹具将状态读取入口置于维护模式，用户看到 503 unknown；恢复查询后，任务 2 仍待处理，任务 1 才返回 200 及与持久记录一致的快照。这样操作者可以按原任务号复核，避免将受理、另一项任务的结果或暂不可查误报为完成。

范围止于新建的接口夹具、已有业务 CLI 和本地数据库。维护模式由夹具显式设置，未测服务故障恢复、SQL 锁、线程排空、浏览器或生产部署。无第三方应用验证或漏洞结论。一次运行产生两条队列记录和一个提交快照，费用未计量。五次响应和独立读取一致即停止；未来若出现实际产品 HTTP 入口，可用同一契约复核。
