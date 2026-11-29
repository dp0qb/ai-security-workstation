# 真实共享 HTTP 缓存中的 Starlette CORS 运行回归

在自有 Dot 云端，经真实 Nginx 共享反向代理访问真实 Uvicorn + 已修复的 Starlette 1.7.0。整个运行限定两个临时 127.0.0.1 监听器、公开且纯虚构的普通 GET、无凭据和外部请求；没有历史旧版、攻击流程或生产目标。Nginx 是真正的缓存程序，不是程序中模拟出来的字典。

## 证据

|普通输入变体|探测顺序|缓存 MISS / HIT|由后端生成的标记|来源允许标头|
|---|---|---:|---:|---|
|无 Origin / identity|初次、重复、交叉再取|1 / 2|1|始终无|
|已登记虚构来源 / identity|初次、重复、交叉再取|1 / 2|2|只返回精确获准来源|
|未登记虚构来源 / identity|初次、重复、交叉再取|1 / 2|3|始终无|
|已登记虚构来源 / gzip|初次、重复|1 / 1|4|只返回精确获准来源|

11 条请求全部 HTTP 200，4 次真实后端调用。Nginx 报 4 MISS + 7 HIT，后端计数与每次逐条一致；所有响应都保留 `Vary: Accept-Encoding, Origin` 两个维度。gzip 体可按实际压缩标签解析，identity 不错误获得 gzip。运行退出 0，0.368001 秒；配置检查和 Nginx 关闭退出 0，两个原本自有端口均已关闭，临时缓存与依赖均清理。没有 `Access-Control-Allow-Credentials`。未登记来源的 HTTP 200 是普通公开响应，本轮只断言没有来源允许标头，**CORS 不是访问控制**。

这与 [RFC 9111 §4.1 关于带 Vary 的缓存选择](https://www.rfc-editor.org/rfc/rfc9111.html#section-4.1) 和 [Nginx 官方 proxy 缓存文档](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_cache_valid) 的这一小部分行为一致。未认定 Nginx 或生产网络全面合规；未测试 CDN、浏览器、预检缓存、身份会话、TLS、多节点、过期或典型生产缓存配置。无漏洞结论。

## 固定来源与工具

- [Starlette 1.7.0 固定 PyPI 发行](https://pypi.org/pypi/starlette/1.7.0/json) wheel SHA-256 `67f8e99895493dd2911a03f11314af6ceebeae4e704bb9f43dfc6a9db151c93e`；原 41 个合法归档成员复用固定已有校验器，实际加载的 [cors.py](https://github.com/Kludex/starlette/blob/2269e9a08c1edd3dfdea865710f40f84c857b623/starlette/middleware/cors.py) Git blob `fe4c234950d8906be6f58326ec8877d0d3057115`。
- [Debian signed nginx](https://packages.debian.org/trixie/nginx) 发行版包 `1.26.3-3+deb13u11`，Nginx 实际版本 1.26.3；复验 Debian stable/security 两份 InRelease 签名与有效期，再复验所指缓存索引和下载包 SHA-256。使用系统信任根、sqv 及 dpkg-deb 私有解包；无系统安装、无 maintainer scripts。签名人、索引与包和 binary 摘要均在 [nginx-provenance.json](nginx-provenance.json)。
- 运行工具 Python 3.12.14、Uvicorn 0.52.1、标准库 HTTP 客户端/gzip。实际普通 UID、CapEff 0、仅 lo、无外部路由。下载只用于获取官方 Debian 与 PyPI 制品，不属于运行时调用；没有新增收费、安装或授权，精确计费未知。无需用户参与。

[实测与清理记录](observed.json) · [真实 Nginx 配置](nginx.conf.template) · [运行器](verify_proxy.py) · [签名包获取器](acquire_nginx.py) · [退出](run-exits.txt) · [SHA-256 清单](SHA256SUMS)。

重跑需已有获准、未过期的 Debian 缓存 InRelease 与 Packages.xz，用准备脚本获取认证包到 0700 的空临时目录，并给运行器三个固定本地路径：解包的 nginx 可执行文件、固定 Starlette wheel、先前校验器 verify_cors.py。该校验器 SHA-256 固定于运行器，只复用其中归档和边界核验，不重复前一 ASGI 用例。只有在合法 Dot 回环隔离运行；其他场景不得放宽边界。

按 [固定 Skill 索引](https://github.com/dp0qb/ai-security-workstation/blob/9f758517bbc20e401ba077a63e228d524a25f202/docs/v3/skills-index.zh-CN.md) 显式复用用户运行时管理、防御补丁验证、源码审阅和证据交接；未声称自动加载，未创建 Skill。
