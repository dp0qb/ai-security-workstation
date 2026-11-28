# 统一台账与七日验收

沿用[原财务台账](../feasibility.zh-TW.md)及[治理工具账本](https://github.com/dp0qb/ai-security-workstation/blob/b61d725fb7ff42f171a724c84d53ca41e6731257/tracks/hackerone/README.md)的 estimated／confirmed／received 阶段。按事件追加；预测、已确认待结算、到账分别汇总，合成演练永远单列。实际成本需标币种、金额及凭证引用；未核实填未知。

|实际 UTC 日期|类别／事件|合成或真实|状态／待审批人|数量或金额／币种|证据|
|---|---|---|---|---|---|
|2026-11-28|技术：离线配对及恢复|真实执行，资产合成|通过|20 项；12 项候选|compare.py、下方技术演练记录|
|2026-11-28|市场验证|合成|内部工序对照完成；真人盲测待批准|真实参与者 0|空白计时表|
|2026-11-28|额度／工时|真实|使用既有额度|额度消耗、实际成本及完整工时未知|无账单|
|2026-11-28|新增收费／增量支出|真实|本任务未购买|新增收费 0；账户结算未知|操作记录|
|2026-11-28|预测|假设|未验证|见原台账两档定价|可行性研究|
|2026-11-28|已确认待结算／到账|真实|本任务无交易|NT$0／NT$0|无订单、付款记录|

## 正式七天验收

首个正式窗口为 2026-11-29 至 2026-12-05（UTC+8，含首尾），当前通过 **0/7 天**。按 UTC+8 自然日归档，每日最多计一次通过。以日期和 daily ID 去重，重跑另记尝试号。使用仓库根目录的以下离线入口；把输出写入当日独立目录并保留。按源版本、日志、报告与 checkpoint 哈希、恢复证据和费用状态验收。失败日标失败并写明恢复过程，不提前填写未来日期。此表跟踪固定快照的本地恢复稳定性。线上更新连续性另需不同日期的真实采集证据。

```sh
day=$(mktemp -d)
python3 kev_digest.py --db "$day/a.sqlite" restore checkpoints/live-pilot.json > "$day/restore.log" &&
python3 kev_digest.py --db "$day/a.sqlite" report 4 --output "$day/a.md" &&
cmp "$day/a.md" reports/live-pilot.zh-TW.md &&
python3 kev_digest.py --db "$day/a.sqlite" checkpoint --output "$day/checkpoint.json" &&
cmp "$day/checkpoint.json" checkpoints/live-pilot.json &&
python3 kev_digest.py --db "$day/b.sqlite" restore "$day/checkpoint.json" >> "$day/restore.log" &&
python3 kev_digest.py --db "$day/b.sqlite" report 4 --output "$day/b.md" &&
cmp "$day/a.md" "$day/b.md" &&
sha256sum "$day/a.md" "$day/checkpoint.json"
```

|日期／daily ID|源版本／作业|日志摘要|报告 SHA-256|checkpoint SHA-256|恢复证据／结果|费用状态|
|---|---|---|---|---|---|---|

## 窗口前技术演练

11 月 28 日仅验证恢复流程，本次证据单独留存，不计入正式七天验收。

|日期／daily ID|源版本／作业|日志摘要|报告 SHA-256|checkpoint SHA-256|恢复证据／结果|费用状态|
|---|---|---|---|---|---|---|
|2026-11-28／S-20261128-01|2026.11.27／4|两次 restored，两次报告 written，checkpoint written|1d8efb758dfd745fca46a6c18a5ee348014097ade8c3bc0b596f7229a4c20b30|238b85b99011aeeff5006a98a8614cdf9f98ff1b40e1590a63b85d0143c2376f|新库恢复导出 checkpoint，报告逐字节相同，通过|既有额度，结算未知|
