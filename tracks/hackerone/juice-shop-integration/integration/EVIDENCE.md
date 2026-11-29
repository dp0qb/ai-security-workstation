# JS-05 防御补丁的真实组件集成验收

在 Dot 云端固定 OWASP Juice Shop v20.5.0、提交 `ab1f9935be5aaaaab0e9f9cfe5daf6f237764f23`。测试运行的是把此前防御补丁准确应用到原文件后产生的真实 TypeScript handler。未执行未修补版本、真实目标、对照攻击、载荷或 Juice Shop 全站；只使用批准的普通虚构输入。本次已通过，不改动既有补丁。

## 真实和替身边界

- **真实**：Node v24.22.3 原生 TypeScript 支持，Express 4.22.2 实际 HTTP 生命周期与 JSON 解析，MarsDB 0.6.11 真实内存集合的插入、查询与更新。HTTP 客户端只连接自有临时 `127.0.0.1`，未向任何其他地址发请求，测试结束关闭监听和清理依赖副本。监听端口不留存在证据记录。普通 UID、零有效权限、只有回环、零 IPv4/非回环 IPv6 路由；程序预先核验。
- **替身／仪表**：是否具备培训用身份和角色由本地测试夹具提供，不是 Juice Shop 会话、中间件、JWT、网络身份认证或真实账号；训练计分钩子为无操作。存储桥把 handler 的调用原样交给实际 MarsDB，仅记录计数。响应走真正的 Express，不是测试响应对象。
- **未验**：原生身份验证、正式应用路由接线、持久化数据库模式、并发/冲突、浏览器、TLS、其他路由或生产部署。不能据此推断完整 Juice Shop 验收。

|用例|实际输出和状态|
|---|---|
|所有者正常改动|HTTP 200；记录变更；modified=1，matched=1。|
|所有者重复提交相同内容|HTTP 200；内容保持；实际 MarsDB **modified=1、matched=1**。这个版本的计数不是字节发生变化的证明，但不需要修改当前补丁以维持正常返回。|
|其他身份、普通不存在记录|均返回同样的 HTTP 404 及同一公开响应对象；MarsDB 两次均 modified=0、matched=0，原记录不变。|
|未提供身份|HTTP 401，在任何新的存储调用前停止；原记录不变。|

4/4 分项断言通过（Node 统计 5/5，含父测试）；退出 0、约 0.481 秒，原始输出见 [integration-observed.txt](integration-observed.txt)。

## 版本、归档和验证

[原始锁定文件](https://github.com/juice-shop/juice-shop/blob/ab1f9935be5aaaaab0e9f9cfe5daf6f237764f23/package-lock.json) 的 SHA-256 `c3975955ea781a66dea0f1392846c8e116875d6875fa5ae49b1c569df864cdc7` 固定这两个组件的闭包及版本。在所需的 77 个条目中，原锁文件没有任何 integrity 字段。先从唯一官方 HTTPS npm 注册表取得 77 个精确版本的元数据，再分别核对每个下载包的 SHA-512 与该元数据的 SRI 和解包后的名称/版本。证据不声称这是原始锁文件的包内容散列。只解开采用安全边界检查的普通归档文件，无 npm 管理操作、构建、审核或包生命周期脚本（0 个）。依赖获取耗时约 72.73 秒，后续仅本地隔离运行。未增加付费服务或安装全局包，精确计费未知。

[归档依赖清单与验证](dependency-manifest.json) · [修补](protective.patch) · [实际被测 handler](patched-route.ts) · [测试](integrated.test.mjs) · [退出记录](run-exits.txt) · [校验清单](SHA256SUMS)。

Recheck using an owned, verified checkout plus a private temporary dependency directory:

```sh
deps="$(mktemp -d /tmp/js05-deps.XXXXXXXX)"
trap 'rm -rf -- "$deps"' EXIT
python3 -B acquire.py "$upstream/package-lock.json" "$deps" "$deps/current-manifest.json"
cmp <(jq -S 'del(.seconds)' dependency-manifest.json) <(jq -S 'del(.seconds)' "$deps/current-manifest.json")
env -i PATH=/usr/local/bin:/usr/bin:/bin HOME="$deps" LC_ALL=C JS05_VERIFIED_DEPS="$deps" node --test integrated.test.mjs
```

Only the first preparation phase contacts the public official package registry; run the test phase only in the existing verified local-only boundary. Acquisition and reports do not authorize whole-app launch or any external testing.
