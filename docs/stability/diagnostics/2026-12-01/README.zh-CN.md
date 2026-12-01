# CISA 正式 HTTPS 故障诊断

[原始正式失败回执](https://github.com/dp0qb/ai-security-workstation/tree/2ecc797c901c32d7ea1af65ef39499ff4bc59a62/docs/stability/receipts/2026-12-01-manual-backfill)：队列 8 首次与唯一允许的恢复均返回 download_failed。原实现合并 urllib、系统 I/O 和 HTTP 协议异常，无法从历史回执单独定位当时每次的具体失败阶段。

本轮用原官方 HTTPS、原代理路由实测，只记录代理有无，不保存代理地址、凭据、原始异常正文或证书详情。直接目标 DNS 探针返回 EAI_AGAIN (-3)，但 urllib 走已有代理：代理 DNS 及 TCP 均成功，代理 CONNECT 约 5.005 秒超时，未到目标 TLS、HTTP 或正文。默认 curl 独立成功一次：已校验证书、HTTP 200、1,903,958 字节；另一次 curl HTTP/1.1 对照也超时（退出 28）。现有证据不支持“官方站点宕机”“urllib 独有问题”“HTTP/1.1 是根因”，也不能确定代理内部原因。一次 curl 成功不证明正式路径恢复。

修复版只在显式 run --download-diagnostics 时向 stderr 输出阶段、类型、可用数字码和耗时；检查 stdlib 帧身份仅用于区分 CONNECT，不保留堆栈和局部变量。默认 stdout、URL 白名单、HTTPS 验证、重定向阻断、8 MiB 与现有请求/读取时限、版本与防回退规则、数据库与检查点均维持。固定基线 16/16，修复 23/23，新增 7/7 由另一执行复跑。补丁、原始诊断及测试日志一并留存。

只写该私有修复分支，未合并、未动正式运行版本或状态，未重跑正式任务。原配置下 urllib 需稳定取回完整 HTTPS 正文，并通过原正式流程的数据与独立读回，才能发布。无新增付费服务，执行额度未知。
