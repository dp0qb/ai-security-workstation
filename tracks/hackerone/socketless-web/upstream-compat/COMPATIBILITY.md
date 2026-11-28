# 第三方开源应用真实运行兼容性 / Third-party open-source app runtime compatibility

在现有云端实际执行 FastAPI 官方多模块 **Bigger Applications 教程应用**的八个上游源码文件，源码未改动，运行时使用现有 FastAPI 0.141.1。它是来自成熟框架的真实第三方应用样例，不是完整的生产应用或独立部署验证。 [固定上游源码](https://github.com/fastapi/fastapi/tree/95f8322ee1dcda7ceace7b1c4f6c9915b36d748f/docs_src/bigger_applications/app_an_py310) · [上游文档](https://fastapi.tiangolo.com/tutorial/bigger-applications/) · [源码 Git 标识](upstream-source.json)。

|实际实测 / Observed|结果 / Result|
|---|---|
|实际 ASGI 应用路由|固定五条普通 GET 请求：根、用户、条目列表、预期缺失条目和 OpenAPI 描述。4 个 200、1 个预期 404，各项 JSON/结构断言通过。未调用管理或写操作。|
|有效配置审阅|运行中的应用 debug=false，/docs、/redoc 和 /openapi.json 配置仍是上游默认值。只读取 OpenAPI JSON，未打开浏览器文档或下载依赖。|
|日志与独立对账|测试边界层记录 5 次独立 ASGI 响应事件，用 jq 转换，与客户端 5/5 按 case/方法/模板路由/状态一致。留存记录不含原始查询、请求头、教程占位令牌或响应正文。这是边界层结构日志，不是上游自身原生日志。|
|隔离|应用在不同 PID 和网络命名空间中运行：只有 lo、0 条 IPv4 路由、0 条非回环 IPv6 路由。HTTPX 直接调用 ASGI，未启动监听器，无端口转发、外部请求或真实目标。|
|来源核验|八个文件下载时逐一匹配 Git blob ID，执行前后核对文件 SHA-256；未把上游源码内容复制进私有仓库。|

[实测数据](compatibility-observed.json) · [外层退出码](compatibility-exit.txt) · [本地清单](UPSTREAM-SHA256SUMS) · [结果 SHA-256](COMPATIBILITY-SHA256SUMS)。

Scoped OWASP mapping: [ASVS v5.0.0 V16](https://github.com/OWASP/ASVS/blob/v5.0.0/5.0/en/0x25-V16-Security-Logging-and-Error-Handling.md), 16.2.4 (log processing/correlation) and 16.2.5 (sensitive data protection in logs), only for this harness observer and these five records. These are supported control observations, not full compliance, production log coverage, identity/time metadata, credential policy, browser/TLS, workload networking, real vulnerability, bounty or external test evidence. The tutorial uses synthetic documented header/query values; we did not evaluate them as a production authorization scheme.

Tools already present: Linux unshare, Python 3.12.14, FastAPI 0.141.1, Starlette 1.6.0, HTTPX 0.28.1 ASGI, jq 1.7 and Git/SHA-256. No dependencies or services were added; exact metered usage unknown. No human authorization or action is needed for this bounded experiment.

Reproduction: use the eight files at the fixed upstream source path above. Keep their relative paths under an `app/` directory inside a private scratch root. Verify Git blob IDs in upstream-source.json and verify SHA-256 with UPSTREAM-SHA256SUMS. Then run:
```sh
sha256sum -c COMPATIBILITY-SHA256SUMS
python3 -B compatibility.py "${private_scratch_root}"
```

Flaskr was not selected because Flask/Werkzeug/Jinja2 were absent; no Go compiler was confirmed for go-httpbin. The tested upstream app does not satisfy a future gate that specifically demands a complete independently maintained application, socket listener, browser or TLS. Keep that gap visible rather than expanding this test or installing anything without a permitted cost and isolation path.
