# WP-CLI / WordPress 研究成果复核：赏金证据分类

2026-11-29 · 只读复核截至 `a4acd044c8e814e5254285b35ff7e5c90fd23e2a` 的 WP-CLI 专项主线，以及另分支的公开项目关联与 Codex 安装记录。所用既有实测版本为 WP-CLI 2.12.0、WordPress 7.0.9 和 SQLite Database Integration 3.1.3，不把固定版本当成当前最新或全量覆盖。**未发现已证明有实际安全影响的候选；也没有已观测但尚未解释、应升入安全异常队列的事项。**

| 分类 | 证据结论 |
| --- | --- |
| 1. 正常及预期 | [WP-CLI 源码/运行边界](README.zh-CN.md)、[CSV 与运行时](dot-php/README.zh-CN.md)、[参数语义](args-contract/README.md)、[完整 CLI 和 SQLite](native-wordpress/README.zh-CN.md)：固定参数、配置发现、普通输入和站点持久化均符合试验约束。严格解析并非白名单；`--skip-plugins` 不等于阻止数据库 drop-in 加载，仍在已信任站点内。常规角色授权、降权、单会话登出、显式撤销及旧凭据拒绝均与对应源码/配置一致。密码轮换后保留的会话记录不代表旧浏览器可继续登录，[HTTP 与后端计数](local-defense/session/session-evidence.json)实际证明它已失效。 |
| 2. 安全加固 | [WP-CLI 调用](safe-invocation/REVIEW.md)：已知工作目录、配置、环境与确切 argv 自行约束，静态检查器不是运行时隔离。 [WordPress HTTP](local-defense/README.zh-CN.md)：文件编辑与安装/更新权限应分开治理；若由受控发布通道更新，可选 `DISALLOW_FILE_MODS`，不可无替代地停止补丁。 [恢复](local-defense/RECOVERY.zh-CN.md)：数据库、附件应成套备份，完整性清单独立保管。离岗或事故响应分别处理角色、凭据与会话；不是产品漏洞。 |
| 3. 普通软件缺陷 | 确认过自研夹具问题：重复定义 ABSPATH、猜错订阅者跳转、误判重复登记附件的返回值，以及运行器路由/引号解析。它们已修正，未证明是 WP-CLI、WordPress、SQLite 插件的缺陷。Codex 安装权限拒绝、运行时库缺失、CI 只有未启用模板均为环境、依赖或流程状态，不列上游产品缺陷。 |
| 4. 待确认的安全异常 | 无已观测且违反明确安全策略的案例。应用密码、第三方认证、代理/TLS、多节点、备份异机恢复属于覆盖缺口，不等于异常。本轮另做应用密码只读源码对照：其记录由独立类读取和撤销；浏览器会话管理单独运行。核对的四个文件与锁定归档 SHA-256 匹配（`class-wp-application-passwords.php`、`class-wp-session-tokens.php`、`user.php`、`pluggable.php`）。只完成源码对照，未推断所有集成的运行效果。 |
| 5. 有充分证据和实际影响 | 零项，没有记录无权主体获得额外访问、越权持久修改、取得私密数据，或在安全控制明确应阻止的条件下仍能实际访问。无可交给专业人员作为已证实候选的问题，无严重程度评分，无提交。 |

公开依据：[WP-CLI 官方安全分流和信任边界](https://make.wordpress.org/cli/handbook/contributions/security-vulnerability-reporting/)、[WordPress 应用密码集成指南](https://make.wordpress.org/core/2020/11/05/application-passwords-integration-guide/)。早期[公开发行和范围准备](https://github.com/dp0qb/ai-security-workstation/blob/0ff583186d56ddebacd29241c54201b2b65afdfb/tracks/hackerone/oss-program-readiness.zh-CN.md)、[Codex PHP 草稿安装记录](https://github.com/dp0qb/ai-security-workstation/blob/ca6dcee3c74026407b065c3d027b0b3791865011/tracks/hackerone/wp-cli-defensive/cloud-php/INSTALL-ATTEMPT.zh-CN.md)是准备资料，不是目标安全测试。历史某次 Codex 缺 PHP 的结论仅适用于该任务，不覆盖后来 Dot 原生环境。

## 后续取舍

关闭重复冒烟、基础设施验证与同类加固，不按数量派单。新增记录须指向明确的预期安全规则、适用版本、可信的正常对照及观测结果；没有边界差异或影响证据的，归到行为、加固或未覆盖，不列候选。实际出现安全异常时，区分源码推断和已观察事实，记录适用范围与不确定项，交人类专业人员判断；不做利用开发、复现或外部测试。应用密码仅在有具体的自有场景和明确的撤销规则时做防御评估，不因存在另一种凭据就继续加测试。无高价值候选时保持监督维护。身份状态不阻塞已授权防御，也不启动报告。未改正式 CISA、PR #5、四项监督排程和费用边界。
