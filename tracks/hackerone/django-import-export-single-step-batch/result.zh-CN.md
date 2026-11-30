# 一步批量导入：验证失败后没有留下半批数据

Django Import Export 4.3.14 官方示例 `BookAdmin` / `BookResource`，搭配 Django 5.2.8 和 SQLite 3.53.1。启用一步导入和事务，使用正常 CSV 和一个普通日期格式错误；测试客户端进程内运行，无监听服务。成功批次写入 2 行，混合批次（首行有效、次行日期不合法）返回验证错误，没有新增行。关闭应用连接后，另一个 Python 进程只读核对，仍只有原先 2 行，SQLite 完整性检查为 ok。业务路径耗时 0.045324 秒，不含下载、安装及归档；平台额度未知，无新增付费服务。

调用链：[一步设置入口](https://github.com/django-import-export/django-import-export/blob/7422d0e388332adcdd965993d42621d742677f84/import_export/mixins.py#L155-L159) → [管理视图明确传入验证失败回滚](https://github.com/django-import-export/django-import-export/blob/7422d0e388332adcdd965993d42621d742677f84/import_export/admin.py#L457-L484) → [资源层事务与回滚条件](https://github.com/django-import-export/django-import-export/blob/7422d0e388332adcdd965993d42621d742677f84/import_export/resources.py#L827-L855)。安装 wheel 的 admin/resources 与固定公开源码逐字节一致。

这个对照回答了移除确认页面后当前配置能否保持整批数据完整，不重复两步预览，也不把响应码当成数据库证据。结论不外推到跨数据库或事务外副作用。本应用研究到此结束；没有需要用户处理的事项。下一阶段选择不同业务状态边界。
