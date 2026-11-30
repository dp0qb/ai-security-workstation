# pytest：绿色退出并不等于所有用例真通过

Dot 云端 Python 3.12.14、pytest 8.4.2，以官方 PyPI 元数据核对五个固定 wheel 的字节数和 SHA-256，用户级离线安装；未加载第三方插件。测试用例为自有且故意包含失败。从终端逐项状态、真实进程退出码和 JUnit XML 读取结论，验证脚本退出 0。

|对照|退出码|已选用例|JUnit 跳过|JUnit 失败|XML 推导通过|
|---|---:|---:|---:|---:|---:|
|混合控制|1|5|2|1|2|
|绿色控制|0|4|2|0|2|
|严格 XPASS|1|1|0|1|0|

绿色组终端只有一个普通 PASSED；非严格 XPASS 在 XML 没有失败/跳过标记，因而和真正通过一样被计入通过。XFAIL 和 SKIP 都进入 XML 的 skipped 总数，但本版可通过逐项 type 区分。严格 XPASS 明确是失败。结论与 [pytest 8.4.2 上游对照](https://github.com/pytest-dev/pytest/blob/8.4.2/testing/test_junitxml.py#L179-L232)和[严格选项说明](https://docs.pytest.org/en/8.4.x/how-to/skipping.html#strict-parameter)一致。

报告引用覆盖率前应保留真实退出码、逐项状态和原始 XML。关键门槛按需要启用严格 XFAIL；把非严格 XPASS、预期失败、未选和跳过单列，不用聚合通过代替实测。没有涉及 CI 展示器或插件转换。三轮执行加验证实测 0.485 秒工具时间（不含准备与归档），完整额度成本未知；三组对照齐全即结束本项。
