# 跨模块防御研究滚动队列

近期完成：pytest 终端/退出/JUnit 证据比对、SQLAlchemy 子进程独立池归属（父进程保留原池）、Django 请求事务与延迟响应、SQLite 单连接外键与存量一致性、Django 双库迁移物理表及业务行核对。[接续台账](research-continuity-status.zh-CN.md)。原生 Unix 套接字曾阻塞并已通知，不重试。

1. **待接续：Python 队列日志交接。** 以 [CPython 上游测试](https://github.com/python/cpython/blob/v3.12.14/Lib/test/test_logging.py#L4053-L4104)为参考，两个自有生产者正常结束后停止监听并关闭文件，另起读者核对精确 ID 和各生产者内部顺序；区分按级别拒绝与丢失，不声称异常退出或落盘耐久性。
2. **跨模块候选：Django 与 Celery 提交后投递。** 先固定 Celery 的 DjangoTask 实现和官方参考；如与既有单组件案例不重叠，验证自有临时库从 ORM 提交/回滚到实际本地 worker 和业务回执的完整链。该研究是防御可靠性，不接入生产服务。
3. **条件待办：Symfony 项目上下文。** 有完整可验证依赖后才验证原生 console、开发容器 XML 与实际 Doctrine 工厂；不重复失败下载或扩大插件权限。
4. **证据恢复。** 仅恢复能核验的旧工具原件。不重跑旧题，不推断原始输出。

没有背景研究进程运行；继续既有监督，不新增排程。
