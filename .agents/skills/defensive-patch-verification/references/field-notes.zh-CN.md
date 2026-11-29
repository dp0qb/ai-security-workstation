# 现场记录

版本 1.0 · 2026-11-29 · 合并应用控制和修补验证方法；保留既有专用会话/配置练习不复制。

- [真实 Juice Shop 应用](https://github.com/dp0qb/ai-security-workstation/blob/090a32946efd789ac71a13e0ae086228e689abdb/tracks/hackerone/juice-shop-integration/application/README.zh-CN.md)：同时保护作者写入和所有权更新，实际 HTTP 与 MarsDB 回读一致。首次关闭 SQLite 过早导致异步查询仍在进行，退出 1；修正清理流程，只有实际退出 0 的那次作为通过。
- [真实 WordPress 会话](https://github.com/dp0qb/ai-security-workstation/blob/a4acd044c8e814e5254285b35ff7e5c90fd23e2a/tracks/hackerone/wp-cli-defensive/local-defense/session/README.zh-CN.md)：角色、登录、撤销与会话条目不是一回事；200 也可以是拒绝登录页。查真实受保护页状态与会话记录，不以一个 HTTP 状态码代替。
- 依赖验收分层：镜像、包、编译产物只是准备；实际“构建成功、真实数据层、业务状态、清理均成功”四者须独立注明。
