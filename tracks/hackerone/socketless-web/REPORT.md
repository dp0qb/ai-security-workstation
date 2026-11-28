# 隔离 Web 应用防御验收 / Isolated Web application defensive acceptance

在现有云环境运行自有、合成库存应用。实际 HTTP 请求解析、HTML 渲染、JSON、SQLite 写入和只读备份恢复均已执行。应用通过有界标准输入输出传递 HTTP 字节，不启动任何网络监听器。其网络和 PID 命名空间与外层独立。**这是无监听应用层实测，不等于浏览器可访问的实验环境或 Docker 验收。**

|实际验证 / What ran|结果 / Result|
|---|---|
|固定业务样本 / Fixed business cases|9 个请求，状态为 200×5、201×1、409×1、422×1、404×1。正常 6；重复写入和不合业务约束的普通输入按预期拒绝 2；刻意缺失页面的 404 为上下文误报 1。|
|配置审查 / Configuration|9/9 响应核对 no-store、nosniff、CSP 和内容类型；另核对 /config 标明无调试、数据为合成。|
|结果对账 / Evidence integrity|jq 实际转换服务端审计，9/9 与客户端真实观察的固定方法、路由、状态逐条相同。保留精简的 observed.json，不含端口、宿主信息或真实数据。|
|SQLite 恢复 / Persistence|实际提交后只有 1 条记录；SQLite Backup API 重读备份，完整性 ok，行值一致。应用正常退出，临时区清理。|
|本方代码检查 / Owned-code checks|Python AST 检查 3 个定向对照：指定 INSERT 参数绑定、HTML 转义调用存在、管道服务函数无套接字相关调用。不是通用扫描、依赖审计、数据流证明或完整安全认证。|
|隔离 / Isolation|外层仅创建临时回环对照，外层命中；子环境独立网络命名空间只有 lo、无 IPv4 路由、无非回环 IPv6 路由，对同一自有对照返回 ENETUNREACH。临时数据目录权限 0700。不是文件系统隔离或容器运行时验收。|

Tooling: Linux unshare, Python standard-library HTTP/SQLite/AST, and jq; exact versions and runtime in observed.json. No paid service or dependency installed; billed resource usage unknown. This does not verify browser behavior, TLS, Docker, Juice Shop, public program scope, live-target research or submission readiness. No external contact, live finding, bounty, or submission. No user review is needed to continue bounded defensive work.

AF_UNIX socket construction returned EPERM in both the parent and separate network namespace; no circumvention attempted. Instead, this bounded app uses HTTP byte frames over subprocess standard I/O. The existing loopback fixture remains a separate completed experiment. Next: if valuable, separately validate an explicitly private browser/HTTP client transport without weakening the app isolation, and perform independent review of evidence and remaining untested controls.

```sh
python3 -B accept.py > /tmp/isolated-app-observed.json
sha256sum -c SHA256SUMS
```

The rerun's timing can vary. SHA256SUMS refers to the retained evidence and source, not the new rerun. Changes to the lab should be validated against current platform constraints instead of assuming this environment is interchangeable with other cloud workspaces.
