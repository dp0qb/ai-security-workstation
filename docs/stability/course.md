# 七天离线防御练习

每次 20 分钟。先用 3 分钟读题，12 分钟在本地操作并写下结果，最后 5 分钟对照答案。只使用附带的虚构资料。授权依据为本次仓库所有者的离线教学委托和 fictional-A 的夹具范围。公开平台规则供学习，实际计划须另行查阅范围、排除项和授权人。材料所列政策最后更新日均为未知。参阅[公开行为准则](https://www.hackerone.com/policies/code-of-conduct)、[计划政策页](https://docs.hackerone.com/en/articles/8490833-security-page)及[已归档的治理索引](https://github.com/dp0qb/ai-security-workstation/tree/b61d725fb7ff42f171a724c84d53ca41e6731257/tracks/hackerone)。

从仓库根目录在同一 shell 准备一次。两个临时目录分别存教学程序和练习数据库，互不嵌套。

```sh
src=$(mktemp -d)
work=$(mktemp -d)
git cat-file -e b61d725^{commit} || git fetch origin hackerone-governance-foundation
git archive b61d725 tracks/hackerone | tar -x -C "$src"
lab="$src/tracks/hackerone"
h1() { python3 "$lab/governance.py" --db "$work/practice.sqlite" "$@"; }
```

|日|操作与提交给复核人的练习成果|答案及人工验收|
|---|---|---|
|1 规则与配置|读 rules.json 和 fixture.json；为 A、B 分别写出范围、限制、审批结论，圈出 before 中的三处配置差异。|A 限附带夹具且须复核；B 条款未明，停止。三处为访客写入、日志字段和审计开关。|
|2 权限矩阵|画两行 guest、operator，两列读取、写入。根据 before 和 after 填允许、拒绝或未知，给每个判断标字段。|仅 guest 写入有依据，由允许变为拒绝；其余三格未知。不得从角色名推断。|
|3 日志脱敏|手工构造一行含 actor_alias=fictional-07、demo_private=DEMO 的虚构日志，用 after.log_fields 筛选后写入练习目录；与 fixture.log 核对。|输出仅含 actor_alias，与样例相同。复核人逐键核对，确认练习未带入真实标识。|
|4 修补断言|执行下方断言并保存退出码。分别列出修补前未满足、修补后满足的控制措施。|前后配置不同，after 与 expected 完全相等；访客写关闭、审计开启、日志仅留假名。|
|5 证据来源|运行 h1 evidence，记录 fixture、report 文件路径、治理提交及两个摘要；用 sha256sum 独立复算。|两个文件摘要分别等于 sha256 和 report_sha256，五项 checks 均为 true。复核人用同一提交重算。|
|6 报告质检|用四句话写依据、观察、影响和限制。把“已证明线上修补有效”改成夹具支持的结论；逐字段核对 report.json。|引用 fixture.json；列 after 的三项值；影响限合成配置；实际运行效果未知。缺任一项退回。|
|7 人工验收|重跑 h1 status、h1 evidence。复核人检查前六天成果及授权范围，记录通过或退回原因。实际完成人工规则复核后依次运行 h1 review --human、h1 pending；实际验证成果后才运行 h1 verify --human、h1 status。|留存前后状态、复核代号和结果引用。缺证据保留待复核。教学在此结束。|

```sh
python3 - "$lab/fixture.json" <<'PY'
import json, sys
with open(sys.argv[1]) as stream:
    f = json.load(stream)
assert f["before"] != f["expected"]
assert f["after"] == f["expected"]
assert f["after"] == dict(guest_write=False, log_fields=["actor_alias"], audit=True)
PY
sha256sum "$lab/fixture.json" "$lab/report.json"
```

个人学习记录每次追加一行。状态取「安排」「发出」「自报完成」「人工复核完成」。排期填安排，实际交付教材才填发出，学员交作业才填自报完成，有复核人和通过证据才填最后一项。退回时保留原记录并记原因。仅用本地代号，不收真实资产、身份或证件。

|UTC 时间|学员代号／日次|状态|规则来源／更新日／查阅日|批准人代号／准许范围／有效期|学习分钟|成果路径／摘要|复核人／结论／日期|
|---|---|---|---|---|---:|---|---|
