# 跨模块防御研究滚动队列

近期完成：pytest 终端/退出/JUnit 证据比对、SQLAlchemy 子进程独立池归属（父进程保留原池）、Django 请求事务与延迟响应、SQLite 单连接外键与存量一致性、Django 双库迁移物理表及业务行核对。[接续台账](research-continuity-status.zh-CN.md)。原生 Unix 套接字曾阻塞并已通知，不重试。

1. **待接续：Python 队列日志交接。** 以 [CPython 上游测试](https://github.com/python/cpython/blob/v3.12.14/Lib/test/test_logging.py#L4053-L4104)为参考，两个自有生产者正常结束后停止监听并关闭文件，另起读者核对精确 ID 和各生产者内部顺序；区分按级别拒绝与丢失，不声称异常退出或落盘耐久性。
2. **待接续：Django 与 Celery 提交后投递。** [Celery 5.5.3 DjangoTask](https://docs.celeryq.dev/en/v5.5.3/_modules/celery/contrib/django/task.html) 的帮助方法未指定连接别名，[Django 5.2.8](https://github.com/django/django/blob/5.2.8/django/db/transaction.py#L16-L25) 缺省用 default。实际对照 default 提交、明确的业务别名提交和该别名回滚，按同一虚构业务键分别验收投递、独立连接的 worker 读回和结果。进程内内存队列不证明跨进程/真实 broker，也不证明 DB 与投递的原子性。
3. **待接续：Django Import Export 导入验收。** 固定 4.3.14 [admin 入口](https://github.com/django-import-export/django-import-export/blob/4.3.14/import_export/admin.py#L399-L489)与 [resource 契约](https://django-import-export.readthedocs.io/en/4.3.14/api_resources.html#import_export.resources.Resource.import_data)，复用第三方示例，与 Semgrep 或 Bandit 及人工语境审查对照；在自有 SQLite 验证普通预览、确认与校验失败的实际状态变化。未安装、未运行；依赖完整性及范围独立核对后再执行。
4. **条件待办：Symfony 项目上下文。** 有完整可验证依赖后才验证原生 console、开发容器 XML 与实际 Doctrine 工厂；不重复失败下载或扩大插件权限。
5. **证据恢复。** 仅恢复能核验的旧工具原件。不重跑旧题，不推断原始输出。

没有背景研究进程运行；继续既有监督，不新增排程。
