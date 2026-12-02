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

## WP-CLI 3.0.1：官方 Phar 实物核验（2026-12-02）

[上游热修说明](https://make.wordpress.org/cli/2026/12/01/wp-cli-v3-0-1-release-notes/)确认 3.0.1 修复了 3.0.0 在旧本地包存在时的自动加载优先级回归，并更新 `package-command` 至 v3.1.1。GitHub `releases/latest` 复核为 v3.0.1。保留上述 3.0.0 源码结论及 2.12.0 历史实测，不外推为新版运行结果。

- **实际字节：** [固定官方 stable Phar](https://github.com/wp-cli/builds/blob/672245668a910934fede8276e53a45be43ffc99f/phar/wp-cli.phar) 5,828,830 字节；SHA-256 `9fa301a5a49818abc77f5a0c70656978487cefc53150c1abc3ac2562d733a161` 匹配[版本化附件](https://github.com/wp-cli/wp-cli/releases/expanded_assets/v3.0.1)，SHA-512 `1483f4d6e463633adf961044b8dee3d231e74a5b44351cc37705ae42d48314262bd8f026218347211fab8b515d270f678d9665b97359de90c050403c70b6b66d` 匹配[官方校验文件](https://github.com/wp-cli/builds/blob/672245668a910934fede8276e53a45be43ffc99f/phar/wp-cli.phar.sha512)。分离签名和校验文件本身的 SHA-256 也与版本化附件记录一致。
- **签名：** 只读解析 OpenPGP v4，用 RSA/SHA-512 核验[分离签名](https://github.com/wp-cli/builds/blob/672245668a910934fede8276e53a45be43ffc99f/phar/wp-cli.phar.asc)，重新计算公钥指纹，匹配[官方指纹](https://make.wordpress.org/cli/handbook/guides/verifying-downloads/) `63AF7AA15067C05616FDDD88A3A2E8F226F0BC06`。原件通过，改动 1 字节的对照未通过。没有运行 GnuPG，也没有完整评估密钥状态或验证历史构建流程。
- **实际成员：** 未执行 PHP，解析原件 Phar 清单得到 953 个条目，内置版本 `3.0.1`。`COMPOSER_VERSIONS` 没有 `package-command`，实物 `vendor/wp-cli/package-command/` 却有 6 个文件，全部按长度和 SHA-256 匹配[锁定源码](https://github.com/wp-cli/package-command/tree/6487f3a671701f96876035bbf50023401b164985)。下列文件名相对于该目录：
- `package-command.php` · 302 bytes · `acb4e1a49cdb36c79ab4f67331f3e08916db24b778a5681734afbf4ebd5c937c`
- `src/WP_CLI/JsonManipulator.php` · 21885 bytes · `f2d0c4bf01886d752a12906e138bb472e7191cab41c52028de83918e23e81311`
- `src/WP_CLI/Package/ComposerPhar.php` · 10774 bytes · `1171909a95684275440daeb8189c42a0b15f11a8fd78b62ca3e6382f3fbdd600`
- `src/WP_CLI/Package/PackageIndex.php` · 2182 bytes · `9b710e5e78eae2df21b740da9a4d50c630696aa7c3b7f9c0dde7c279e21bc1f1`
- `src/WP_CLI/Package/InstalledPackages.php` · 4708 bytes · `794c0bc647d35abbffffe9360677c526f9497b47608a9e19e137afd6441fdc28`
- `src/Package_Command.php` · 66534 bytes · `66a86ea7d64d5c6aa49b68fe23b0674a112c6051a0b89fd4557d38189b706d24`

这是发布物及清单覆盖范围的验证，不是运行时回归、漏洞发现或报告提交。未访问目标资产；未重新核查账户资格。
