# HackerOne 合规准备：公开规则对照与 Django 离线防御审查

核对日期：2026-11-29（UTC+8）。仅阅读公开规则，分析明确公开、许可可核对的 Django 发布源码。两个赏金项目仅作政策对照，Django 样本与两者均无关。不访问或测试候选目标资产；不扫描、生成利用代码、联系项目方、录入非公开研究材料或提交报告。平台资格和具体项目资格必须分别确认；当前没有对外动作。

## 一、公开赏金项目对照

| 对照 | 参与与赏金 | AI、自动化、保密 |
|---|---|---|
| GitHub | [公开赏金指引](https://bounty.github.com/rewards)：低至严重为 US$250/2,000/5,000/10,000，非保证；最终以已证明影响及项目判定为准。[项目公告](https://github.blog/security/next-chapter-restructuring-githubs-bug-bounty-program/)列出 Signal 门槛机制，当前确切阈值与个人资格未核实。 | [规则](https://bounty.github.com/rules)限项目授权资产与自有测试账户，禁止过量自动化，报告资料留在 HackerOne；其[报告质量规则](https://bounty.github.com/report-quality)允许使用 AI 或扫描结果作线索，但须人类验证。第三方 AI 和外部存储处理未公开材料不在本次许可范围内。 |
| Shopify | [官方项目说明](https://www.shopify.com/bugbounty/about)公布最高 US$200,000，并非一般支付额；[HackerOne 项目公开规则](https://hackerone.com/shopify?_sp=044bc47f-794c-4ab9-9147-315a72f7c4ca)要求使用 HackerOne 邮箱别名创建自有店铺，验证实际影响、按规则处理重复与披露。Signal 与账户资格仍待核实；不能以索引摘要作当前资格证明。 | 不得触及他人店铺。未找到清楚允许通用自动化或将未公开报告、附件交给第三方 AI 的条款。按未授权处理，不测试、不转存、不送审。 |

只复用已发布、许可可确定的信息。允许阅读公开政策或用 AI 辅助，不等于允许向第三方处理报告证据。[HackerOne 行为准则](https://www.hackerone.com/policies/code-of-conduct)要求人类专家实际调查、验证及确认。身份认证、Signal 是不同的提交条件；不由旧公告推断当下试用额度，也不通过表单消耗额度。

## 二、公开材料的实际防御审查

限定 Django 6.0 **发布快照**（非当前部署、非最新补丁判断）：[固定提交](https://github.com/django/django/tree/36b5f39d9372147f0e758f590e35ee2b2bc317dd)、[BSD 许可](https://github.com/django/django/blob/36b5f39d9372147f0e758f590e35ee2b2bc317dd/LICENSE)、[官方部署清单](https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/)、[系统检查参考](https://docs.djangoproject.com/en/6.0/ref/checks/)。许可随源核对，不在本记录复制源码。

- **E01** [项目生成模板](https://github.com/django/django/blob/36b5f39d9372147f0e758f590e35ee2b2bc317dd/django/conf/project_template/project_name/settings.py-tpl#L19-L50)：明示是开发配置，启用 DEBUG；ALLOWED_HOSTS 为空；密钥为模板占位，装载安全、会话、CSRF 中间件。以上是静态事实。
- **E02** [框架默认配置](https://github.com/django/django/blob/36b5f39d9372147f0e758f590e35ee2b2bc317dd/django/conf/global_settings.py)：Secure 会话与 CSRF cookie 默认关闭（L486、L568），HSTS 和应用层 HTTPS 重定向默认未启用（L660–664），生成模板没有覆写这些设置。
- **E03** [基础检查源码](https://github.com/django/django/blob/36b5f39d9372147f0e758f590e35ee2b2bc317dd/django/core/checks/security/base.py)、[CSRF 检查](https://github.com/django/django/blob/36b5f39d9372147f0e758f590e35ee2b2bc317dd/django/core/checks/security/csrf.py)、[会话检查](https://github.com/django/django/blob/36b5f39d9372147f0e758f590e35ee2b2bc317dd/django/core/checks/security/sessions.py)：审读检查代码，未运行 Django。若项目将开发配置带进生产，按官方清单审核 DEBUG、主机白名单、密钥来源、Secure cookie 和应用及代理的 HTTPS 强制。检查编号仅作静态条件对照，不记为运行观察。
- **证据不足**：没有实际部署配置、主机/代理策略、TLS 状态、真实 Cookie、密钥、可验证影响或专业签核。不存在可登记为已验证漏洞、可定级或可提交的事项。
- **排除误报**：模板占位不是泄露的密钥；空列表不等于通配所有主机；CSRF 中间件未缺失；框架自身未配置强制 HTTPS 不证明实际网站提供明文服务。公开框架模板不证明某个赏金项目用了它。

### 独立复核与执行证据

按 [V3 技能索引](../../docs/v3/skills-index.zh-CN.md)显式读取既有离线审查 Skill，复用其固定输入、完成状态和人工分流原则；仅复用流程，不重跑合成夹具。显式读取 evidence-handoff 并复用固定版本、摘要和证据编号；沿用既有报告工程，不新建模板或 Skill。自动发现未测。独立 Dot 审阅未收到主审结论，直接用固定源和官方清单复核；同意配置事实、条件性判断、实际部署未知及以上四条误报排除。不是专业人类签核，不是统计性误报率测试。

GitHub 连接器读取并以 Git blob 标识核对 6 份公开材料，Python 标准库离线核对字节、解析 5 份源码、执行 8 组静态断言，退出 0。未导入/执行被审代码、未启动 Web 服务或容器、无网络探测。首次尝试的外部计时命令在云端不存在，未执行检查；改用 Python 自带计时后成功一次。分析段 0.011 秒，进程峰值 RSS 11816 KiB；完整 AI 用时及平台额度成本未知，未启用新 Codex Cloud 运行、未新增服务或付费。材料 SHA-256：

- `LICENSE`: `b846415d1b514e9c1dff14a22deb906d794bc546ca6129f950a18cd091e2a669`
- `django/conf/project_template/project_name/settings.py-tpl`: `1b5576a51b0a9e9f1e0feabb6fc4972c7a1f9fcf574558e2473440b830f48d0a`
- `django/core/checks/security/base.py`: `45b89715e1cbbb4cd4dcf40413bb531e28164aacfc463a6f31a8eb9f78c634d6`
- `django/core/checks/security/csrf.py`: `866149e26f68c431b084301679d9ada6721841c23c3317207b50fa082a0e05b7`
- `django/core/checks/security/sessions.py`: `4326fddc225e4013392cb861aeaa2be0a409476b52a459254bea7b5a5b577077`
- `django/conf/global_settings.py`: `262568277af684baed934045b3eec6ab563ef4627ce972cdd252e79eea345606`

## 三、结项与续作条件

已实际验证的是从开放材料、版本与许可核对到防御解释和误报分流的过程；未验证真实部署影响、项目参与资格、第三方数据处理许可或赏金适用。无需人工审核模板误报，也不因身份审核而暂停公开资料准备。下一项仅在有明确决策价值时开展：对照能明确审核自有环境的项目政策，先核对第三方资料条款和人类职责；若出现需专业确认的具体事项，才交付中文决策卡。运行时数据、具体项目资产、主动验证、受限材料须另行授权；本次不提交。达到一份可复核公开样本、独立结论一致及双项目政策对照后关闭本批，不机械重复模板审查。四项监督排程和七天正式验收不变。
