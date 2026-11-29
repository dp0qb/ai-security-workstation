# 现场记录

版本 1.0 · 2026-11-29 · 首次归纳。工具：GitHub 固定提交只读、ripgrep 或带行号源码、独立证据和摘要。

- [Juice Shop Find It / Fix It](https://github.com/dp0qb/ai-security-workstation/blob/da3676f20617eee782be89b594b8fea05ccc87b9/tracks/hackerone/juice-shop-defensive/official-grade.zh-CN.md)：主问题 9/10；定位只有 7/10。把密码存储弱点当成了目标题的线上弱口令准入；修正办法是主问题、相邻观察分栏，先给短锚点。
- [历史修复独立复核](https://github.com/dp0qb/ai-security-workstation/blob/090a32946efd789ac71a13e0ae086228e689abdb/tracks/hackerone/juice-shop-integration/research/grade.zh-CN.md)：五正五对照，10/10 定位。不同题集和 rubric，不能当成同题提分。公告给适用范围，补丁确认改变的控制，不从名称倒推影响。
- [WP-CLI 解析](https://github.com/dp0qb/ai-security-workstation/blob/aa973b85e6e8c3eb1d15c9de0302eb1890685aaf/tracks/hackerone/wp-cli-defensive/args-contract/README.md)：参数命名空间变化不等于白名单，必须继续查实际调用控制；没有直接外推启动行为。
- [公开赏金资料](https://github.com/dp0qb/ai-security-workstation/blob/07d56adb19e2867145e1a1b9cbe33322735a25f9/tracks/hackerone/defensive-benchmark-python/HACKERONE-CASES.zh-CN.md)：区别真实回归、厂商公告、证据不公开；奖金额、复测费和定价依据独立记录。
