---
name: defensive-source-review
description: Review approved source and public fixed advisories offline; identify intended controls, precise evidence and bounded impact before suggesting defensive changes.
---


# 防御源码和历史修复审阅

输入：固定源码版本、待核对规则、最小业务上下文；历史案例另需厂商公告与正式修复提交。使用只读 Git/连接器、文本检索与行号工具，不需要运行被审阅版本。

1. 确立目标规则、主体、受保护状态和信任边界。先定位决定结果的单句或短区间（尽量 1–6 行），另列真实调用方、实际生效控制和下游。分别标记主问题、相邻观察、未知。
2. 证明正常对照也按规则工作。区分明确保护、策略缺口、证据不足。把框架默认、部署前提、版本和影响界限写清，不将代码迹象写成运行或安全结果。
3. 公开历史案例按固定版本核对厂商结论、修复范围和已披露影响；将修复、严重度与奖励分开；盲测时冻结前不读取参考。
4. 验收：精确语句可跳转；跨文件链条能解释事实；替代解释和影响前提可复核；建议只针对已证实的控制差异。无需执行漏洞或历史攻击流程。

静态工具可先给短锚点，不能代替目标数据流和实际分支的判断。固定本地规则、范围与版本，只扫描获准文本；按 [辅助复核记录](references/field-notes.zh-CN.md) 区分命中位置、适用条件、误报和漏检。依赖公告另查，不混算源码覆盖率。

[版本、实测与失败记录](references/field-notes.zh-CN.md)。
