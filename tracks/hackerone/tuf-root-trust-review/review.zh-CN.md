# TUF 客户端如何把信任从旧根交给新根

核对 python-tuf 7.0.1 固定源码与 [TUF 根轮换规范](https://github.com/theupdateframework/specification/blob/e2bc7d83d0740aaae8dd7133dd4f237ce3d86b16/tuf-spec.md#L1310-L1366)。[受信元数据集合](https://github.com/theupdateframework/python-tuf/blob/49eb1da48c58cf0cbb0f2e490f7ad39fbd8c1f15/tuf/ngclient/_internal/trusted_metadata_set.py#L194-L211) 先以当前根作为验证者解码候选，再要求版本恰好加一，然后以候选根自身的角色密钥门槛验证；只有全都通过才放入信任集合。传统元数据和 Simple Envelope 各自把相应签名载荷交给当前委托方。根有效期在开始装载时间戳前按本次刷新固定参考时间检查；不要把中间根的过期与最终根检查混淆。

[客户端 Updater](https://github.com/theupdateframework/python-tuf/blob/49eb1da48c58cf0cbb0f2e490f7ad39fbd8c1f15/tuf/ngclient/updater.py#L381-L425) 的本地历史路径和下载路径都把候选交给同一个更新入口；下载路径只有验证返回才调用持久化。对集成者的意义：本地缓存查找的成功只是找到候选，不等于接受；初始可信根仍是单独的部署前提。审计落盘结果时也要区分根轮换和整条更新链完成。

实测为 Python AST 对两个固定公开源码的结构核对，记录验证调用顺序、两个编码入口、最终根过期检查、两个候选路径及下载后的落盘顺序。输入由连接器读出并统一尾部换行为 LF，摘要见原始输出。未下载或运行仓库、未创建签名样本、未测试联网客户端、没有漏洞结论；没有验证完整规范、密钥服务、实际密码学或跨轮次掉电恢复。此窄范围到此结束，不为同一个问题继续堆测试。
