# JS-05 防御修补与单元运行证据

从 OWASP Juice Shop 固定提交 `ab1f9935be5aaaaab0e9f9cfe5daf6f237764f23` 中的实际 TypeScript handler 复制到私有临时验证区并补上所有权控制。上游良性代码修复参考 SHA-256 `b71dab0d02cd5d092f2a75c9b238d5afcea367213a8a5f905916452284cd02ea`，原 handler SHA-256 `711928a6d6188c2413e3df62c85db1e77f8fe7ad04e5605e6588de42e9dd6ad2`。原 checkout 不变，未执行未修复版本。没有服务器、外部目标、网络请求、载荷或漏洞复现。

修补把会话身份和正常记录标识同时纳入一次存储更新，缺少身份在调用数据库之前拒绝；匹配不到被允许的记录与普通不存在记录返回同样的不可用结果。保留正常所有者编辑；限定字符串记录标识、字符串内容与单条更新。真实路由逻辑在 [patched-route.ts](patched-route.ts) 运行，最小差异在 [protective.patch](protective.patch)。补丁对原固定文件应用后与被测试副本逐字节相同。

|实际 Node 测试 | 观察|
|---|---|
|已授权所有者编辑正常记录|200；现有的合成内容变更一次；匹配同时包含记录与身份；不批量修改。|
|另一已认证角色提交普通编辑|404；普通记录内容不变；存储匹配限定于当前角色。|
|没有身份|401；未调用存储，记录不变。|
|普通不存在记录|404；与非所有者的公开应答相同。|

实际 Node v24.22.3 自带测试运行器与 TypeScript 支持，4/4 通过（退出 0，[实际输出](regression-observed.txt)）。项目模块通过 Node 固定加载钩子加载真实修补 handler；身份解析、存储、框架请求／响应、训练计分钩子均是明确的本地替身，不是实际 Express、MarsDB 或认证会话。叶子输入只是普通翻修申请和已批准的本地策略拒绝对照，不启动应用，也无基线行为对照。数据库真实 no-op 计数语义、跨请求／并发、身份中间件、HTTP 接线、训练统计、其他路由与其他控制均未验收；不会据此宣称整体安全或生产修复已部署。首次加载防护因原双层类型导入要求解析 Express 而停住；差异中的外层 import type 移除该不需要的运行时导入，最终四例均通过。普通 UID、仅 lo、有效能力为零；没有新费用或安装，精确计费未知。

Recheck locally, without starting a server: `node --test regression.test.mjs`. The output timing may vary; [SHA256SUMS](SHA256SUMS) binds the retained test output and patched files, not a subsequent rerun.
