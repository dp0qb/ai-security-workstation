# OWASP Juice Shop 外部源码盲审与防御修补

[官方发布 v20.5.0](https://github.com/juice-shop/juice-shop/releases/tag/v20.5.0)，提交 `ab1f9935be5aaaaab0e9f9cfe5daf6f237764f23)。独立任务选取 10 个上游 Coding Challenges，按 [Find It 和 Fix It](https://help.owasp-juice.shop/appendix/code-snippets.html) 的实际源码标记和正确选项封存标准。判读任务只读脱敏片段和相关源码，到冻结耗时 33.823 秒；选题准备、评分、补丁与验证另计。盲法是同一云端中的流程隔离，不是证明模型未见过公开资料。

**9/10 个官方主问题识别与修复原则一致，达到至少 8 个的目标。** 各项给分：问题识别 9、定位 7、上下文 10、影响 9.5、修复 9（各满分 10）。仅 4 题定位满分，6 题为部分分。唯一主题错配是把确实存在的快速密码散列当作本题目标，官方要求的是拒绝线上弱口令，二者应分别记录。10 题不是正负对照，不产出误报率。

[冻结逐题判读](frozen-review.zh-CN.md) · [官方独立评分](official-grade.zh-CN.md) · [盲审输入身份和摘要](static-input-manifest.json)

## 3 个防御补丁及实际运行

|案例|修补和正常对照|防御回归范围|
|---|---|---|
|[JS-02](js02/README.zh-CN.md)|改为精确允许列表，同时保留全部 8 个已配置目的地的普通跳转。|原始文件副本的修补函数及控制器，经明确提取和适配，4/4。|
|[JS-05](js05/EVIDENCE.md)|把登录身份和目标所有权同时纳入更新条件。本人编辑不变，缺身份拒绝，无权和不存在给一致结果。|实际修补的完整 TypeScript handler，身份、存储和响应使用替身，4/4。|
|[JS-06](js06/README.md)|明确验证成功才允许发会话；验证失败或异常时不写状态。正常模拟成功仍写入计数并发会话。|实际修补的完整 TypeScript 模块，凭据验证及其它依赖使用替身，4/4。|

独立任务从固定源码的 Git 对象重建补丁，也在各自临时目录实跑三案：合计 12/12，3 个修补案例均通过**聚焦单元回归**。见[复跑回执](independent-regression.zh-CN.md)。使用 Dot Linux 已有 Node 24.22.3，未购买服务。没有运行原始脆弱版本、评分挑战、完整 Juice Shop、真实数据库/浏览器/WebAuthn，也未跑整套官方测试。三案确实改了官方原文件，运行验证仅覆盖本轮补丁与选定正常控制。

复跑源码来自固定提交，而不是把本仓作为 Juice Shop 镜像。JS-05 的发布目录含已修补 handler；如需独立重建，在已固定的临时副本上应用 `protective.patch`，将产生的 `routes/updateProductReviews.ts` 放为测试目录的 `patched-route.ts`。JS-06 对固定临时副本应用 `passkey.patch`，将产生的 `routes/passkey.ts` 放为测试目录的 `patched.ts` 后运行 `python -B run_metrics.py`。不要对未修补版执行这些测试。

[Python、PHP 与 TypeScript 的方法迁移实证](TRANSFER.zh-CN.md)
