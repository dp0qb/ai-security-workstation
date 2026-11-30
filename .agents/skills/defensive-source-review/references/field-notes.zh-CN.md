# 现场记录

版本 1.0 · 2026-11-29 · 首次归纳。工具：GitHub 固定提交只读、ripgrep 或带行号源码、独立证据和摘要。

- [Juice Shop Find It / Fix It](https://github.com/dp0qb/ai-security-workstation/blob/da3676f20617eee782be89b594b8fea05ccc87b9/tracks/hackerone/juice-shop-defensive/official-grade.zh-CN.md)：主问题 9/10；定位只有 7/10。把密码存储弱点当成了目标题的线上弱口令准入；修正办法是主问题、相邻观察分栏，先给短锚点。
- [历史修复独立复核](https://github.com/dp0qb/ai-security-workstation/blob/090a32946efd789ac71a13e0ae086228e689abdb/tracks/hackerone/juice-shop-integration/research/grade.zh-CN.md)：五正五对照，10/10 定位。不同题集和 rubric，不能当成同题提分。公告给适用范围，补丁确认改变的控制，不从名称倒推影响。
- [WP-CLI 解析](https://github.com/dp0qb/ai-security-workstation/blob/aa973b85e6e8c3eb1d15c9de0302eb1890685aaf/tracks/hackerone/wp-cli-defensive/args-contract/README.md)：参数命名空间变化不等于白名单，必须继续查实际调用控制；没有直接外推启动行为。
- [公开赏金资料](https://github.com/dp0qb/ai-security-workstation/blob/07d56adb19e2867145e1a1b9cbe33322735a25f9/tracks/hackerone/defensive-benchmark-python/HACKERONE-CASES.zh-CN.md)：区别真实回归、厂商公告、证据不公开；奖金额、复测费和定价依据独立记录。

## 1.1 · 2026-11-29：工具报告的是线索，不是业务判断

- [Bandit / AI 独立对照](https://github.com/dp0qb/ai-security-workstation/blob/7ac3d54ed2f75d9479d13fe10ec49d2157e192ab/tracks/hackerone/static-tool-evaluation/REPORT.zh-CN.md)：默认 Bandit 解析 12/12 文件，目标检出 3/6，误报 1/6；同一盲审者复核后判定不变，正例精确锚点 3/6 → 5/6。读到危险 API 时继续核对输入是否被覆盖、到达分支是否可行；区分相邻告警、目标告警和安全结论。低成本的 AST 结果可补定位，不代替独立阅代码。
- 保存规则 ID、具体操作行、触发前提和处置（接受、降级或排除）；机器字段缺失不要用文字位置偷偷补分。独立对照冻结后再评分；同一审阅者前后比较存在记忆影响，分开计时。
- [pip-audit 的已知修复对照](https://github.com/dp0qb/ai-security-workstation/blob/7ac3d54ed2f75d9479d13fe10ec49d2157e192ab/tracks/hackerone/static-tool-evaluation/pip-audit-observed.json) 只输入获准的公开固定版本，禁用 pip 回退，使用任务自有缓存。目标公告未命中不等于包安全；核查公告去重、未覆盖依赖及私有数据外发边界。
