# Independent report review / 独立首轮审阅

2026-11-29 UTC。只读三份英文正文及其允许的固定证据。核对 Django E1–E2 上游公告与补丁，E3–E4 归档结果与源码锚点；Juice Shop E1–E4 的归档实际过程、差异与测试证据；WordPress E1–E2 的 HTTP、业务状态和核心源码索引。未运行测试，未写 GitHub。分数衡量报告可审阅性，不是漏洞定级决定。链接里的解释不能自动视为正文已说清。

| Category / 维度 | Weight | Django | Juice Shop | WordPress |
|---|---:|---:|---:|---:|
| Title and summary / 标题与摘要 | 10 | 9 | 8 | 9 |
| Technical description and root cause / 技术与根因 | 15 | 14 | 11 | 10 |
| Environment and conditions / 环境与前提 | 10 | 8 | 9 | 9 |
| Verification / 验证设计及结果 | 20 | 18 | 18 | 18 |
| Evidence / 证据指向性 | 15 | 13 | 13 | 13 |
| Impact / 有界影响 | 15 | 14 | 12 | 14 |
| CWE and severity / 分类和评级 | 10 | 10 | 9 | N/A |
| English clarity / 英文清晰度 | 5 | 5 | 5 | 5 |
| **Raw / 原始合计** | | **91/100** | **85/100** | **78/90** |
| **Normalized / 折算至百分制** | | **91.0** | **85.0** | **86.7** |

N/A handling / 分母说明：WordPress 为有依据的阴性结论，不应分配 CWE 或严重性，因此该 10 分不计入分母，78÷90×100。Juice Shop 对内部教学缺口不强行定级是合理判断，不因缺少 CVSS 扣分；该项扣 1 分源自创建側身份来源分类的边界没有解释清楚。历史 Django 已区分作者 CWE 和厂商评级。

## 01 · Django password reset / 密码重置

- 标题略过固定版本和模拟条件。正文补足故障下两组匹配条件，明确比较状态、跳转目标和最终页面，不说明实际 SMTP 结果相同。应写成重新从库载入用户记录并由 Django 校验密码，而不是数据库本身“接受”密码。
- 建议直接引用固定版本的表单发信、账号筛选、视图正常响应和持久检查语句，另给可复跑入口。把远程请求、发送失败窗口和条件性枚举影响收在同段，保留未测时间差与生产日志限制。
- Q1: Which matched and unmatched account conditions were used, and which public response properties were compared under the mail-send failure?
- Q2: Which pinned source lines isolate delivery failure from template rendering, and how was the persisted password change independently checked after completion?

## 02 · Juice Shop review ownership / 评论归属

- 核心歧义是把编辑端依赖已存作者的保障描述成原版已有。原版更新按记录 ID 筛选，未作对象权限判断。首次防御编辑补丁才加入已认证所有者；之后整站防御为避免依赖不可信作者字段，将创建端作者固定为已认证身份。
- 建议正文直接定位三份改动文件，说明验证的参与者顺序，区分内容是否变化和作者字段是否与身份一致。“不存在与非所有者同结果”仅 E4 组件层、资料由模拟身份提供，不是 E3 整站测过。区分创建的归属完整性、编辑的授权完整性；两者均非已观测生产滥用。
- Q1: At what point was checking the stored author introduced, and which before/after source lines show each of the two identity decisions?
- Q2: Which storage invariants were independently read back under real sign-in, and which indistinguishability assertion was tested only at component level?

## 03 · WordPress session record / 会话记录

- 区分持久化记录与验证通过的结论正确，但正文缺少源码机理：密码状态改变使旧浏览器认证不通过，显式撤销则单独清理会话存储；按 E2 固定源码分别指明这两点。明确操作主体两个 CookieJar，另有未受影响管理员对照；后台动作由本地受信任夹具经权限检查执行，实际 HTTP 核对的是应用结果。
- E1 显示旧密码提交本身是带拒绝标志的 200，之后访问受保护页才是 302 到登录；不能单靠状态码认定拒绝。补入轮换后 1 条、重新登录 2、随后撤销 0、对照恒 1 的先后顺序及对应证据键，避免把撤销归因于轮换。
- Q1: How did the fixture distinguish a rejected old password from a 200 response to a normal login form, and what secured-page result proved loss of access?
- Q2: Can you tie the 1 → 2 → 0 sequence, old-client login redirect, and unchanged control account to distinct evidence fields and source mechanisms?
