# 跨模块防御研究滚动队列

已完成 Django Import Export 官方一步导入的全批保护，以及 Django Reversion 的默认恢复与显式清理对照。归档均有独立存储读回。停止扩展这两个已答复的问题。原生 Unix 套接字曾阻塞并已通知，不重试。

1. **阻塞：Wagtail 原执行。** 已核对平台终止、无可验证运行原件，不重试；从当前更新固定的 `tracks/hackerone/wagtail-editorial-workflow/interruption.zh-CN.md` 保留事实。已另外完成 TUF 根轮换的固定源码与规范核对。下一项选择不同信任边界，例如 CI 构建证明消费端如何区分签名有效和发布身份可信；先核对固定上游与具体现有价值，不执行外部目标测试。
2. **条件待办：Symfony 项目上下文。** 有完整可验证依赖再验证原生 console、开发容器 XML 与 Doctrine 工厂；不重复失败下载或扩大插件权限。
3. **证据恢复。** 仅恢复能核验的旧工具原件，不重跑旧题，不推断原始输出。

没有背景进程运行；现有监督继续。

已完成 Sigstore 离线发布者身份实测（固定原件 1 个通过、发布者/签发方/产物摘要 3 个按预期拒绝），见 `tracks/hackerone/sigstore-publisher-identity/report.zh-CN.md`。下一项选择有维护者 reference 的公开 SLSA 构建证明，使用原生验收器比较摘要绑定、受信 builder 与保留的发布策略；不能把历史签名证据外推为递归依赖已验证。保留工具可用性和新增价值判断，不重复签名测试。

原生 SLSA 原执行在验收器准备时被平台中止，状态已核对，不重试。独立完成 Rez 已发布材料证据核对，下一项优先对照另一公开维护项目的构建材料声明和依赖锁，不把静态对比记为签名验证。

另完成固定 26 项公共 Python 文件证明覆盖观测，见 `tracks/hackerone/pypi-lock-provenance-coverage/report.zh-CN.md`：10 份发布声明匹配、6 份明确无证、10 未知；缺证与连接超时不混计。后续探索稳态可复用的依赖准入策略与证据分类，不重试平台中止的 SLSA 事务。
