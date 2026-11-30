# 分支盘点与一次审批建议 · 2026-11-30

## 固定快照

盘点时原仓库有 **29 个分支、6 个 PR（4 合并，2 草稿）**。主线 `ec66bd11a1ac0c5c04b2f8735cf73b0a81cfd92e`，研发 `7ac3d54ed2f75d9479d13fe10ec49d2157e192ab`。完整递归树分别是 41 和 643 个文件；研发领先 108 个提交，新增 602，原路径修改及删除均为 0。比较接口文件数有上限，文件结论来自完整树。三个运行主 ref 与两个独立发版/演练 ref 单列，剩余 24 个历史分支为 16 个已包含、8 个仍有独立成果。

## 依赖和实际处置

- [PR #5](https://github.com/dp0qb/ai-security-workstation/pull/5) 不变。保留候选 head 及 `ops-receipt-staging`，并继续正式七天验收、真实无人值守写入、同日重跑不重复发布、真实远端回读和失败保留最后可用状态。它会修改 `kev_digest.py`，不进入这份研发整合。
- [PR #6](https://github.com/dp0qb/ai-security-workstation/pull/6) 保留草稿及 head/base。自身 delta 为 9 个提交、78 个路径，当前研发树没有其中任何路径。其 [socketless 证据](https://github.com/dp0qb/ai-security-workstation/blob/a1ff584a38312e9dc13b322650d4544d12e62768/tracks/hackerone/socketless-web/REPORT.md) 与基础 Web 报告、离线配置 Skill 属于独立档案，不是生产合并候选。目前不关闭；将来若不再需要评审，只能在两端有可达恢复入口、证据回读且获审批后考虑关闭。
- **16 个已包含 ≠ 16 个可删。** [正式 main 的课程回退命令](https://github.com/dp0qb/ai-security-workstation/blob/ec66bd11a1ac0c5c04b2f8735cf73b0a81cfd92e/docs/stability/course.md#L7-L13)仍以 `hackerone-governance-foundation` 为取回入口；[历史 PR #2](https://github.com/dp0qb/ai-security-workstation/pull/2)与此前项目消息仍链接 `a4-live-defensive-pilot`。这两支保留；后者的固定替代链接为[试跑](https://github.com/dp0qb/ai-security-workstation/blob/a32171d64fc52aee9dd9605d565a124724378116/docs/a4-pilot.md)、[报告样品](https://github.com/dp0qb/ai-security-workstation/blob/a32171d64fc52aee9dd9605d565a124724378116/reports/patch-decisions.zh-TW.md)、[路线图](https://github.com/dp0qb/ai-security-workstation/blob/a32171d64fc52aee9dd9605d565a124724378116/docs/roadmap.md)。
- 剩余 **14 个只是候选**。交叉核对过现有四项排程、两份草稿、活动登记与可见引用；独立检查覆盖 171 份研发文本/配置、全部 29 棵树，未发现现在配置的 GitHub Actions 工作流。任务列表没有 checkout 分支字段，无法排除任务内和私人书签中的引用。实际动作前严查最新 tip、引用、状态和 Git 可达性；无证据的不删。新草稿只加不改，不把运行状态、实时队列、日志、通知 ID 或旧实验合进 main。

## 全部分支

右侧两个数字是“相对 main / 相对当前研发的 ahead”，不是去重后的合计。[完整 JSON 台账](branch-inventory-20261130.json) 逐支列出独立提交、变更路径与 SHA。表内每条提交链接是固定版本；未建立任何新归档标签，未进行源分支删除。

|分支|恢复检查点|ahead main / RD|处置|
|---|---|---|---|
| `a2-a3-defensive-digest` | [`a1ebd85f`](https://github.com/dp0qb/ai-security-workstation/commit/a1ebd85f169e4fff51ac6ea2f3b19237e6419664) | 0 / 0 | 暂列候选；审批前完成引用复核和固定归档入口验证 |
| `a4-live-defensive-pilot` | [`a32171d6`](https://github.com/dp0qb/ai-security-workstation/commit/a32171d64fc52aee9dd9605d565a124724378116) | 0 / 0 | 保留：已合并 PR #2 与历史项目通知保留旧分支名链接 |
| `a8-blind-comparator-preflight` | [`23c691b1`](https://github.com/dp0qb/ai-security-workstation/commit/23c691b131902af43f1e4a23351d218adcd7b0bc) | 10 / 0 | 暂列候选；审批前完成引用复核和固定归档入口验证 |
| `a8-internal-timed-pilot` | [`8322583b`](https://github.com/dp0qb/ai-security-workstation/commit/8322583ba6d68f1c07568bd44ed256f2b2362b4c) | 11 / 0 | 暂列候选；审批前完成引用复核和固定归档入口验证 |
| `asvs-reference-review` | [`f48b915f`](https://github.com/dp0qb/ai-security-workstation/commit/f48b915fe9f5db6d441837d074a9d7495c038fc3) | 1 / 1 | 保留 |
| `defensive-benchmark-python` | [`7ac3d54e`](https://github.com/dp0qb/ai-security-workstation/commit/7ac3d54ed2f75d9479d13fe10ec49d2157e192ab) | 108 / 0 | 当前研发、监督和证据索引；不改 |
| `h1-defensive-e2e` | [`c4503a7a`](https://github.com/dp0qb/ai-security-workstation/commit/c4503a7a7c1c669c0c654525bab46a8e9c439d02) | 1 / 1 | 保留 |
| `h1-defensive-e2e-acceptance` | [`f14ac618`](https://github.com/dp0qb/ai-security-workstation/commit/f14ac618babf818dd6114239ee290588d644a5d7) | 18 / 0 | 暂列候选；审批前完成引用复核和固定归档入口验证 |
| `h1-isolated-web-defense` | [`c877b319`](https://github.com/dp0qb/ai-security-workstation/commit/c877b3194e2166080658d3812e557dda0908d3ab) | 2 / 2 | PR #6 base；保留 |
| `h1-keyed-log-bench` | [`a2900c0b`](https://github.com/dp0qb/ai-security-workstation/commit/a2900c0b3a241c1eb818f896fc0ef57d97e041a5) | 15 / 0 | 暂列候选；审批前完成引用复核和固定归档入口验证 |
| `h1-pilot-readiness-v1` | [`1951ffc3`](https://github.com/dp0qb/ai-security-workstation/commit/1951ffc32a7ca1ebb6a8a29b1e7b3a097ccfa667) | 30 / 1 | 保留 |
| `h1-public-materials-review` | [`97ec1f7f`](https://github.com/dp0qb/ai-security-workstation/commit/97ec1f7f49cf10fb09032fe2f1f38ff4bbb23345) | 32 / 0 | 暂列候选；审批前完成引用复核和固定归档入口验证 |
| `h1-report-engineering` | [`fa79bb98`](https://github.com/dp0qb/ai-security-workstation/commit/fa79bb986e65da7f24165135a7cfb7d4aaa31e00) | 16 / 0 | 暂列候选；审批前完成引用复核和固定归档入口验证 |
| `h1-rfc9110-evidence-review` | [`a4968756`](https://github.com/dp0qb/ai-security-workstation/commit/a4968756bd0d5ebe5650b42d3d57ad51c2e27aeb) | 12 / 0 | 暂列候选；审批前完成引用复核和固定归档入口验证 |
| `h1-socketless-web-app-defense` | [`a1ff584a`](https://github.com/dp0qb/ai-security-workstation/commit/a1ff584a38312e9dc13b322650d4544d12e62768) | 11 / 11 | PR #6 head；保留 |
| `h1-standards-readiness` | [`33691255`](https://github.com/dp0qb/ai-security-workstation/commit/336912552d1ddd650eca0a037b02a125de2ce8a0) | 2 / 2 | 保留 |
| `hackerone-governance-foundation` | [`b61d725f`](https://github.com/dp0qb/ai-security-workstation/commit/b61d725fb7ff42f171a724c84d53ca41e6731257) | 0 / 0 | 保留：main 课程文档实际 git fetch 回退使用旧分支名 |
| `main` | [`ec66bd11`](https://github.com/dp0qb/ai-security-workstation/commit/ec66bd11a1ac0c5c04b2f8735cf73b0a81cfd92e) | 0 / 0 | 正式代码固定快照；不改 |
| `ops-lightweight-runner` | [`80f5d777`](https://github.com/dp0qb/ai-security-workstation/commit/80f5d777228ea8168846b3d0603414499e410601) | 2 / 2 | PR #5 候选；保留 |
| `ops-receipt-staging` | [`32c0a203`](https://github.com/dp0qb/ai-security-workstation/commit/32c0a203972b9fbbca8646a6b73bfbc699b2c742) | 2 / 2 | PR #5 验收写入演练；保留 |
| `ops-state` | [`d5feae46`](https://github.com/dp0qb/ai-security-workstation/commit/d5feae462fc6ff52e021954a81f73d751dbbe837) | 3 / 3 | 正式状态；不改 |
| `research-capability-matrix` | [`3f36cc5e`](https://github.com/dp0qb/ai-security-workstation/commit/3f36cc5e12677d8945c6444edfa2e324373476d7) | 22 / 0 | 暂列候选；审批前完成引用复核和固定归档入口验证 |
| `stability-commercial-validation` | [`0a10d646`](https://github.com/dp0qb/ai-security-workstation/commit/0a10d646aba14bba2646a2c53904cf988dd1cd42) | 0 / 0 | 暂列候选；审批前完成引用复核和固定归档入口验证 |
| `v3-workflow-skills` | [`cdc76ffa`](https://github.com/dp0qb/ai-security-workstation/commit/cdc76ffa347980166ae47267ec2437a1e19f047c) | 29 / 0 | 暂列候选；审批前完成引用复核和固定归档入口验证 |
| `wp-cli-defensive-rd` | [`ceeae16b`](https://github.com/dp0qb/ai-security-workstation/commit/ceeae16b1cdd00c6a3051cbbc3308a3523ad203c) | 33 / 0 | 暂列候选；审批前完成引用复核和固定归档入口验证 |
| `wp-cli-dot-php-runtime` | [`70f37a2e`](https://github.com/dp0qb/ai-security-workstation/commit/70f37a2e567d774b8ac31b2806029f70a2910d6d) | 43 / 0 | 暂列候选；审批前完成引用复核和固定归档入口验证 |
| `wp-cli-php-cloud-env` | [`ca6dcee3`](https://github.com/dp0qb/ai-security-workstation/commit/ca6dcee3c74026407b065c3d027b0b3791865011) | 36 / 3 | 保留 |
| `wp-cli-php-smoke-ci` | [`fe223938`](https://github.com/dp0qb/ai-security-workstation/commit/fe22393805a25bc6a8fc706759990d99387760ac) | 37 / 4 | 保留 |
| `wp-cli-safe-invocation-review` | [`1d82cf15`](https://github.com/dp0qb/ai-security-workstation/commit/1d82cf15138ff521777cd6622ffaeb90dfa20581) | 34 / 0 | 暂列候选；审批前完成引用复核和固定归档入口验证 |

## 独立成果保留锚点

- `asvs-reference-review`：1 个相对正式与研发基准的独立提交（其中可能与其他历史分支共享）。[固定证据](https://github.com/dp0qb/ai-security-workstation/blob/f48b915fe9f5db6d441837d074a9d7495c038fc3/reviews/b89384dd/RUN.md)。
- `h1-defensive-e2e`：1 个相对正式与研发基准的独立提交（其中可能与其他历史分支共享）。[固定证据](https://github.com/dp0qb/ai-security-workstation/blob/c4503a7a7c1c669c0c654525bab46a8e9c439d02/tracks/hackerone/RUN.md)。
- `h1-isolated-web-defense`：2 个相对正式与研发基准的独立提交（其中可能与其他历史分支共享）。[固定证据](https://github.com/dp0qb/ai-security-workstation/blob/c877b3194e2166080658d3812e557dda0908d3ab/tracks/hackerone/web/REPORT.md)。
- `h1-pilot-readiness-v1`：1 个相对正式与研发基准的独立提交（其中可能与其他历史分支共享）。[固定证据](https://github.com/dp0qb/ai-security-workstation/blob/1951ffc32a7ca1ebb6a8a29b1e7b3a097ccfa667/tracks/hackerone/pilot-v1/%E5%8F%82%E4%B8%8E%E5%87%86%E5%A4%87.zh-CN.md)。
- `h1-socketless-web-app-defense`：11 个相对正式与研发基准的独立提交（其中可能与其他历史分支共享）。[固定证据](https://github.com/dp0qb/ai-security-workstation/blob/a1ff584a38312e9dc13b322650d4544d12e62768/tracks/hackerone/socketless-web/REPORT.md)。
- `h1-standards-readiness`：2 个相对正式与研发基准的独立提交（其中可能与其他历史分支共享）。[固定证据](https://github.com/dp0qb/ai-security-workstation/blob/336912552d1ddd650eca0a037b02a125de2ce8a0/docs/hackerone-standards-readiness.zh-CN.md)。
- `wp-cli-php-cloud-env`：3 个相对正式与研发基准的独立提交（其中可能与其他历史分支共享）。[固定证据](https://github.com/dp0qb/ai-security-workstation/blob/ca6dcee3c74026407b065c3d027b0b3791865011/tracks/hackerone/wp-cli-defensive/cloud-php/INSTALL-ATTEMPT.zh-CN.md)。
- `wp-cli-php-smoke-ci`：4 个相对正式与研发基准的独立提交（其中可能与其他历史分支共享）。[固定证据](https://github.com/dp0qb/ai-security-workstation/blob/fe22393805a25bc6a8fc706759990d99387760ac/tracks/hackerone/wp-cli-defensive/runner-options/README.zh-CN.md)。

独立材料暂保持原分支可达；只在审批后采用受控私有归档 ref 或实际验证的等价恢复方案，再另行清理。不复制运行数据。草稿路径及测试回执见本次 PR。审批应保留七天门槛，不把这次盘点算进正式验收。审批后的动作仍以当时重新核对的准确 head 与所列门禁为准。
