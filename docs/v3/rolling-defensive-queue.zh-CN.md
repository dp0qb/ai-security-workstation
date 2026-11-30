# 跨模块防御研究滚动队列

已完成：HTTPX 进程内流关闭、SQLite WAL 备份与恢复门禁、pip 完整性闸门、SQLAlchemy 池复用、Jinja 输出契约、Django 请求事务与延迟响应、SQLite 连接外键与存量一致性。原生 Unix 套接字受阻且已通知，不重试。[接续台账](research-continuity-status.zh-CN.md)。

1. **待接续：Django 多库迁移与物理表放置。** 按 [官方多库文档](https://docs.djangoproject.com/en/5.2/topics/db/multi-db/#database-routers)，在两个自有临时 SQLite 库验证 `allow_migrate` 如何分别影响迁移记录和实际业务表；以独立 schema/业务行查询回读。已经阅读官方契约，尚无运行结果。
2. **条件待办：Symfony 项目上下文。** 仅有完整可验证的依赖后再继续；原生 console 引导、开发容器 XML 和 Doctrine 工厂另有验收。不得扩大插件权限。见 [上游配置](https://github.com/symfony/demo/blob/v2.9.0/phpstan.dist.neon)和 [Runtime 文档](https://symfony.com/doc/7.4/components/runtime.html)。
3. **证据恢复。** 旧工具输出只在发现可核验原件时恢复；不重跑旧题、不重构。

没有背景研究进程运行；保留既有监督接续，不新增排程。
