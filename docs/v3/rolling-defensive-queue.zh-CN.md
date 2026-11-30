# 跨模块防御研究滚动队列

近期完成：Django Import Export 管理预览/确认和 Bandit 上下文复核、Django–Celery 提交到 worker 的实测交接、两真实生产进程的日志文件交接、pytest 终端/退出/JUnit 证据比对、SQLAlchemy 子进程独立池归属（父进程保留原池）、Django 请求事务与延迟响应、SQLite 单连接外键与存量一致性、Django 双库迁移物理表及业务行核对。[接续台账](research-continuity-status.zh-CN.md)。原生 Unix 套接字曾阻塞并已通知，不重试。

1. **待接续：同一真实应用的一步批量导入控制。** 固定 Django Import Export 4.3.14，走 [admin 启用事务回滚的不同分支](https://github.com/django-import-export/django-import-export/blob/7422d0e388332adcdd965993d42621d742677f84/import_export/admin.py#L455-L485)，从自有 CSV 的允许和拒绝对照核验整批业务行；不重复已完成的两步预览。如果已测的 URL 或调用行为没有新差异，则结束此应用，不扩展简单样本。
2. **条件待办：Symfony 项目上下文。** 有完整可验证依赖后才验证原生 console、开发容器 XML 与实际 Doctrine 工厂；不重复失败下载或扩大插件权限。
3. **证据恢复。** 仅恢复能核验的旧工具原件。不重跑旧题，不推断原始输出。

没有背景研究进程运行；继续既有监督，不新增排程。
