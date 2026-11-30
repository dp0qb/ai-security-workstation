# 跨模块防御研究滚动队列

已完成：HTTPX 进程内流关闭、SQLite WAL 备份及实际恢复、pip 离线 wheel 哈希闸门、SQLAlchemy 连接池归还（事务回滚不清理由应用提交的临时表）。原生 Unix 套接字集成明确受阻，已通知，不重试。[接续台账](research-continuity-status.zh-CN.md)。

1. **待接续：Jinja 模板输出。** 以固定官方模板版本、正常虚构文字和标准解析分别核对 HTML 与 JSON 输出契约；不构造攻击输入。
2. **条件待办：Symfony 项目上下文。** 仅有完整、可验证的锁定依赖时恢复；还要同时验收原生 console 引导、开发容器 XML 和 Doctrine 工厂。不得自动扩大插件执行权限。参考[上游工具配置](https://github.com/symfony/demo/blob/v2.9.0/phpstan.dist.neon)与 [Runtime 文档](https://symfony.com/doc/7.4/components/runtime.html)。
3. **待接续：数据库迁移恢复前的兼容性门禁。** 作为已完成备份对照的真实复用：用旧版和新版普通夹具核对应用选择何时进入就绪，版本不一致时不做隐式迁移或数据覆盖。

没有后台进程仍在执行。保留既有 30 分钟监督兜底，不新增排程。旧工具原件只在可验证载体出现时恢复。
