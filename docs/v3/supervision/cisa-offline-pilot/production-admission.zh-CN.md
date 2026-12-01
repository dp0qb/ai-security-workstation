# CISA 候选正式接入门槛（仅只读核对）

2026-12-01 14:10（UTC+8）的实际监督已读取私有台账，确认没有在途或待接管的登记任务；真实子进程 v3 是已验收终态，不重做或重复发信。本轮继续核对已完成 Work 候选与真实正式调用规则；没有启动新的付费或计量任务，没有运行采集。

**当前不启用候选。** 正式调度读取的有效版本仍固定在 `ec66bd11a1ac0c5c04b2f8735cf73b0a81cfd92e`，允许对失败队列项“安全重试同一失败队列项一次”；其定义未引用候选 `d10e844b14bc716319f35345e2bf219a6e539497`。[真实 CLI 对照](https://github.com/dp0qb/ai-security-workstation/blob/3c5d9b46ba802f202193050d74cf6c9cd83cbb50/docs/v3/supervision/cisa-offline-pilot/review.zh-CN.md)已证明叠加时可有第三次 HTTPS 打开。[单入口验证](https://github.com/dp0qb/ai-security-workstation/blob/896dd12fdb2e145f2c4f3d7f8c73d7a15d17e9f3/docs/v3/supervision/cisa-offline-pilot/single-owner/review.zh-CN.md)只证明一次队列调用内最多两次，不证明实际定时父调用的提前终止、重入、重新入队或根轮次丢失。

部署前需在非正式环境将真实调用入口固定为默认原行为，或明确使用候选模式且由下载器独占重试。候选模式下，失败后不执行外层 retry、不新入同日队列；日报发送与独立审计不是恢复执行入口。审核证据应覆盖一次调用双 CONNECT 超时、退出后调度再次被触发或状态不明时的重复防护、最后成功回执不变以及恢复/回滚说明。物理两次上限若要跨重复跑同日执行，必须另证实持久状态或单执行约束，不能从局部脚本推断。候选没有修复平台代理或硬取消；不在这里更新生产、PR 或排程。
