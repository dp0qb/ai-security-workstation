# A8：现有产品视图预检（不是买方测试成绩）

冻结在同一 CISA 快照，没有修改生成器或使用答案键生成产品侧结果。取 7e107308ef5e4dbdc98bb0c3463b76df9c9aad5d 的 `patch_decisions.py`、`kev_digest.py` 与 `checkpoints/live-pilot.json`；原始官方 JSON 通过 GitHub 的固定提交取得并核对 A4 检查点中的 SHA-256 `05be4bfcfd70004c57756f02231e308e4273cd0c0ae513695c91bf45de483b3d`，1,808 条。只用[合成资产输入](synthetic-inventory.json)，在云端用现有 CLI 离线渲染两次并 `cmp` 确认字节一致，不下载、接触或解析任何真实资产；标准库 Python 3.12.14。第一次机器渲染用 Bash `time` 测得 0.142 秒（单次、非完整端到端、非人类时间对比）。

原输出含 18 条配对。为确保与固定免费窗口中的三个 CVE 可比，[参加者使用的冻结视图](participant-product-frozen.zh-TW.md)保留对应的 6 条候选、无精确匹配的 4 项及原始溯源头；裁剪按公开 CVE 固定范围，未按答案增补任何行。免费对照是官方固定提交差异，只有公告、不自动判定资产；不能把两种工具输出行数视为质量或节省时间。

|冻结后核对项|实际结果|
|---|---:|
|应入人工派修复核的明确旧版资产出现在候选中|2/2|
|带可信构件信息的别名仍在“无精确匹配”，需人工核对|2/2|
|自制的近似产品没有误入精确匹配|2/2|
|Drupal 缺更新证据或版本未知的两项仍在待复核候选|2/2|
|范围内配对明确保持版本/适用性/修补状态未评估|6/6|
|范围内配对直接附对应产品厂商来源链接|0/6|

**结论：当前是安全的初筛和交接模板，不是已通过“可派单决策包”质量门槛的产品。** 精确产品名能提供两个应派修场景的候选，但忽略已给出的构件别名和版本；Drupal 必需更新步骤不被提取；每行带 CISA 目录出处，但没有厂商具体链接。冻结后评分不得把本结果当作人工判定。这也不等于产品丢失两件任务：别名仍显示在人工复核清单，没有自动判为无影响。

下一步在不扩大权限的前提下，先用明确提供的构件映射、经核验的同发布线版本证据和厂商链接，补齐可追溯派修；保留未核状态、不把公开目录推断成客户受影响。两臂同持参与者材料中的原厂链接，再按主持文档的预先登记门槛进行交叉内部盲测。真人 (n=0)，未测实际时间、购买意愿、成交或收入，未对外发布或联系。

再现命令（仅临时副本中替换合成 fixture；正式代码及数据源不改）：
```sh
python3 patch_decisions.py --catalog catalog.json --checkpoint checkpoint.json --output product-frozen.md
python3 patch_decisions.py --catalog catalog.json --checkpoint checkpoint.json --output product-second.md
cmp product-frozen.md product-second.md
```

完整渲染 SHA-256：`102cd4e239aaa732e200dcfe989500039ed3a4e9424029838114437b11cc7944`；固定窗口视图在本地运行时 SHA-256：`756b759e7d84a79adcea7cee1a35c4b546aeeb30727ef3ee1e5a9fe3d7a2c5f9`。
