# 官方规范索引

查阅：2026-11-29（UTC）。下表是内部控制映射，不复制原文例子；每次真实移交必须重新核对实际项目。找不到适用项目规则、有冲突或变更无法确认时保持暂停。

|官方来源|范围与政策差异|内部检查|
|---|---|---|
|[Quality Reports](https://docs.hackerone.com/en/articles/8475116-quality-reports)（页面日期 2025-02-05）|跨项目的写作指导，不等于授权；补救建议有用但不是必须项。|短标题、明示预期与观察、可追溯证据、有限影响、查范围和重复。无仅凭视频或孤立证据的漏洞结论。|
|[Submitting Reports](https://docs.hackerone.com/en/articles/8473994-submitting-reports)（2026-09-14）|报告界面和字段。自 2026-09-21，所有新旧 BBP、VDP 与 Challenge 项目默认在提交时要求严重度；项目可退出或选择所接受的方法，并可设定制必填字段。|在实际表单核版，不猜 CVSS；必填而证据不足则搁置。适用时只用授权平台原生附件，不用公开视频链接。|
|[社区 Code of Conduct](https://www.hackerone.com/policies/code-of-conduct)（按当日查阅）|平台行为、AI 使用与报告准确性要求；项目可添加更严格限制。Hackbot 部分明确要求人类专家调查、验证、确认；本项目对所有真实移交都要求这道独立人工门槛。|记录 AI 的参与程度和人工验证，核安全限制；拒绝虚构、夸大和未核报告。不自动提交或披露。|
|[Core Ineligible Findings](https://docs.hackerone.com/en/articles/8494488-core-ineligible-findings)（2025-05-19）|主要适用 Spot Checks、Challenges、赏金和 VDP；渗透测试用具体交战规则。少数例外需明确影响及适用项目文字，不能自行推断许可。|区分纯加固、理论主张与已证实影响；查是否有书面例外；不是测试授权清单。|
|[Detailed Platform Standards](https://docs.hackerone.com/en/articles/8369826-detailed-platform-standards)（2026-01-21）|为项目评级及奖励提供标准；项目可能退出或披露不同规则，已登记例外影响评估。奖励不是本工具的判断。|记录采用状态、例外来源、覆盖范围；区分相同修复的内部候选与新增影响；不可宣称平台重复或承诺奖励。|
|[MITRE CWE 映射指南](https://cwe.mitre.org/documents/cwe_usage/guidance.html)；[FIRST CVSS v4.0](https://www.first.org/cvss/specification-document)|技术分类与评分参考，不取代项目允许的版本/规则。|CWE 只用证实根因、核映射状态；没有支持则写暂缓。CVSS 记录实际版本、向量、分值、各项证据与环境/项目差异，不确定不猜。|

## 公开已披露结构参考

HackerOne 官方[有限披露说明](https://docs.hackerone.com/en/articles/8520035-limiting-disclosed-information)和[历史说明与截图](https://www.hackerone.com/blog/public-disclosure-right-you)用 Shopify [报告 #64164](https://hackerone.com/reports/64164)说明摘要与活动时间线可见、评论和附件隐藏。直接报告页的文本读取只返回 JavaScript 提示，结构来自平台出版的公开说明，不宣称读到全文。借鉴可独立理解的摘要、分开受控附件与时间线；没有保存技术内容、评估该项目或运行步骤。有限披露不等于原报告信息完整，也不表示他人可以复制其材料。

## 2026-11-29 编辑更新

由 [HackerOne 2026-09 更新记录](https://docs.hackerone.com/en/articles/16886667-september-2026-changelog)、[提交设置](https://docs.hackerone.com/en/articles/8505298-submission-requirements)与[黑客端严重度说明](https://docs.hackerone.com/en/articles/8475343-severity)交叉核实：项目可选 CVSS 3.1、HackerOne CVSS 3.0、CVSS 4.0 或手工评级。实际采用方法以项目规则及表单为准；项目退出默认要求才可省略。不可把内部非漏洞的 N/A 或候选的 Pending 当成平台必填答案；无法证实的评级继续搁置，历史厂商评级不移植为新案例评分。

[《提交后指南》](https://docs.hackerone.com/en/articles/15518592-post-submission-guide)、[《Report Assistant》](https://docs.hackerone.com/en/articles/12648472-report-assistant)、[Google 质量框架](https://bughunters.google.com/blog/level-up-your-reports-introducing-our-updated-report-quality-framework)和两例公开报告的限界写法收录在[专业写作资料](writing-practice/WRITING-NOTES.zh-CN.md)；它们不构成第三方工具上传、对外沟通或提交授权。
