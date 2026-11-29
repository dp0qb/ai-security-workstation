# 公开、private 与 no-store 的真实共享缓存回归

本轮验证的是响应缓存策略，不是之前的 CORS/Vary 实验。Dot 自有隔离云端实际运行 Nginx 1.26.3 共享反向缓存、Uvicorn 0.52.1 和固定 Starlette 1.7.0；两处服务只绑定 127.0.0.1。只有固定本地 GET 和无敏感数据的合成账号样本，无外部、生产或旧版本目标，未启动任何故意脆弱的应用。

真实 Starlette AuthenticationMiddleware 将测试身份传给业务处理器，但它的后端是只映射两个虚构身份的本地夹具，不是签名会话、原生 SSO/IDP、真实登录或生产权限校验。所有请求仅用普通虚构 Cookie 或无身份。没有 Authorization、Set-Cookie 或 Vary，亦未配置手工代理 bypass；可缓存的公开控制行验证这一测试环境确实能缓存 200 响应。

|策略|真实结果|验证说明|
|---|---|---|
|public, max-age=60|4 次 HTTP 200；1 MISS、3 HIT|面对两个虚构身份和无身份，请求只到源站一次。公开内容一致，最后在跑完私有案例后仍 HIT。|
|private, max-age=60|4 次已认证 HTTP 200；4 MISS|两个身份均重复请求，同一身份也不共享复用；每次访问源站，响应只包含当前虚构身份的预期资料。|
|no-store|4 次已认证 HTTP 200；4 MISS|同上，每次请求到源站，未观察到共享缓存复用。|
|无身份的两个本地对照|2 次 HTTP 401、2 MISS|两条需要身份的普通读取分支不返回资料并设置 no-store。401 也不在本配置的 200 可缓存集合内，不能单独归因于 no-store。|

总计 14 次 GET、12×200、2×401；Nginx 状态 3 HIT/11 MISS，实际业务处理器独立计数 11 次（1/5/5）。测试后、清理前实查代理缓存目录：一个普通缓存文件，含公开条目标志，无两种合成个人资料标记。证明交流范围是此配置、这组响应和观察窗口的共享缓存状态；不是操作系统级瞬时写入追踪或所有响应从未进入内存的证明。监听关闭、临时数据清理，配置、关闭及运行器退出 0，stderr 空，实测 0.436842 秒。

契约对照：[RFC 9111 §5.2.2](https://www.rfc-editor.org/rfc/rfc9111.html#section-5.2.2)、[Nginx 官方 proxy 缓存行为](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_cache_valid)。不推广至浏览器私有缓存、认证安全、生产部署配置、其他缓存实现、过期或再验证、TLS、跨节点或实际用户数据。不是漏洞、赏金或外部提交记录。

工具与制品：Python 3.12.14；[Debian 签名 nginx 包](nginx-provenance.json) 版本 1.26.3-3+deb13u11，沿现有 Debian 归档签名与索引复验，在用户临时目录解包，不部署系统包；[Starlette 1.7.0 官方文件](https://pypi.org/pypi/starlette/1.7.0/json) wheel SHA-256 67f8e99895493dd2911a03f11314af6ceebeae4e704bb9f43dfc6a9db151c93e，经固定的已有校验器复核。纯运行阶段验证普通 UID、CapEff=0、仅 lo 和无外部路由；包准备只访问官方归档。未新增付费、安装、授权、排程或外部接触，精确计费未知；无需用户操作。

[逐案与状态实际数据](observed.json) · [运行器](verify_cache_policy.py) · [Nginx 配置](nginx.conf.template) · [退出记录](run-exits.txt) · [核对清单](SHA256SUMS)。可复用原 Nginx 归档获取器及既有 Starlette wheel 核验器；在有同样授权和回环约束的环境，用 `python3 -I -B verify_cache_policy.py <verified-nginx> <fixed-wheel> <pinned-verify_cors.py>`。不运行旧版本，也不复跑 CORS 用例。

固定复用入口是 [原 CORS wheel/边界校验器 verify_cors.py](https://github.com/dp0qb/ai-security-workstation/blob/22faa64a23fcc4a4cd0cc30bf961b9bc52d441c9/tracks/hackerone/starlette-cors-defense/verify_cors.py)，Git blob `ebe8013bde06a1ead9a5476382964f12628213ad`，SHA-256 `51bfa530a0bba2ee3f14b18e2475abb04c51051d2959519dac20fd8c982b2d38`。与之前的共享缓存运行器 verify_proxy.py 是两个不同文件；本轮未加载后者。包鉴别器复用 [现有 acquire_nginx.py](https://github.com/dp0qb/ai-security-workstation/blob/22faa64a23fcc4a4cd0cc30bf961b9bc52d441c9/tracks/hackerone/starlette-cache-defense/acquire_nginx.py)，SHA-256 `08f455b56fb978897ded5783703f762f32bbdc6e7ac9da9d97e45470868320c4`。
