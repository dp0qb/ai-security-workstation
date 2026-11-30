# 跨模块防御研究滚动队列

近期完成：Django 请求事务与延迟响应、SQLite 单连接外键与存量一致性、Django 双库迁移物理表及业务行核对。[接续台账](research-continuity-status.zh-CN.md)。原生 Unix 套接字曾阻塞并已通知，不重试。

1. **待接续：SQLAlchemy 多进程连接池归属。** 参考[官方连接池文档](https://docs.sqlalchemy.org/en/20/core/pooling.html#using-connection-pools-with-multiprocessing-or-os-fork)，在真实本地 SQLite 和两个进程上，验证父进程预热后，子进程按文档建立自己的连接池，实现独立连接创建、借出及正常业务读回。仅测支持的安全初始化；不在继承句柄上执行 SQL，不启动网络服务。
2. **条件待办：Symfony 项目上下文。** 有完整可验证依赖后才验证原生 console、开发容器 XML 与实际 Doctrine 工厂；不重复失败下载或扩大插件权限。
3. **证据恢复。** 仅恢复能核验的旧工具原件。不重跑旧题，不推断原始输出。

没有背景研究进程运行；继续既有监督，不新增排程。
