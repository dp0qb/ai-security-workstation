# HackerOne 开源试点：项目选择决策卡（仅公开政策留档）

核对日期：2026-11-29（UTC+8）。在 HackerOne 云端登录会话中只读核对公开政策和 Scope。此文件不保存账户身份状态、凭据、个人信息及截图。账户门槛需另在私下交流；没有打开提交表单、主动测试、构造利用、处理受限研究材料、对外联系或部署环境。

- **首选候选 WordPress / WP-CLI**：[实时范围](https://hackerone.com/wordpress/policy_scopes?type=team)把 WP-CLI 标为 Source code、In scope、Eligible，Critical 是该资产上限而非个案评级。范围涵盖官方组织代码，主仓库及随产品分发的命令仓库是政策所列重点；第三方插件不自动纳入。[项目政策](https://hackerone.com/wordpress?type=team)显示过去一年 Signal ≥ 1.0，低于阈值有试用机制，但未核对个人资格或额度。政策明确允许 AI 辅助研究与报告，要求披露使用的工具和 AI 撰写程度，拒绝未经核实的自动化报告。可用现有工作站审阅可公开且许可明确的材料；[WP-CLI 手册](https://make.wordpress.org/cli/handbook/contributions/security-vulnerability-reporting/)的 CLI 信任边界必须由具体事项的专业人员确认。未验证完整 PHP/WordPress 运行环境。
- **备选 GitLab**：[实时范围](https://hackerone.com/gitlab/policy_scopes)明确列 gitlab-org/gitlab 为 Source code、In scope、Eligible；[项目政策](https://hackerone.com/gitlab?type=team)同样显示过去一年 Signal ≥ 1.0，政策注明试用机制而非对个体保证。GitLab 推荐自有本地 GDK/独立实例，要求可核验的自有安装证据，不接受未经核实的自动化结果。项目页面要求视频留在报告，不能在披露前放到公开平台。未找到明确允许外部 AI 处理未公开资料的条款。当前工作站可做公开材料离线审核；GDK 的资源兼容性无实证，不扩大容器负载。
- **排除 Mozilla Web**：[实时范围页](https://hackerone.com/mozilla/policy_scopes)明确写明暂停接收新报告。仍可看见赏金资产表、政策显示 Signal ≥ 1.0，但不代表当前可参加。只涉及 Web 计划，不外推到 Firefox 客户端计划。

两项候选均未核实未公开研究资料的第三方云处理许可。只给 AI 公开政策、依法获准的公开材料及不含敏感数据的示例；未公开证据不放 Dot、GPT、Codex Cloud 或私有 GitHub。项目本身允许 AI 或本地评估不代替具体活动及数据处理授权。人工需在具体任务上确认范围、具备对应组件能力、亲自审证、调查和验证实际影响，并最终签核。AI 可协助公开规则梳理、已获准材料的离线防御分析、证据分类和报告质检。无待签核的研究发现，不安排考试。

决定：候选名单收敛，不激活真实研究；账户审核通过后再只读确认首选项目提交资格，未获准的材料及活动保持停止。没有新增开发任务、服务或排程；精确用量未知。正式分支及七天验收不变。