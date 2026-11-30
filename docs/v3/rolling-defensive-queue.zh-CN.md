# 跨模块防御研究滚动队列

已完成：HTTPX 进程内流关闭、SQLite WAL 备份与带兼容性门禁的恢复、pip 完整性闸门、SQLAlchemy 池复用、Jinja 输出契约。原生 Unix 套接字集成受阻且已通知，不重试。[接续台账](research-continuity-status.zh-CN.md)。

1. **待接续：Django 请求事务与延迟流迭代。** 用官方 ATOMIC_REQUESTS 参考、本地真实中间件/测试客户端和独立只读数据层，核对视图与后续生成器的事务边界；不启动外部服务，不写实际库。
2. **条件待办：Symfony 项目上下文。** 仅有完整可验证的依赖后再继续，原生 console 引导、开发容器 XML 和 Doctrine 工厂另有验收。不得扩大插件权限。见[上游配置](https://github.com/symfony/demo/blob/v2.9.0/phpstan.dist.neon)和 [Runtime 文档](https://symfony.com/doc/7.4/components/runtime.html)。
3. **待接续：SQLite 外键 runtime 与完整性对照。** 验证独立连接的配置生效与合法引用，区分备份完整性和应用写入约束，用原生驱动和自有原始样本。

没有任何后台进程仍运行；保留既有 30 分钟监督接续，不新增任务。旧工具证据仅出现可核验原件时恢复。
