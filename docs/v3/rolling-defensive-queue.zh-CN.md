# 跨模块防御研究滚动队列

已完成：Flaskr、urllib3 修复、FastAPI、Celery、Alembic、Click、DRF、Pydantic Settings、ASGI 生命周期及 Django 双库提交回调。见[接续台账](research-continuity-status.zh-CN.md)。

1. **已核对上游契约，待接续：HTTPX 异步流读取的关闭责任。** 参见 [HTTPX 异步流文档](https://www.python-httpx.org/async/#streaming-responses)。用固定第三方客户端和本地 MockTransport 独立核对完整消费与提前结束是否关闭流，分别记录消费、关闭和传输层限制，不开外部连接。
2. **条件待办：Symfony 带完整框架上下文的 PHPStan。** 已通过平台检查但完整依赖未取得。仅在正常可验证渠道或缓存能满足固定锁时恢复，不能把工具退出或下载成功当成原生容器跑通。
3. **待接续：SQLite 在线备份恢复契约。** 固定官方备份 API 和正常写入样本，使用虚构本地库独立读回快照、恢复和源库，验证快照时点与完整性；不重复迁移或清理工作。

没有后台进程仍在运行。现有 30 分钟监督兜底接续，不新增排程。旧工具原件仅按获准载体与已知摘要恢复。

## 下次执行前核对的上游证据
- **Symfony**：锁中同时需要运行与开发依赖，包括 PHPStan 的 Symfony、Doctrine 两个扩展。恢复时必须核对缓存与该锁的版本及来源引用相符；不能把缺少 dist 摘要的锁当成缓存完整性证明。再分开验收正常控制台入口所需的 `vendor/autoload_runtime.php`、开发容器 XML、Doctrine 工厂。先前禁用 Composer 插件不会生成 Runtime 的引导文件；不为取得它自动扩大执行权限。参见[工具配置](https://github.com/symfony/demo/blob/v2.9.0/phpstan.dist.neon)和 [Runtime 文档](https://symfony.com/doc/7.4/components/runtime.html)。仍是条件待办，不重跑安装。
