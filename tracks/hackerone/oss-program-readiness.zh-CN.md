# 与 HackerOne 实际项目关联的公开材料审查

查阅：2026-11-29（UTC+8）。仅处理官方公开政策、仓库声明和正式发布元数据；不以目标弱点或攻击便利性排序。不登录、不访问任何候选资产、不扫描、不中转受限资料，不构造利用或提交报告。开源许可、项目授权、账户资格和研究材料处理许可分别判断。

## 项目预筛

| 项目 | 开源对应与公开赏金 | 代码审查及数据边界 | 当前结论 |
|---|---|---|---|
| WordPress / WP-CLI | [WP-CLI 安全手册](https://make.wordpress.org/cli/handbook/contributions/security-vulnerability-reporting/)明确有效报告可能获 HackerOne 赏金；[WP-CLI 仓库安全政策](https://github.com/wp-cli/wp-cli/security/policy)明确指向 [WordPress HackerOne 项目](https://hackerone.com/wordpress)。这是具体仓库关系，不将其他插件、主题或托管服务纳入。 | 开源许可已核对，且官方手册明确描述 CLI 的信任边界、受支持配置及排除条件。未核实当前实时资产行、Signal 数值或项目对第三方 AI 处理未公开证据的许可；目前只能使用已公开、许可明确的资料作防御审查。 | **优先做公开材料准备，不是确认可提交或激活研究。** 普通配置加固不算产品漏洞。已有云工具可读官方资料并离线核验；未验证完整 PHP/WordPress 运行环境。 |
| GitLab | [官方披露页](https://about.gitlab.com/security/disclosure/)指向 [HackerOne 项目](https://hackerone.com/gitlab)；[官方赏金处理流程](https://handbook.gitlab.com/handbook/security/product-security/psirt/runbooks/hackerone-process/)说明 GitLab 审核和按影响评级、决定赏金。[社区版官方源](https://gitlab.com/gitlab-org/gitlab-foss)与 GitLab.com、企业版和其他组件须分别匹配。 | [官方政策更新](https://about.gitlab.com/blog/gitlab-bug-bounty-program-policy-updates/)明确建议多数研究走本地 GDK；这不是对云端主动测试或向第三方传输资料的许可。[官方披露页](https://about.gitlab.com/security/disclosure/)描述修复发布后的协调披露安排。当前具体资产行、Signal 和第三方 AI 处理许可未核实。 | 保留备选。可先做公开规则和防御文档；现有容器逐容器限额没有实证，不部署 GDK。潜在人工负责人需要懂对应版本、组件及证据边界，不预设已胜任。 |
| Mozilla Web | [官方 FAQ](https://www.mozilla.org/en-US/security/bug-bounty/faq-webapp/)鼓励读开源代码或在自有环境运行，只有部分服务有现金奖励，[官网明确委托当前 HackerOne Scope 作准](https://www.mozilla.org/en-US/security/bug-bounty/web-eligible-sites/)。 | 官方要求避免生产自动化，尚未核实某一仓库与当前可付赏金资产行的一一对应、Signal、以及未公开资料的处理许可。只作政策备选。 | 不读应用代码，不把 Firefox 客户端计划与 Web 计划混为一谈。 |

[HackerOne Signal 规则](https://docs.hackerone.com/en/articles/8474047-restricted-from-submissions)：Signal 与平台身份审核是不同条件，不推断当前账户资格、阈值或试用额度。通用 [AI 行为准则](https://www.hackerone.com/policies/code-of-conduct)不能替代项目同意；不处理未公开报告、日志、截图、待修复结论或其他受限材料。WordPress 自身采用 AI 协助审核不是对研究人员外传资料的许可。部分平台政策页在公开检索中只返回前端页面框架，未把它们视为核验结果；门槛未知不等于没有门槛。

## 针对 WP-CLI 的离线防御结论：发布证据在什么情况下成立

- **E01 配置与范围事实：** 在 [v2.12.0 对应提交](https://github.com/wp-cli/wp-cli/tree/03d30d4138d12b4bffd8b507b82e56e129e0523f)独立定位 [仓库安全声明](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/.github/SECURITY.md)、[许可](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/LICENSE)和 [README](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/README.md)，核对三份文件的 Git blob。仓库明确指向 WordPress 的 HackerOne 项目；许可为 MIT。这不等于个人提交资格，也不代表整个发布链均符合赏金范围。
- **E02 可观察发布事实：** [v2.12.0 公开发布](https://github.com/wp-cli/wp-cli/releases/tag/v2.12.0)的 GitHub 元数据列出 PHAR（7142777 字节，声明摘要 `sha256:ce34ddd838f7351d6759068d09793f26755463b4a4610a5a5c0a97b68220d85c`）、分离签名和 SHA-256 附件。只读了元数据，没有下载或执行 PHAR。尝试读取公开校验文本时连接器返回 404，网页检索无法读取重定向；不重复尝试、不记录签名重定向中的 URL 参数。本轮未核对实际二进制摘要或签名，不把 GitHub 提交的验证标志当成 PHAR 的签名。
- **E03 加固建议：** [官方发布验证指南](https://make.wordpress.org/cli/handbook/guides/verifying-downloads/)明确区分文件完整性与发布者真实性。对自有部署，核对来自受信任渠道的签名公钥和分离签名；校验和只能支持文件与声明相符，不能代替签名。管理员按最小权限运行。若签名和主体无法验证，则暂缓安装。
- **潜在风险（条件性）：** 如果自有更新流程只依赖未绑定可信发布者的校验值，就不能据此证明文件来源。未检查任何真实更新流程；没有证据支持篡改、密钥泄露、签名绕过、产品漏洞或 CVSS 评级。无需人工审核或提交。

## 工具与结束条件

用 GitHub 连接器、官方网页和云端 Python 标准库；按已有 evidence-handoff 的固定版本和证据分离原则显式使用，并复用报告工程分流。3/3 Git blob 一致，元数据字段和哈希格式核验退出 0；分析段 0.0004 秒，峰值 RSS 8960 KiB。端到端 AI 时间与额度成本未知，未启动新 Codex Cloud 任务，不安装依赖，无新服务或新增费用。此轮完成一个与实际项目关联的非敏感防御成果，停止同类发布元数据重复演练。下一项可并行处理的工作是由现有监督工作流在发现明确的证据或政策变化后核对目标资产行及数据处理条款；不因身份审核停掉已获准的公开材料工作，也不推进到未获准的研究。确需人工时，由用户按具体事项判断能否承担专业工作；实际调查、影响验证与最终签核不能以 AI 一致性代替。正式分支、排程和七天验收不变。
