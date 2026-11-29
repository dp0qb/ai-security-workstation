# 原生结账提交后的独立进程读回

在固定的 [Django Oscar 4.2.1 官方提交](https://github.com/django-oscar/django-oscar/tree/d0a70850abf8e4229d4971aa7e8f4643326ec9f3)上，仅新增一次普通登录客户结账验证；没有重跑此前已验收的三个用例。41 个 wheel 和上游归档全部与先前证据锁定的 SHA-256 一致，未安装系统包。使用 Django 5.2.8、WebTest 3.0.7、Python 3.12.14、SQLite 3.53.1。

1. 写进程 PID 16 迁移新文件数据库，无 Django TestCase 外层事务。虚构商品以原生商品页入篮、配送地址、配送与结账预览、原生下单和感谢页组成流程。入篮后篮子为 Open、订单和已分配量均为零。认证身份由测试框架提供，不验证真实登录界面。
2. 原生 Order 模型 post_save 观察到订单在原生数据库事务中创建。Django on_commit 回调在事务提交后实际触发一次。感谢页最终 HTTP 200，原生写连接关闭，写进程退出 0。
3. 写进程不存在后，独立进程 PID 17 使用 Python 标准库 SQLite 只读连接（mode=ro / query_only）：数据库 quick_check=ok；实读 1 条订单和 1 条明细、篮子 Submitted、物理库存 10 / 已分配 1、付款来源 0、商品 £12.00、总计 £34.00，订单记录关联正确篮子、配送地址与库存。这不是同一事务内可见性推断。
4. 测试执行 13.029 秒；读进程退出 0；临时数据库和依赖在归档证据后删除。首次引导被 Django 对本地 testserver 的 Host 配置拦截（400，未到结账）；将 WSGI 测试主机显式限定在 testserver/test，再用新文件验证成功。

运行时只有回环、零外部路由、普通 UID 和零有效能力，socket 自检证实 Python 审计拒绝创建，另外拒绝 Python 子进程；Django 确认邮件只在内存生成，未外发。沿用已记录的旧 Whoosh 日期导入兼容别名，未验证搜索。不接触真实目标、真实账号、真实付款，也不另开服务，没有新增费用；平台消耗未知。

验证范围：普通本地应用进程退出后的 SQLite 持久可见性；不代表磁盘断电恢复、PostgreSQL、真实浏览器、并发或全部生产配置。另已静态核查固定版本的原生订单工具在同一事务内排序后更新不同库存（`apps/order/utils.py` SHA-256 `5c518e28c52d6127abba7cfa4f65b377a57a4463e80dd13a3956ab502cd807a3`），不将这次单行用例当作原生多行锁并发证明。

复验：以前置验收 257f224ec09505ed8ae074dbf7bf7e35606a6ee1 的两份锁文件（source-provenance.json SHA-256 `9ef258597a6bad00871c182aa6c485dc32a384a969862ad2c20b1ff5d1bf3f27`、wheel-provenance.json SHA-256 `de2d3e0c2daa62687f9dd0eccebd4cf7a770c074d94517eb2dcbb89219e54f60`）执行 `python -B restore.py TEMP_ROOT PREVIOUS_EVIDENCE_DIR`。将已验归档解到 TEMP_ROOT、以 `python -m pip --isolated install --no-index --no-deps --target TEMP_ROOT/vendor TEMP_ROOT/wheels/*.whl` 放入私有依赖，再 `bash run_once.sh TEMP_ROOT`。TEMP_ROOT 由 `mktemp -d /tmp/oscar-durable.XXXX` 生成。只归档结构化观测，不归档可含内部路径的原始运行日志。
