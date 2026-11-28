# 完整第三方 pypiserver 实测 / Full maintained pypiserver application acceptance

在现有云端执行正式发布的 [pypiserver v2.4.3](https://github.com/pypiserver/pypiserver/tree/14d1e994dc4160ffb1cd36191a72dc5005cb9aef) 完整 Python 软件包索引应用，而非自编应用或框架教程。通过官方 `pypiserver.app()` 得到真实 Bottle WSGI callable；HTTPX 直接调用，不启动服务器监听器。源码和一个必需依赖暂存后按固定 SHA 两次核验，未向环境安装软件、未上传或安装包。来源参见 [PyPI 官方发布与 WSGI 说明](https://pypi.org/project/pypiserver/2.4.3/) 和 [固定 Git blob](upstream-source.json)。

|实测项目 / Actual check|结果 / Result|
|---|---|
|只读应用数据|空白私有目录，固定 5 条 GET：根、健康、简单索引、包索引 4×200；本地普通不存在的包名为预期 404，未重定向。未执行上传、更新、下载、认证或写请求。|
|运行配置与静态复核|空目录、禁用外部 fallback、关闭 overwrite、更新认证配置存在且没有密码文件；仅回环配置值，实际没有监听器。运行入口仅允许静态 GET 路径，外部 fallback 未执行。未验证更新鉴权或上传功能。|
|进程与网络隔离|独立 PID/网络命名空间，只有 lo，0 IPv4 路由、0 非回环 IPv6 路由。未启用预览、外部监听、端口转发或外部流量。|
|真实原生日志与最终状态|原生请求钩子 5/5 与实际客户端和 WSGI 边界路径匹配；原生状态钩子 **4/5**。普通缺失包实际响应 404，但本次原生状态日志记录 200。最终 WSGI `start_response` 和客户端 **5/5** 一致，是该场景可信的最终状态来源。|
|测量限制|固定顺序、空目录和狭窄配置的实验；日志保留白名单方法、合成路径和状态，不含头、认证数据、正文或真实标识。不能把本次 4/5 推广为真实部署整体比例。|

The upstream [missing-project route](https://github.com/pypiserver/pypiserver/blob/14d1e994dc4160ffb1cd36191a72dc5005cb9aef/pypiserver/_app.py#L298-L314) returns an ordinary 404 when fallback is disabled. At the pinned vendored Bottle version, [the after-request hook](https://github.com/pypiserver/pypiserver/blob/14d1e994dc4160ffb1cd36191a72dc5005cb9aef/pypiserver/bottle_wrapper/bottle.py#L859-L885) runs before [the later WSGI cast and start_response](https://github.com/pypiserver/pypiserver/blob/14d1e994dc4160ffb1cd36191a72dc5005cb9aef/pypiserver/bottle_wrapper/bottle.py#L919-L978), consistent with the captured mismatch. This is an observability accuracy limitation in the tested hook, not a claim of a vulnerability or exploitation. Downstream reports should prefer final WSGI status for these records and keep native status mismatches visible.

For [OWASP ASVS v5.0.0 V16](https://github.com/OWASP/ASVS/blob/v5.0.0/5.0/en/0x25-V16-Security-Logging-and-Error-Handling.md), this was a narrow log-correlation and minimization exercise related to 16.2.4 and 16.2.5. Do **not** mark native status correlation fully passed. No credentials were sent and no general logging credential policy, browser, TLS, network listener, externally reachable service, real vulnerability or bounty was tested.

[实际运行数据](compatibility-observed.json) · [退出状态](compatibility-exit.txt) · [源码清单](UPSTREAM-SHA256SUMS) · [成果 SHA](COMPATIBILITY-SHA256SUMS)。实际工具：现有 Python 3.12.14、pypiserver v2.4.3 和其 vendored Bottle 0.12.25、HTTPX 0.28.1、jq 1.7、既有 packaging 26.4 和 pip 26.2.2（仅查版本，不运行包安装），以及暂存的 [defusedxml v0.7.1](https://github.com/tiran/defusedxml/tree/ebff1b493751e2f0775314bdd4188d64f07ea184) 源码。仅适用 Python 3.12 的必需依赖版本均实查。独立工作进程和外层都退出 0，实际耗时详见数据。无新增付费、账号、权限、持久安装或工具服务，精确计费未知；无需人工操作。

To reproduce, stage exactly the 25 approved files under a new private scratch source root using the [official immutable commits and blob hashes](upstream-source.json); verify the source files against UPSTREAM-SHA256SUMS, then run:

```sh
sha256sum -c COMPATIBILITY-SHA256SUMS
python3 -B compatibility.py "${private_source_root}"
```
