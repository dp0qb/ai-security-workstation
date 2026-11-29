# 专业英文报告：编辑规则与公开案例

本轮扩展既有报告工程，不替换模板、分流规则或人审门槛。完整内部档保存固定版本、材料来源、原始运行回执、环境差异和不确定项；面向审核的英文短报告只放结论、关键因果、环境和前置条件、最小已验证记录、证据索引、实际影响及修复。缩短材料不能抹去限定条件或把内部练习写成可提交。

## 官方依据

- [Quality Reports](https://docs.hackerone.com/en/articles/8475116-quality-reports)和[Submitting Reports](https://docs.hackerone.com/en/articles/8473994-submitting-reports)：具体标题、必要环境与前提、可核对的观察和有界影响；在实际提交前另核该项目定制字段和许可。
- [Post-Submission Guide](https://docs.hackerone.com/en/articles/15518592-post-submission-guide)：答复具体问题，明确验证状态和仍缺材料，不把可能性升级为已证实。此次只是内部问答模拟。
- [Report Assistant](https://docs.hackerone.com/en/articles/12648472-report-assistant)是可选辅助检查，不是独立人审、政策豁免或提交授权；本次不上传内容、不调用它。
- [Google 的报告质量框架](https://bughunters.google.com/blog/level-up-your-reports-introducing-our-updated-report-quality-framework)借鉴其证据、影响、产品信息和有效沟通维度；它不是 HackerOne 的共同评分、适用范围或赏金额规则。

## 两个历史报告值得复用的做法

|公开记录|有证据的表达|不可外推|
|---|---|---|
|[WordPress #3893632](https://hackerone.com/reports/3893632)|标题同时限定数据字段、行为和组件；区分公开前提、原缺口和修补后观察；厂商确认 SCF 6.9.3 修复，报告者确认复测。写影响时用确切数据类型，不把标题与标识符外泄写成全文泄露。|不执行或复制历史步骤。确认或获得赏金不证明金额或其它项目同样接受。|
|[Nextcloud #2705507](https://hackerone.com/reports/2705507)|团队公开摘要链接[厂商公告](https://github.com/nextcloud/security-advisories/security/advisories/GHSA-rgvc-xr2w-qq45)。把可见的共享元数据和业务表内容区分开，引用可见修复版本与解决状态。适合借鉴“短结论加权威证据”，不需要将整个内部过程放到正文。|这是有限披露；没有看到的复现过程和真实数据范围不能补写。|

## 现场编辑实例

- 写 “The two fixtures returned identical public responses under the tested delivery failure”，不写“the fix prevents all enumeration”；没人做时序或生产验证。
- 写 “The non-owner received 404 and the record was unchanged on readback”，不只写“No change occurred”或含糊的 “Access was secure”。
- 写 “The session record remained, but the old client no longer had authenticated access”，不把存储条目写成会话可用。
- 标题/摘要先写结论与范围，正文靠编号的证据解释；内部完整档留在批准位置。严重度区分历史厂商评级、当前待评、无漏洞不适用。未知不报零，也不把理论部署评分当事实。
