# Django 多库迁移：迁移成功与实际建表是两回事

Django 5.2.8 对两个自有临时 SQLite 3.53.1 库各执行一次实际迁移。两次都显示 `Applying placement.0001_initial... OK`，也各留下迁移记录。路由只准在 intake 库执行建表，所以 default 库没有业务表；intake 库有表，而且写入并读回一条正常记录。关闭 Django 连接后，另起只读进程核对两个库的迁移行、表和业务记录。

这符合 [Django 多库路由说明](https://docs.djangoproject.com/en/5.2/topics/db/multi-db/#database-routers)，不是框架漏洞。部署验收应按库核对预期表和需要的业务数据，不能仅凭命令退出码、OK 信息或迁移表认定完成。这里没有测试所有模型、跨库关系或生产数据库。程序实测 0.013457 秒，不含环境准备和归档；完整额度成本未知。两库已得到独立验证，不再重复本案例。
