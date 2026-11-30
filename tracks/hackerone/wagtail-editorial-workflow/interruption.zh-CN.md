# Wagtail 7.4.3 两级审批研究：原执行中断

2026-11-30 17:40（UTC+8）原执行登记，约 17:42:37 因平台中止。现有线程记录与原工具轨迹匹配，不是仍在运行。GitHub 的 running 为未回写状态，现已核对。已知工具事实：官方 PyPI 的 pip 只解析运行时依赖，退出 0；随后启动按哈希下载，并曾看到 16 个临时 wheel，但未取得完整锁文件、安装退出记录或本地应用测试输出。当前挂载环境已无原临时检查点。没有证据支持“依赖不兼容”“测试通过”或“执行完成”。未重装、未重启原操作。

保留 [固定源码](https://github.com/wagtail/wagtail/tree/eceb34882b5e45bdf96c29222f574e9a506533a9)、[工作流转移](https://github.com/wagtail/wagtail/blob/eceb34882b5e45bdf96c29222f574e9a506533a9/wagtail/models/workflows.py#L250-L301) 与 [维护者正常审批测试](https://github.com/wagtail/wagtail/blob/eceb34882b5e45bdf96c29222f574e9a506533a9/wagtail/admin/tests/test_workflows.py#L2532-L2585)。它们是源端参考，不是本地实测。原定两个审批阶段、草稿和正式内容、独立持久化读回均未验收；没有可供独立结果审核的原件。发现晚到原件时，只做哈希核对和归档；没有平台支持的恢复证明不重试或替换执行路径。

范围只限研发分支。无新增付费服务；平台额度未见。下一项选择不同防御控制开展公开资料的独立只读研究；生产、正式审计和排程未改动。
