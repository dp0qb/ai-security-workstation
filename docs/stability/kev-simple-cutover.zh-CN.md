# CISA 日更简化接入与回滚（待部署批准）

正式采集仅由一个已指定的既有 08:00 CISA 任务调度，允许少量重复下载，但最多发布同一个台北日期一次。取消分布式占位实验，原生 GitHub 凭证、互斥、Rulesets 和 Actions 均不是前置条件。原方案与实测原件由 [旧版本归档](https://github.com/dp0qb/ai-security-workstation/tree/1daef8fe1089a043eecc54a57aa8becf0082e59e) 持久保存；正式版本和排程尚未修改。

## 切换前核对

1. 由指定任务确认实际支持 HTTPS 的执行器（Dot 云端、独立 Work 或 Codex Cloud 均可），固定已批准代码 SHA/tree 和 `ops-state` 起始版本。通过原 GitHub 连接器读取上一份正式 manifest/checkpoint，核对 SHA-256，按旧步骤 restore、enqueue、run、status、checkpoint、report、restore2、report2、checkpoint2。只将连接器用于状态和证据，不能拿连接器读取的 CISA 当 HTTPS 实测。
2. 唯一次采集入口使用 `kev_digest.py --db <fresh-db> run --download-diagnostics --proxy-connect-retry`。不调用旧 `retry`、不重投父任务，也不绕过域名、TLS、重定向、大小、预算或防回退检查。只有首次代理 CONNECT 超时且下载预算充足才内部重试一次；网络失败、无终态或数据校验失败均不触发正式写入。保留旧九项真实审计回执，不生成占位“通过”。
3. 既有 GitHub 连接器直接调用 `publishKevState`；从受信执行器传入固定候选代码/树、起始状态 SHA、精确 UTF-8 checkpoint/report、成功 manifest 和一个标准 SHA-256 函数。再次核对九步退出码、正式来源、台北日、数据和证据完整性、前版状态绑定。将 `ops/checkpoint.json`、`ops/latest.zh-TW.md`、`ops/manifest.json` 三项合入同一提交，只用固定起始 SHA 作父提交并非强制快进，不进行重基。结果需从固定提交逐字节回读。独立 18:00 审计规则仍有效。
4. 同日已发布且字节确实一致即返回已发布，不再写；同日不同内容、更早日期、状态头变动、损坏产物均拒绝。若远端可能已写但回传丢失，只读核对并保留候选与起点，不能自动用新状态重发或覆盖。该保护不限制无害下载次数。
5. 部署批准后只切指定任务的固定版本和执行器，保留相同排程。首轮正式成功必须由现有独立审计确认；本分支和隔离样本均不能当正式日更成功。

## 回滚

暂停候选发布，保留 `ops-state` 最近一次经核验状态与当日收据。审批后才还原采集器版本或换执行器，继续保留发布去重与非强制更新。当天若已有收据不重发；遇发布结果未知先只读对账。不得回写旧检查点，也不影响 PR #5/#7 原门槛。
