# Sigstore 离线实测：有效签名与获准发布者是两件事

Dot 云端 Python 3.12 使用 Sigstore Python 4.6.0（固定上游 c2e3f93e0cbc27afdc2a52ed002e16a164c03c48）。两份官方仓库 staging fixture（109 字节原件和 5760 字节 v0.3 bundle）逐字节核对 Git blob 标识；SHA-256 见锁文件。采用维护者 [离线验收入口](https://github.com/sigstore/sigstore-python/blob/c2e3f93e0cbc27afdc2a52ed002e16a164c03c48/test/unit/verify/test_verifier.py#L147-L154) 和 [预期身份/签发方](https://github.com/sigstore/sigstore-python/blob/c2e3f93e0cbc27afdc2a52ed002e16a164c03c48/test/integration/cli/test_verify.py#L19-L37)。

4/4 与预期一致。精确身份和签发方允许同一份签名原件；仅更改预期身份时 SAN 检查拒绝，仅更改预期签发方时 OIDC issuer 检查拒绝；保持身份策略但改变本地普通文本字节时，产物摘要检查拒绝。四次调用累计约 13.657 毫秒，单独 Python 验证进程从记录到结束约 0.426 秒，均不含依赖安装和研究整理。无登录、签名、上传、外部目标访问或新增费用，平台额度未知。

使用新建的本地 XDG 缓存。上游在空目录从已安装包内嵌 trusted_root.json 初始化 staging 目标缓存；offline 模式不刷新 TUF，验证使用缓存 [实现](https://github.com/sigstore/sigstore-python/blob/c2e3f93e0cbc27afdc2a52ed002e16a164c03c48/sigstore/_internal/tuf.py#L83-L108) [读取](https://github.com/sigstore/sigstore-python/blob/c2e3f93e0cbc27afdc2a52ed002e16a164c03c48/sigstore/_internal/tuf.py#L133-L157)。初次启动默认家目录缓存只读，保留错误，使用标准 XDG 私有临时路径后通过。26 个官方 PyPI wheel 的版本、URL、安装报告 SHA-256 已记录；不把报告当成单独的包签名或保留了 wheel 原件。此测试不证明生产信任根当前状态、在线撤除/更新，也不等同于网络隔离的实测。

构建证明方面，[固定 SLSA v1.2 规则](https://github.com/slsa-framework/slsa/blob/19e4e2f005f871270c4f555fc47afecfb37f3efe/docs/spec/v1.2/verifying-artifacts.md#L91-L121) 要求独立区分证明签名、证明 subject 与待验产物摘要、受信 builder.id 与构建级别，以及预期 buildType/externalParameters。依赖链属于进一步的递归验证，[缺失或不完整不能视为已覆盖](https://github.com/slsa-framework/slsa/blob/19e4e2f005f871270c4f555fc47afecfb37f3efe/docs/spec/v1.2/verifying-artifacts.md#L177-L187)。本轮未实测构建证明或递归依赖。
