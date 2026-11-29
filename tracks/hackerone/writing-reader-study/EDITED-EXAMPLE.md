# 按编辑原则改写的示例（未纳入匿名评分）

**中文汇报**  
Starlette 1.7.0 修正了跨域响应的缓存标记。普通响应保留原有的 Vary 项，再加上 Origin；只要响应会随来源变化，即使请求没带 Origin，也要标记。预检响应按四项区分：来源、拟用方法、拟用请求头和私有网络标志。遵守 Vary 的共享缓存据此分开存放响应；这些标记不执行身份认证，也不授予权限。以上依据公开源码与发布记录，不包括浏览器或真实缓存实测。

**English review note**  
Starlette 1.7.0 updates how shared caches distinguish CORS responses. For ordinary requests, the middleware retains existing Vary fields and adds Origin, including when the request omits Origin and the policy can vary by source. For preflight responses, it lists four request fields: Origin, the requested method, the requested headers, and the private-network flag.

A shared cache that honors Vary can keep these responses separate. The metadata neither authenticates a caller nor grants access. The public release and source establish these changes; this note does not claim browser or live-cache verification.

来源：[发布记录](https://github.com/Kludex/starlette/releases/tag/1.7.0) · [普通响应](https://github.com/Kludex/starlette/pull/3516) · [预检](https://github.com/Kludex/starlette/pull/3517)。这是写作对照使用的公开材料版；另一个技术分支的新实测没有混进本次 A/B。
