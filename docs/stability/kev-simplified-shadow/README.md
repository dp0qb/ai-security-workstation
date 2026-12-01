# CISA KEV 隔离采集验证

代码固定在 1daef8fe1089a043eecc54a57aa8becf0082e59e。输入来自私有 ops-state 固定提交 d5feae462fc6ff52e021954a81f73d751dbbe837 的 ops/checkpoint.json，299671 bytes，Git blob 27624353f04109a90358a4f5f2d8bffd62474959。连接器仅用于获取归档输入及其校验依据。

按补充委托执行九步真实 CLI，使用新 staging 和两个独立 SQLite 数据库。steps.json 记录参数、UTC 开始时间、耗时和退出码。各步 stdout 和 stderr 为原始字节。run 仅一次，仅使用 current 固定 HTTPS 源，启用现有诊断和内部 CONNECT 有限重试。result.json 是 run.stdout 的逐字节副本。未调用 retry、formal_collect.collect 或 formal_admission。未发起额外下载或更改限时。此次验证覆盖 CLI 链，不构成正式收据。

队列 8 第一次尝试成功，版本从 2026.11.27 前进至 2026.11.30，新增 2 条，无变更或删除。归档的 checkpoint 和报告分别与新库再生成的副本逐字节一致。下载体的 SHA-256 由采集器报告，采集器未单独保存下载体。SHA256SUMS 记录本目录各证据原件（清单自身除外）。
