# Independent re-review / 独立二轮复审

2026-11-29 UTC。沿用[首轮](independent-review.md)的八维、权重及 N/A 规则，复审只基于修订后的英文正文及其允许的固定证据，不因缺少现实部署或新实验而自动扣分。核对了三份正文 SHA-256、原始评分依据、修订后的精确代码锚点及官方 CWE 定义；未执行测试。报告分数表示可审阅性，非赏金、利用或正式定级结论。

| Category / 维度 | Weight | Django | Juice Shop | WordPress |
|---|---:|---:|---:|---:|
| Title and summary / 标题与摘要 | 10 | 9 | 9 | 10 |
| Technical description and root cause / 技术与根因 | 15 | 15 | 14 | 15 |
| Environment and conditions / 环境与前提 | 10 | 9 | 10 | 9 |
| Verification / 验证设计及结果 | 20 | 19 | 19 | 19 |
| Evidence / 证据指向性 | 15 | 15 | 14 | 14 |
| Impact / 有界影响 | 15 | 14 | 13 | 15 |
| CWE and severity / 分类和评级 | 10 | 10 | 10 | N/A |
| English clarity / 英文清晰度 | 5 | 5 | 5 | 5 |
| **Raw / 原始合计** | | **96/100** | **94/100** | **87/90** |
| **Normalized / 折算至百分制** | | **96.0** | **94.0** | **96.7** |
| **Change / 对比首轮** | | **+5.0** | **+9.0** | **+10.0** |

WordPress 分类与严重性仍不适用，87÷90×100，非额外扣分。Juice Shop 仅为编辑侧对象授权映射 CWE-862、另将创建侧归为独立身份来源问题，并说明为何不定级，正合本题要求；不要求强给数值。Django 区分厂商 Low 与自行映射 CWE-204。

### 01 · Django — revised-report SHA-256

`8f2ad417149b7f6bbcd02c568a26858a63019e27d33e85b62f1ff69bbd636d27`

- **已修订：**固定 Django 提交与表单/视图精确锚点；明确符合条件的合成账号与无匹配账号；把本地 mail substitute 产生的等价响应和正常完成流程分开；更正了数据库重载和 Django 密码校验的归属；增加单条日志、合成地址缺省及 SMTP 不适用的事实。官方历史低风险与 CWE 映射都清晰。
- **剩余限制：**标题本身仍显得普遍化，正文首句已妥当收窄。符合条件的具体筛选标准留在 E4，而不是正文；正文未给可主动回用的已归档运行器入口。对后台错误窗口的影响可在同一句列出前提，便于不用跨段读取。邮件正文、生产 SMTP、时序和生产日志不是本报告已覆盖范围。
- **Reviewer question:** What exact account eligibility conditions are relevant in this comparison, and why doesn't equality of status, redirect and final body establish timing equivalence?

### 02 · Juice Shop — revised-report SHA-256

`a130079e3dc1e736262ccdf06595cec2afb6ff3a07cf8a59bd3fce741142bc3d`

- **已修订：**摘要和正文清楚区分原版 ID-only 更新、首次编辑修补加入存储作者、最终补齐创建侧可信身份；修复差异当前精确行号能核对旧值、修改后值及原子条件。真实整站业务与 E4 模拟身份的组件层明确区分，第二位登录者准确描述为同角色的另一个账号。定级理由对当前训练材料适当。
- **剩余限制：**发现创建风险是整站源码审查的结果，宜避免“integration then showed”被读作已运行不安全创建。影响仍可把两条边界分别说清：错误作者会扭曲归属；没有所有权筛选则影响对象的修改完整性。正文未特意记录 E4 已验证而 E3 未验证的不存在/非所有者外部响应等价，避免读者自行合并两种证据。
- **Reviewer question:** Which findings were established by static before/after code, and which exact account identity and record invariants were independently observed under the patched application's real sign-in?

### 03 · WordPress — revised-report SHA-256

`79a8e8ca6a3ec2405ec8f5cca7ee359783b2e1438d8d00cd9332e7def0345dba`

- **已修订：**明确验证旧浏览器 302 的登录目的地，不将旧密码拒绝页的 200 当成通过；记下轮换后 1、重新登录 2、随后明确撤销 0 的时间顺序，钉住核心代码及归档示例，并明确当前密码相关状态验证、会话令牌验证和显式撤销是不同控制。标题、阴性结论与证据完全相容。
- **剩余限制：**可正文内关联 E1 的具体观测字段，并写明对照账号权限页面持续 200 / 会话记录始终为 1，便于独立读回。环境也可明确后台动作走受信任本地夹具而非浏览器后台验证操作本身。没有建议增加重复实验。
- **Reviewer question:** How do core cookie validation and explicit session-record revocation answer separate questions, and which evidence shows the unchanged control account?
