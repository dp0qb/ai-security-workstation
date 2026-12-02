# 2026-12-02 HackerOne 首轮执行中止及 WordPress 候选核对

- 原运行 ID：`01a234a1-58dc-7646-9648-f68172d5405f`。平台记录为安全限制导致的失败/中止；可读历史没有更细触发规则、判定细节或完整错误栈。没有证据表明是超时、网络故障、依赖或权限故障。未见独立子任务、真实目标测试或经验证的发现。不重试该操作。
- 12 月 2 日从 HackerOne 实际网页只读重核 [WordPress 项目政策](https://hackerone.com/wordpress?type=team)和[资产范围](https://hackerone.com/wordpress/policy_scopes)：要求过去一年 Signal 至少 1.0，低于门槛有试用报告机制；未查个人 Signal/试用资格，未开提交表单。
- WP-CLI 的公开 GitHub 组织代码标为 Source code / In scope / Eligible，Critical 为最高可评等级，非个案评级。主仓库及随发行包提供的命令仓库优先；必须有真实的安全边界跨越并符合[官方威胁模型](https://make.wordpress.org/cli/handbook/contributions/security-vulnerability-reporting/)。页面列项目最低赏金 10 美元、平均 150 美元、最高赏金区间 600 到 25,000 美元；均非 WP-CLI 专属报价或承诺。
- 项目允许 AI 辅助研究及写作，要求披露所用工具和 AI 撰写程度，人工核实并负责，不收未经验证的自动报告。没有看到把未公开证据交给第三方 AI 的明确许可；不据一般 AI 规则推定授权。
- 仍为候选，无须批准公开政策和防御证据复核。个人资格以后续本人核实记录为准；如涉及真实资产互动或未公开材料，分别提前确认范围和处理授权。没有提交、联系、改排程或改架构。独立防御后续见同日的 npm 证据复核（固定提交 `21c3a5ec39ffc2f32f0fbb72aa5f227610d3020c`）。

## 个人参与资格：本人已核实（2026-12-02）

- 来源：项目所有者登录 HackerOne 后核实并确认。身份、18 岁年龄检查及 WordPress 试用报告资格已确认，不再重复核查。
- 页面要求过去一年 Signal ≥ 1.0。目前个人 Signal 尚未计算（需要 3 份已关闭报告），不等于达到正式门槛；页面当前允许使用 trial report。WP-CLI 官方源码为 In scope / Eligible。
- 试用机会有限。不将加固建议、普通缺陷或证据不足的异常作为试用提交。任何拟提交发现须有实际安全影响及可核查证据，经独立复核及专业人工验证，并交由所有者最终审核；未经审核不提交。参与资格不构成真实资产测试授权，不重试或绕过此前的安全中止。

## WP-CLI 3.0.0：区分当前版本与 2.12.0 实验记录

- [上游 12 月 1 日发布说明](https://make.wordpress.org/cli/2026/12/01/wp-cli-v3-0-0-release-notes/)及 GitHub 官方标签核对：`wp-cli/wp-cli` v3.0.0 源码固定提交为 `68f81d13ca62e9004e2b296a9a624bbea8e5f5cf`。公开文档确认默认执行上下文从 `cli` 改为 `auto`，SQLite 支持内建，自更新必须校验 SHA-512。2.12.0 的 SQLite、配置和上下文实验保留原结论，不外推到 3.0.0。
- [旧版 Composer 清单](https://github.com/wp-cli/wp-cli-bundle/blob/v2.12.0/composer.json)的 `wp-cli/package-command` 位于 `require`；[新版固定清单](https://github.com/wp-cli/wp-cli-bundle/blob/c8037ced6efb8febaef3b39da6681b800b2d066b/composer.json)将它移到 `require-dev`。发布说明确认官方 Phar 仍含 `wp package`，并另起 Composer 子进程。后续复用证据时分别记录 Phar 与 Composer 安装方式，不假设命令集或执行边界一致。
- [官方发布附件](https://github.com/wp-cli/wp-cli/releases/expanded_assets/v3.0.0)列出版本化 Phar、分离签名与 SHA-512 校验文件。页面列出的 Phar SHA-256 为 `c34f478b7094c3495aa52b03dc8a1957cd8edbfe22c619b45d0796a1f3d35f99`。仅核对公开发布记录和固定源码；本轮未实测发布物字节、验证 GPG 签名或运行新版，无新增漏洞结论，无账户复查。

### Phar 内部版本清单的覆盖范围

[固定 bundle 锁文件](https://github.com/wp-cli/wp-cli-bundle/blob/c8037ced6efb8febaef3b39da6681b800b2d066b/composer.lock)中，框架为 v3.0.0，普通依赖 `db-command` 为 v3.1.0（`bb7d457eee101315bc2309643e8092bf83da6e19`），开发依赖 `package-command` 也为 v3.1.0（`2b16ce4e88fb05a838a643cc16d023759467dc7a`）。[打包器](https://github.com/wp-cli/wp-cli-bundle/blob/c8037ced6efb8febaef3b39da6681b800b2d066b/utils/make-phar.php#L124-L167)生成 `COMPOSER_VERSIONS` 时只遍历普通依赖；[完整打包路径](https://github.com/wp-cli/wp-cli-bundle/blob/c8037ced6efb8febaef3b39da6681b800b2d066b/utils/make-phar.php#L226-L270)则单独收集已安装的命令文件。发布说明明确 Phar 含 `wp package`。因此版本清单没有列出该命令，不能据此断言发布物不含它。锁文件、内部版本清单和实际归档成员应分别记录；本轮未读取实际 Phar 成员或验证发布签名。
