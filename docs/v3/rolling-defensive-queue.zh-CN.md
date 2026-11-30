# 跨模块防御研究滚动队列

已完成：HTTPX 进程内流关闭、SQLite WAL 备份及实际恢复、pip 离线 wheel 哈希闸门。原生 Unix 套接字集成明确受阻，已通知，不重试。[接续台账](research-continuity-status.zh-CN.md)。

1. **待接续：SQLAlchemy 连接归还与再借出。** 正常业务与回滚控制使用真实连接池和本地 SQLite；独立核对连接标识、可见行和归还事件，不把一次再借出当成所有隔离都已验证。与数据库备份、迁移不是同一问题。
2. **条件待办：Symfony 项目上下文。** 仅有完整、可验证的锁定依赖时恢复；还要同时验收原生 console 引导、开发容器 XML 和 Doctrine 工厂。不得自动扩大插件执行权限。参考[上游工具配置](https://github.com/symfony/demo/blob/v2.9.0/phpstan.dist.neon)与 [Runtime 文档](https://symfony.com/doc/7.4/components/runtime.html)。
3. **待接续：Jinja 输出边界。** 使用固定模板版本与正常虚构文字，分开核对 HTML 转义、JSON 序列化态与最终消费值；外部规范核对与本地真实渲染结合，不构造攻击输入或测试外部目标。

没有后台进程仍在执行。保留既有 30 分钟监督兜底，不新增排程。旧工具原件只在可验证载体出现时恢复。
