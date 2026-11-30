# Django Import Export：预览不写库，确认才落库

用发布提交 `7422d0e388332adcdd965993d42621d742677f84` 的上游 BookAdmin、默认 BookResource 和真实 Django 管理视图。在 Dot 云端以 Django 5.2.8、Import Export 4.3.14、SQLite 3.53.1 测试；13 个官方 wheel 核对 SHA-256 后离线装入，发布 wheel 的 admin.py、resources.py 也与固定源码逐字节相同。上游 [正常导入对照](https://github.com/django-import-export/django-import-export/blob/7422d0e388332adcdd965993d42621d742677f84/tests/core/tests/admin_integration/test_import_functionality.py#L213-L237) 和 [失败对照](https://github.com/django-import-export/django-import-export/blob/7422d0e388332adcdd965993d42621d742677f84/tests/core/tests/admin_integration/test_import_errors.py#L196-L211) 独立给出预期。这里仅复用原例应用组件的 SQLite/CSV 场景，不是全上游测试。

- 普通上传有预览和确认表单，但独立 SQLite 查询为 0 行。确认后恰有两本合成图书及正确日期；另起进程关闭应用连接后读回。
- 含一个非法日期、另一个正常数据的上传返回业务校验错误，不提供确认表单；原两行保持，未部分导入。HTTP 200 不能替代校验和存储状态。
- Bandit 1.8.6 扫描三个限定源码文件（2046 LOC），产生 B703/B308 两条中危、高置信提示，均指向 `resources.py:61` 同一 `mark_safe`。追踪唯一输入到已固定的 diff-match-patch `diff_prettyHtml`：字段进入 HTML 文本节点前先转义 `&<>`，包装和样式都是常量。在该固定调用链上两条提醒不足以成立为缺陷，也不能据此认定其他模板或替换依赖安全。Bandit 定位了可信 HTML 边界，但没有判读跨依赖转义，也未给出预览是否写库的结论。

首次运行在测试架调用缺少 request 时退出 1，保留原件；按其公开签名修正一次后完整通过。最终运行实测 0.059869 秒（四个请求阶段、不含安装、迁移及归档）；未新增付费服务，实际额度未知。未测生产或浏览器漏洞，不涉及全部格式、特殊模板或数据库。达到本阶段范围即结束，不重复预览；下一项核对不经预览的行政导入模式如何处理整批校验失败。
