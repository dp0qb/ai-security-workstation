# 离线合成治理工作台
从仓库根目录使用 Python 3.9+。先读《官方规则》和 rules.json，选 fictional-A 做纸面练习。fictional-B 演示范围和自动化条款未明时停止。valid_until 是本地教学资料复查期限。所有日期按 UTC，审批有效至截止日当天，剩余三天或已失效时 status 提醒。复核到期后重新阅读资料；资料本身过期须先更新规则档案。

## 零基础学习与操作清单

1. HTTP 请求包含方法、头和可选正文；响应包含状态码。纸上区分“读取”和“写入”，解释为什么响应成功不能证明有权写入。无需发送请求。
2. 认证回答“是谁”，授权回答“能做什么”。阅读 fixture.json，说明 guest_write 从 true 改为 false 后，访客预期权限如何变化。
3. 对照 before、after 和 log，指出删除的 demo_private、保留的假名字段以及审计开关。证据摘要用于核对同一版本，假名取自合成文件摘要，不用于匿名化真实身份。
4. 将 after 与 expected 逐字段对比，运行 evidence 对照配置、日志及 report.json 的事实检查。报告仅能声称合成配置与预期一致；真实系统的运行影响仍属未知。任何差异都应保留在待验证阶段。
5. 负责披露要求尊重约定渠道、保密期限和复核意见。讨论“已收件”“已验证”“已获奖”的区别。本练习到人工验证即可结束。

在新练习目录运行以下命令。人工阅读夹具并实际完成复核后才使用 --human。

```sh
D=$(mktemp -d)
h1() { python3 tracks/hackerone/governance.py --db "$D/practice.sqlite" "$@"; }
h1 status
h1 evidence
h1 review --human
h1 pending
h1 verify --human
h1 status
```

record-submitted 的 --user-already-submitted 是事后人工声明，仅供用户自行提交后登记；日常教学跳过该步骤。工具无平台接口，无法验证外部提交。命令只接受内置案例和固定字段，不接收自由文本报告或原始凭证。账本练习使用以下三行，分别登记估算、已正式确认待结算和实际到账。每行独立保存币种、金额、UTC 登记时间及合成凭证类别；各阶段不可相加，练习值不代表收入。

```sh
h1 ledger estimated 10 USD
h1 ledger confirmed 8 USD --proof SYN-AWARD
h1 ledger received 7 EUR --proof SYN-RECEIPT
h1 status
```

Dot 整理计划与人工待办；Codex 维护离线代码和合成测试；GPT 解释概念、帮助校对事实表述。用户判断规则、复核证据并负责所有平台行为和手续。真实材料仅由用户依适用规则自行保管。工具不能鉴别人工声明真伪，也不提供实测许可。

## 合成审计开关检查

人工核对 fictional-A 的授权范围、基线和审批日期后，在上述流程的 pending 阶段执行：

```sh
h1 check-controls
h1 controls-zh
h1 controls-en
```

三条记录均由项目构造。前两条比对 fixture.json 的 expected.audit，第三条是显示设置，归入不适用。固定摘要约束输入。人工交接时核对两条适用记录、误报归类、证据摘要及两个语言版本，保留 pending，等待人工判断。测试中的人工审批仅是临时数据库里的模拟。恢复演练与运行命令见 RUN.md。视频工具兼容性未核验。
