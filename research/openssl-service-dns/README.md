# OpenSSL 离线服务身份回归

运行 `python3 verify.py`。Python 标准库调用本机 OpenSSL。每次新建临时目录、两个根（一个签发、一个无关）和两份有 serverAuth 用途的叶证书。两份叶证书 CN 相同，DNS SAN 分别为 alpha.test 和 beta.test。私钥仅写入受限临时目录，正常退出时清除。证书验证只读本地文件，无监听、握手、DNS 查询或外部目标。

evidence.json 保存验证命令、实际进程退出码及独立 stdout/stderr。前三组退出 0；后三组退出 2。stderr 中的 62、20、10 分别是叶证书的主机名不匹配、找不到本地签发者、证书过期。两份证书各自的正确名称均通过，beta 的链和用途单独验证也通过。替换预期名称后失败；保持 alpha 名称正确而仅替换信任根也失败。所有常规对照固定在相同 Unix 秒；过期对照单独前移观察时间三天，超过两天叶证书有效期，仍在三十天根证书有效期内。

OpenSSL 文档分别定义受信证书集、sslserver 用途、参考主机名和验证时间。[官方验证选项](https://docs.openssl.org/3.5/man1/openssl-verification-options/)。

排重时查阅工作基线 cec0c30d8446a6f81b6e25fad98fc0ded6a6f5eb 的 docs/v3/skills-index.zh-CN.md，并核对 tracks/hackerone 下 tuf-root-trust-review、sigstore-publisher-identity 以及归档基线 d33bd7ae2f11d10ea9aed4661bc4a79613f88d96 的 CISA CONNECT 回归。历史案例仅作范围对照。这次测量 X.509 叶证书服务 DNS 身份，不涉及代理重试、软件发布者、更新元数据、撤销状态或线上部署。

遇到夹具生成失败、验证退出码或诊断不符即终止；六组符合预期后结束。原始观察与本次证书指纹均在 JSON 中。重复运行会产生新密钥、指纹和观察秒值。
