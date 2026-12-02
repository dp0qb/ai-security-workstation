# 2026-12-02 HackerOne 首轮执行中止及 WordPress 候选核对

- 原运行 ID：`01a234a1-58dc-7646-9648-f68172d5405f`。平台记录为安全限制导致的失败/中止；可读历史没有更细触发规则、判定细节或完整错误栈。没有证据表明是超时、网络故障、依赖或权限故障。未见独立子任务、真实目标测试或经验证的发现。不重试该操作。
- 12 月 2 日从 HackerOne 实际网页只读重核 [WordPress 项目政策](https://hackerone.com/wordpress?type=team)和[资产范围](https://hackerone.com/wordpress/policy_scopes)：要求过去一年 Signal 至少 1.0，低于门槛有试用报告机制；未查个人 Signal/试用资格，未开提交表单。
- WP-CLI 的公开 GitHub 组织代码标为 Source code / In scope / Eligible，Critical 为最高可评等级，非个案评级。主仓库及随发行包提供的命令仓库优先；必须有真实的安全边界跨越并符合[官方威胁模型](https://make.wordpress.org/cli/handbook/contributions/security-vulnerability-reporting/)。页面列项目最低赏金 10 美元、平均 150 美元、最高赏金区间 600 到 25,000 美元；均非 WP-CLI 专属报价或承诺。
- 项目允许 AI 辅助研究及写作，要求披露所用工具和 AI 撰写程度，人工核实并负责，不收未经验证的自动报告。没有看到把未公开证据交给第三方 AI 的明确许可；不据一般 AI 规则推定授权。
- 仍为候选，无须批准公开政策和防御证据复核。拟参与时由所有者先看账户 Signal/试用资格；如涉及真实资产互动或未公开材料，分别提前确认范围和处理授权。没有提交、联系、改排程或改架构。独立防御后续见同日的 npm 证据复核（固定提交 `21c3a5ec39ffc2f32f0fbb72aa5f227610d3020c`）。
