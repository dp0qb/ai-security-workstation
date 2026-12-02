# HackerOne 公开源码项目首轮筛选（2026-12-02，UTC+8）

来源：[官方目录](https://hackerone.com/directory/programs)，按 Active program、Offers bounties、Source Code 筛选，再读项目页和资产表。官方项目页优先于目录的赏金标记或历史统计。只核对规则与公开资料，未打开报告提交表单、重新调查账户资格、访问任何目标资产或启动测试。各数字为项目规则，不是实际到账或个人资格承诺。

| 项目 | 过去一年 Signal | 源码范围、赏金与环境 | AI、证据与取舍 |
|---|---:|---|---|
| [Automattic / WooCommerce](https://hackerone.com/automattic) · [范围](https://hackerone.com/automattic/policy_scopes) | 0.0 | WooCommerce 插件 In scope / Eligible；WordPress Core 不走这一路径。项目赏金表低级自 100 美元起，非该资产保底。[WooCommerce 测试文档](https://developer.woocommerce.com/docs/contribution/testing/)推荐本地 wp-env，PHP 测试及 Playwright 分开；已有 PHP/WordPress 可复用，不把旧 SQLite 结果当作 WooCommerce 实测。 | 项目页未看到对第三方 AI 处理未公开证据的明确许可；WooCommerce 要求通过 HackerOne 私密报告。首选公开补丁与修补后的正常回归，不采用真实店铺、付款或客户资料。 |
| [Matomo](https://hackerone.com/matomo) · [范围](https://hackerone.com/matomo/policy_scopes) | 1.0 | 核心和列明的官方插件 In scope / Eligible；要求典型受支持部署；本轮项目等级表 333 / 777 / 1,777 / 13,000 美元。可自建，需 PHP + MySQL/MariaDB，不沿用 SQLite。 | 未人工验证的 AI/自动化产出无效；单独代码分析不足。未确认第三方处理许可。PHP 技术备选。 |
| [Kubernetes](https://hackerone.com/kubernetes?type=team) · [范围](https://hackerone.com/kubernetes/policy_scopes) | −1.0，并非关闭 | 核心仓库 In scope / Eligible；政策区分资产等级，列出 100–10,000 美元的 Tier 表；重点为受支持的最近三代稳定版。涉及关联行为时需要自有 Linux 测试集群，不预设当前可部署。 | 要求可核证报告；公开项目页未确认单独的 AI 或第三方数据许可。供应链知识可用，但 Go/集群成本较高。 |
| [Omarchy](https://hackerone.com/omarchy?type=team) · [范围](https://hackerone.com/omarchy/policy_scopes) | 0.0 | 官方源码仓库 In scope / Eligible；上游依赖问题不付赏，提交按当前默认分支核对；表列中/高/严重 250/750/1,500 美元。系统级环境应与日常工作站分开，未验证可运行。 | 未人工验证的 AI 结果不合格；未经书面同意不能把项目或漏洞资料交给第三方。因环境和保密要求暂后排。 |
| [GitLab](https://hackerone.com/gitlab) · [范围](https://hackerone.com/gitlab/policy_scopes) | 1.0 | 主仓库、Runner、Pages 等单列源码 In scope / Eligible；基础奖励依资产和影响区分，项目表列 100–35,000 美元。应使用自有 GitLab 实例；工作站已有 Vue、PostgreSQL 相关经验，GitLab Rails 栈仍需独立环境。 | 要求自有实例的可核证截图、视频或日志，不接受低质量 AI 生成结论；客户实例不在范围；未确认第三方资料许可。保留备选。 |
| [Northern.tech](https://hackerone.com/northerntechhq?type=team) · [范围](https://hackerone.com/northerntechhq/policy_scopes) | 4.0 | Mender Server、Mender Client 和 CFEngine Core 列为可奖源码；Mender 托管生产站标为范围外。项目通用表 200–3,000 美元。自有测试需区分开源和企业/托管特性。 | 明确反对 AI 幻觉、未验证命令和冗长生成报告，未确认第三方资料许可。供应链契合，因门槛及环境暂后排。 |
| [WordPress / WP-CLI](https://hackerone.com/wordpress?type=team) · [范围](https://hackerone.com/wordpress/policy_scopes) | 1.0 | WP-CLI 官方源码 In scope / Eligible；既有隔离环境与 Phar 证据保留。 | 账户本人已确认 WordPress trial，不重查；AI 使用须披露且人工核验。没有为消耗试用机会而安排研究，回到候选队列。 |

**剔除：** [Nextcloud](https://hackerone.com/nextcloud) 尽管目录显示历史赏金，但目前项目页明确暂停现金奖励，新提交不支付；[Discourse](https://hackerone.com/discourse) 的 [项目方公告](https://blog.discourse.org/2026/04/discourse-is-not-going-closed-source/)和当前项目页均说明赏金暂停。二者可做公开防御资料，不列现行付费方向。Django Core 不从 HackerOne 接收新报告；不把历史项目当现行入口。

**门槛和资料：** 未在上述七个付费方向中核实 Signal 为 Off；0.0 和 −1.0 都不是 Off。现有身份与年龄确认不变；不打开其他项目提交页，不假定试用配额或实际个人资格。值低于门槛的试用规则可能共享额度，详见[平台官方说明](https://docs.hackerone.com/en/articles/8505319-signal-requirements)。第三方 AI 仅用公开政策、官方已发布修补材料或自造数据。项目规则中的复现要求是人类审核/提交标准，不是本站代做漏洞利用或外测的授权。

**第一项独立防御核对（文档，已完成）：** [WooCommerce 11.3.1 公告](https://developer.woocommerce.com/2026/11/19/woocommerce-11-3-1/)把带凭据的跨源 Store API 请求和不使用浏览器登录 Cookie 的购物车令牌路径区别对待；前者的新要求不能机械套到后者。[测试文档](https://developer.woocommerce.com/docs/contribution/testing/)把 PHP 单测与 Playwright 的 API / E2E 回归分开。故下一项只对已经修补的版本，用自造店铺数据做本地正常业务回归，独立记录登录购物和非登录购物路径；不运行旧漏洞路径、不启用真支付或邮件。尚未部署、运行或发现新漏洞。每个方向先限定一个问题；无法形成可核查的防御证据，记录原因并切换，不为单一项目重复版本/摘要核验。

### WooCommerce：最小回归输入与证据类型

[11.3.1 官方发行附件](https://github.com/woocommerce/woocommerce/releases/expanded_assets/11.3.1)有单独的可安装 `woocommerce.zip`（页面约 16.1 MB，公布 SHA-256：`8fe15ed36796eefd8aebc84363520ea10b95e034071353ba3e4773333f09f278`），不是源码 ZIP。本轮确认的是附件记录，未下载后复算。该补丁的[固定插件头](https://github.com/woocommerce/woocommerce/blob/89153b67a27a0bcbf983d4ffd020a86f90e493ec/plugins/woocommerce/woocommerce.php)标 WordPress ≥ 7.0、PHP ≥ 7.4。若有现成的一次性 WordPress + MySQL/MariaDB 环境，用固定官方插件包即可，不为单个正常流程重建 Node/pnpm 全量编译环境，也不把此前 SQLite 结果当作 WooCommerce 结果。[上游完整 E2E 配置](https://github.com/woocommerce/woocommerce/blob/89153b67a27a0bcbf983d4ffd020a86f90e493ec/plugins/woocommerce/.wp-env.e2e.json)包含未固定的核心与扩展输入，本次不直接照搬。

[Playwright APIRequestContext](https://playwright.dev/docs/api/class-apirequestcontext)可与浏览器上下文共用 Cookie，但仍是独立 HTTP 客户端；它的结果只能支持服务端结论，不能代替真实页面的浏览器观测。未开始运行时实验或改变项目状态。后续若要部署，先确认所用版本仍受支持且已修补；11.3.1 是这份公开补丁证据的固定参考，不声称是最新发布。
