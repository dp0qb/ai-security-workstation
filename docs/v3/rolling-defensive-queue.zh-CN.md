# 跨模块防御研究滚动队列

近期完成：Django 请求事务与延迟响应、SQLite 单连接外键与存量一致性、Django 双库迁移物理表及业务行核对。[接续台账](research-continuity-status.zh-CN.md)。原生 Unix 套接字曾阻塞并已通知，不重试。

1. **待接续：SQLAlchemy 多进程连接池归属。** 参考[官方连接池文档](https://docs.sqlalchemy.org/en/20/core/pooling.html#using-connection-pools-with-multiprocessing-or-os-fork)，在真实本地 SQLite 和两个进程上，验证父进程预热后，子进程按文档建立自己的连接池，实现独立连接创建、借出及正常业务读回。仅测支持的安全初始化；不在继承句柄上执行 SQL，不启动网络服务。
2. **待接续：pytest 证据分类。** 固定 pytest 8.4.2，按[上游对照](https://github.com/pytest-dev/pytest/blob/8.4.2/testing/test_junitxml.py#L179-L232)独立比较普通通过、预期失败、跳过、宽松与严格的意外通过：分别保留终端逐项结果、真实退出码和 JUnit XML。归档判读不能只引用总通过数。
3. **待接续：Python 队列日志交接。** 以 [CPython 上游测试](https://github.com/python/cpython/blob/v3.12.14/Lib/test/test_logging.py#L4053-L4104)为参考，两个自有生产者正常结束后停止监听并关闭文件，另起读者核对精确 ID 和各生产者内部顺序；区分按级别拒绝与丢失，不声称异常退出或落盘耐久性。
4. **条件待办：Symfony 项目上下文。** 有完整可验证依赖后才验证原生 console、开发容器 XML 与实际 Doctrine 工厂；不重复失败下载或扩大插件权限。
5. **证据恢复。** 仅恢复能核验的旧工具原件。不重跑旧题，不推断原始输出。

没有背景研究进程运行；继续既有监督，不新增排程。
