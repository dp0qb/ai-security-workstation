# Starlette 固定版本的 CORS 缓存标记验证

**范围：**自有、无数据的目录响应与已修复的官方中间件。只运行 Starlette 1.7.0，不运行未修复版本；4 条固定、普通 ASGI 调用，无选定外部目标、载荷、网络侦查、服务器、浏览器或缓存。不要把本次 CORS 结果当成认证、授权或漏洞发现。

## 官方修复与固定实现

[Starlette 1.7.0 发布记录](https://www.starlette.io/release-notes/#170-september-23-2026) 记录两项行为修正：[#3516](https://github.com/Kludex/starlette/pull/3516) 为普通响应增加关于 Origin 的变化标记；[#3517](https://github.com/Kludex/starlette/pull/3517) 为预检响应加上决定内容的请求维度。已核实正式合并提交分别为 `699dae42f5ee0a90b358d00db9aebe9c67e9283f`、`c9176b57af56eb0f0906e47e0eea95de43bbf38f`；版本 1.7.0 固定提交为 `2269e9a08c1edd3dfdea865710f40f84c857b623`。

- [构造固定预检 Vary](https://github.com/Kludex/starlette/blob/2269e9a08c1edd3dfdea865710f40f84c857b623/starlette/middleware/cors.py#L47-L49)；[预检规则来路](https://github.com/Kludex/starlette/blob/2269e9a08c1edd3dfdea865710f40f84c857b623/starlette/middleware/cors.py#L102-L120)。它把四种输入维度列入元数据，而不是全都允许。
- [普通响应保留现有 Vary 并添加 Origin](https://github.com/Kludex/starlette/blob/2269e9a08c1edd3dfdea865710f40f84c857b623/starlette/middleware/cors.py#L158-L177)。如果实际部署共享 HTTP 缓存，正确解释的 Vary 会帮助区分缓存响应。未运行缓存，不能断言任何历史缓存事件或实际影响。

## 修补版本的实测

[官方 PyPI 发行元数据](https://pypi.org/pypi/starlette/1.7.0/json) 固定 wheel SHA-256 为 `67f8e99895493dd2911a03f11314af6ceebeae4e704bb9f43dfc6a9db151c93e`。仅下载并在临时区无安装解包；41 项归档成员经过边界检查。实际加载的 cors.py 精确匹配官方 Git blob `fe4c234950d8906be6f58326ec8877d0d3057115`，不是当前环境原来的版本。

|已通过的控制|实测|
|---|---|
|普通 GET，不附加来源|200，不发允许来源标头；原有 Accept-Encoding 和 Origin 都保留在 Vary。|
|普通 GET，合规的虚构来源|200，精确允许该来源，保留两种 Vary 维度。|
|获准来源的常规预检|200，允许的来源标头和四种预检维度存在；未调用后端业务处理。|
|未登记虚构来源的常规预检|400，无来源允许标头；保留预检维度，未调用后端业务处理。|

4/4、退出 0、0.198321 秒，无 stderr。运行工具 Python 3.12.14、真实 Starlette 1.7.0、HTTPX 0.28.1 ASGI、AnyIO 4.14.2；业务处理器仅为本地合成目录。普通 UID、有效权限为零、仅回环、无外部路由；运行无监听或网络调用。首次获取只连接公开的官方发行档案，不是服务请求或运行时连接。无新增依赖安装、付费服务或计划，精确计费未知。没有人审或用户操作等待。

既有 Skills 经固定工作区索引明确读取（非自动发现）：[索引](https://github.com/dp0qb/ai-security-workstation/blob/3f4810cdca2318bd3523ef936c6ab59aa8e05d83/docs/v3/skills-index.zh-CN.md) → [源码审阅](https://github.com/dp0qb/ai-security-workstation/blob/3f4810cdca2318bd3523ef936c6ab59aa8e05d83/.agents/skills/defensive-source-review/SKILL.md)、[防御补丁验证](https://github.com/dp0qb/ai-security-workstation/blob/3f4810cdca2318bd3523ef936c6ab59aa8e05d83/.agents/skills/defensive-patch-verification/SKILL.md)、[证据交接](https://github.com/dp0qb/ai-security-workstation/blob/3f4810cdca2318bd3523ef936c6ab59aa8e05d83/.agents/skills/evidence-handoff/SKILL.md)。没有复制 Skill 或发布成果。

[实测 JSON](observed.json) · [运行器](verify_cors.py) · [退出码](run-exits.txt) · [校验清单](SHA256SUMS)。重跑需先从官方发行元数据取得上述固定 wheel，随后在既有合法隔离云环境运行 `python3 -I -B verify_cors.py /path/to/starlette-1.7.0-py3-none-any.whl`。没有资料支持浏览器、真实 CDN/缓存、TLS、凭据、私人网访问、整应用或漏洞结论；四个用例只是局部中间件回归。
