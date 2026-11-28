# HTML 文本编码与报告证据门禁 / HTML text encoding and report evidence gate

在现有云端隔离环境，对自有库存应用使用普通合成标签 `R&D — 研發`，不含攻击载荷。用 SQLite 参数绑定直接预置 1 行，未改变应用表单政策。应用子进程在新 PID、网络命名空间，只有 lo、无 IPv4 路由，通过固定标准输入输出 HTTP，不监听端口、不访问外部目标。

|实测项 / Measured check|结果 / Result|
|---|---|
|SQLite 与 JSON|持久存储和应用实际 /inventory JSON 都与预置的普通文本与数量 3 完全一致；状态 200。|
|HTML 文本|实际首页状态 200，响应 UTF-8 字节在列表项中包含 `R&amp;D — 研發: 3`，原始未编码标签不出现；HTMLParser 解码得到完整普通文本。|
|运行时配置|两个响应格式与安全头匹配既有基线；新 PID/网络命名空间保持隔离，完全不依赖 Docker、AF_UNIX 或端口。|
|报告证据门禁|9 项对照：准确类型、固定观测键、实际证据字节与 SHA 及相应检查全部一致时接受；缺失内容、错误哈希、错误键、未完成检查、异常证据格式、纯 AST、配置或模拟均不允许生成实测判定。|

观察依据：[encoding-observed.json](encoding-observed.json)；完整退出码、每项判定和实际用时：[encoding-run.json](encoding-run.json)。核查清单：[ENCODING-SHA256SUMS](ENCODING-SHA256SUMS)。工具为既有 Linux unshare、Python 3.12.14 标准库 HTTP/HTMLParser/hashlib、SQLite 3.53.1 和 SHA256 校验；无新增付费或依赖，精确计费未知。无需人工操作。

This is a narrowly scoped normal-text example aligned with [OWASP ASVS v5.0.0 requirement 1.2.1](https://github.com/OWASP/ASVS/blob/v5.0.0/5.0/en/0x10-V1-Encoding-and-Sanitization.md) (contextual output encoding). It does not validate HTML attributes, JavaScript, URL, CSS, arbitrary input, general XSS resistance, browser behavior, other ASVS requirements, or a real target. AST/config observations do not establish a runtime claim. The hash binds the evidence bytes to this report; it is not authentication of the execution origin, and does not substitute for an independent rerun. The original review scope and submission restrictions are unchanged.

```sh
sha256sum -c ENCODING-SHA256SUMS
# Rerun in a scratch copy: the command writes a fresh observation.
python3 -B encoding-proof.py > encoding-run.json
```
