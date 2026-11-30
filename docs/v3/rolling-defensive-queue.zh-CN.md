# 跨模块防御研究滚动队列

已完成：Flaskr、urllib3 已公开修复、Symfony 初步无框架对照与依赖平台补查、FastAPI、Celery、Alembic 中断、Click、DRF、Pydantic Settings。最新进度见 [接续台账](research-continuity-status.zh-CN.md)，运行原件与各自边界已归档。

1. **已核对规范，待接续：ASGI 资源生命周期。** 从固定上游及 ASGI 生命周期规范出发，验证通常启动、关停、部分资源获取失败后的释放。验收：协议状态、是否达到就绪点、真实资源是否释放分别有证据，不开外部监听。
2. **条件待办：Symfony 带完整框架上下文的 PHPStan。** PHP 平台检查已通过，锁定依赖下载未完成；只有可验证缓存或可行的正常依赖来源才恢复。不重复 113 条无上下文符号输出或同样下载。
3. **待接续：Django 多数据库 on_commit 回调归属。** 核对上游官方事务文档与测试，用两个虚构 SQLite 数据库区分默认连接与指定连接的回调，实际核对各自提交或回滚状态；不重复单库文件退役。

旧工具原件仅按已知摘要恢复。当前没有后台进程仍在执行；保持已有 30 分钟监督做跨会话接续兜底，不等待用户审批。

## 下次执行前核对的上游证据

- **Symfony**：锁中同时需要运行与开发依赖，包括 PHPStan 的 Symfony、Doctrine 两个扩展。恢复时必须核对缓存与该锁的版本及来源引用相符；不能把缺少 dist 摘要的锁当成缓存完整性证明。再分开验收正常控制台入口所需的 `vendor/autoload_runtime.php`、开发容器 XML、Doctrine 工厂。先前禁用 Composer 插件不会生成 Runtime 的引导文件；不为取得它自动扩大执行权限。参见[工具配置](https://github.com/symfony/demo/blob/v2.9.0/phpstan.dist.neon)和 [Runtime 文档](https://symfony.com/doc/7.4/components/runtime.html)。仍是条件待办，不重跑安装。
- **Django 多数据库**：以 [5.2.8 上游事务钩子测试](https://github.com/django/django/blob/5.2.8/tests/transaction_hooks/tests.py)和[连接选择源码](https://github.com/django/django/blob/5.2.8/django/db/transaction.py#L18-L25)为独立资料。测试须真正提交或回滚并用独立连接回读；捕获注册的回调不能代替执行证据。省略 `using` 会用默认连接，必须与明确指定连接分开核对。
