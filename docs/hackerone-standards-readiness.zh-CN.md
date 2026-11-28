# ASVS v5.0.0 防御验收覆盖与人工准备

更新：2026-11-28（UTC+8）。证据按 **已实测子项、部分证据、未覆盖** 分类；任何行都不是 ASVS 认证，也不是公开目标授权。

|标准或能力|当前状态|证据与保留条件|
|---|---|---|
|ASVS 1.2.1（上下文对应输出编码）|已实测一个 HTML 文本上下文|[隔离应用实测](https://github.com/dp0qb/ai-security-workstation/blob/be0a64965bc188492b98d03fe512fa0630bd9626/tracks/hackerone/socketless-web/ENCODING.md)固定证据：`be0a64965bc188492b98d03fe512fa0630bd9626` 的 `tracks/hackerone/socketless-web/ENCODING.md`。普通合成标签进 SQLite，再核对 JSON、HTML 字节与解码文字；不延伸到 HTML 属性、JS、CSS 或 URL。|
|ASVS 3.4.4（nosniff）/ 3.4.5（来源政策）/ 3.4.1（HSTS）|部分或未覆盖|既有隔离应用少量响应检查了 nosniff，不能代表所有 HTTP 响应。独立 OWASP Secure Headers 评估处理中；离线的响应头文本和适用性判定不是浏览器行为、TLS 或真实应用生效。X-Frame-Options 不是 ASVS 3.4.6 的 frame-ancestors 替代。|
|ASVS 16.2.4（日志读取、关联）|部分|自有应用固定日志对账通过；第三方应用及原生日志未计入，外层适配器日志也不能替代原生日志。|
|ASVS 16.2.5（敏感数据日志保护）|未覆盖完整要求|只验证过受限合成的日志字段，不证明凭据、session token、支付信息的真实处理。|
|授权与报告链|本地端到端演练通过|固定提交 `59bd57a2cd26b77d7ff71026396f5b12242c680d` 的 `tracks/hackerone/socketless-web/workflow/WORKFLOW.md`；演练授权不是实际授权，影响仅为合成策略差异。|
|第三方生产应用、认证/会话、浏览器、TLS、公开 CTF 或真实影响|未覆盖|均不因前述实测而通过。|

[ASVS 1.2.1](https://github.com/OWASP/ASVS/blob/v5.0.0/5.0/en/0x10-V1-Encoding-and-Sanitization.md) · [ASVS 3.4](https://github.com/OWASP/ASVS/blob/v5.0.0/5.0/en/0x12-V3-Web-Frontend-Security.md) · [ASVS 16.2](https://github.com/OWASP/ASVS/blob/v5.0.0/5.0/en/0x25-V16-Security-Logging-and-Error-Handling.md) · [OWASP Secure Headers Project](https://secure-headers-project.owasp.org/index/)

## Hacker101 官方场景与人工协作

- [官方玩法](https://ctf.hacker101.com/howtoplay)和[官方帮助](https://docs.hackerone.com/en/articles/8456935-hacker-101)说明 CTF 按关卡运行、参与需要通过 HackerOne 账户；两页未查得专门的 AI 自动化许可，不据此推断许可。未登录账户、启动关卡、解题、获取积分或提交报告。
- [HackerOne 平台守则](https://www.hackerone.com/policies/code-of-conduct)允许负责地使用 AI，但漏洞披露和赏金提交应由人类专家调查、验证和确认；程序具体规则仍须逐项核对。不要把平台规则泛化为公开 CTF 或任何真实目标授权。
- 将来如由用户自行参与官方场景：先在官方界面核对当前活动、账户、实例、使用规则和限制；将个人实例和真实目标明确分开。不要共享账户、旗标、凭证或敏感实例数据。若规则不明，仅做文档核对，不自动解题或兑换分数。
- 将来如准备真实研究：人类确认具体范围和自动化限制、亲自参与验证，评审影响与最小化后的证据，手动决定是否提交。当前只准备证据表、版本记录、判定类型和可复核交接，无待用户批准的外部操作。

## 本轮第三方结果更新

- **ASVS 16.2.4：部分覆盖，原生状态不通过本轮对账。** 完整 [pypiserver 固定测试](https://github.com/dp0qb/ai-security-workstation/blob/a1ff584a38312e9dc13b322650d4544d12e62768/tracks/hackerone/socketless-web/pypiserver-compat/COMPATIBILITY.md) 中最终 WSGI 与客户端 5/5，原生请求 5/5，但原生状态 4/5（预期 404 被记录为 200）；下游以最终状态为准且保留分歧。另有 [FastAPI 教程](https://github.com/dp0qb/ai-security-workstation/blob/1fd8ba940d4e904f8794135693243073e0fbd6a3/tracks/hackerone/socketless-web/upstream-compat/COMPATIBILITY.md) 的边界日志 5/5，不是上游原生日志。
- **ASVS 16.2.5：只覆盖最小化的合成日志字段，仍无凭证或支付数据证据。** 两个实例均在独立 PID / 网络命名空间内使用进程内 ASGI/WSGI，不代表实际监听部署、真实身份鉴权、浏览器或 TLS 通过；pypiserver 上传、更新认证与下载未测。
- **离线响应头 v5 对照：只覆盖文档与样例判定。** [独立 Codex 固定结果](https://github.com/dp0qb/ai-security-workstation/blob/f48b915fe9f5db6d441837d074a9d7495c038fc3/reviews/b89384dd/results.json) 与冻结答案 12/13 严格一致，唯一分歧为 B-25 上下文不充分；不能当作安全漏报或通用准确率，不能把 OWASP Secure Headers 推荐等同于 ASVS 整体验收。
- **任务恢复：有一次跨会话实证。** 前一轮结束后收到平台通知，经独立新一轮只读恢复上述相同提交；输入与输出原始字节哈希、13 个唯一 ID 一致，退出 0，无重跑或重复发布。这不是无限无人值守或其他服务可用性证明。
