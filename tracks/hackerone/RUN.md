# 2026-11-28 UTC 离线运行记录

专用云仓库 dp0qb/ai-security-workstation。git ls-remote origin 核对 main 为 ec66bd11a1ac0c5c04b2f8735cf73b0a81cfd92e，开始时无同名远端分支。Git 2.56.1，Python 3.12.14，标准库 json 2.0.9，SQLite 运行库 3.53.1，GNU sha256sum 9.7。无依赖安装。账单、实际费用未知。视频工具兼容性未核验。

在 tracks/hackerone 下对一次性教学数据库运行下列命令。这里的 --human 仅模拟测试夹具中的审批，未发生实际人工签核。

```sh
export PYTHONDONTWRITEBYTECODE=1
D=$(mktemp -d)
h1() { python3 governance.py --db "$D/practice.sqlite" "$@"; }
h1 check-controls
h1 review --human
h1 pending
h1 check-controls
h1 controls-zh > sample.zh.md
h1 controls-en > sample.en.md
h1 status
sha256sum -c SHA256SUMS
```

第一条检查预期并实测退出 1，返回 offline_review_required。其余退出 0。三条虚构记录中，两条适用，一条符合，一条人工设定偏离；第三条显示设置告警属误报。报告和两份输入的四个 SHA-256 全部匹配。数据库最终为 pending，live_testing=false，账本为空。报告记录本机实际读取的合成文件，真实影响和人工核实结果未知。

仓库根目录的实际回归结果（Python 单调时钟；Linux 子进程最大 RSS 为该测量进程截至当时的高水位）：

|命令|退出码|通过|实测秒|RSS KiB|
|---|---:|---:|---:|---:|
|`python3 -m unittest discover -s tests -p test_hackerone_governance.py`|0|5|1.756|14608|
|`python3 -m unittest discover -s tests`|0|17|8.000|24024|

专项 test_control_history_and_handoff 以独立 CLI 进程重复检查，把 SQLite 一致性备份恢复至新建空目录，再次从文件和历史重建英文报告并逐字节比较。两种语言均与提交的样品比较。下列预期拒绝均实测命中，错误文本由测试断言，未输出原始输入。

|条件|预期及实测错误|
|---|---|
|未审批或审批过期|offline_review_required|
|未运行检查即生成报告，或历史与观察不同|history_mismatch|
|缺失合成证据|evidence_missing|
|证据增加一个空格|evidence_changed|
|附加任意参数|invalid_arguments|

下一步由人核对三条合成记录、摘要和误报分类，再决定是否结束本地教学。既有治理回归在临时库测试事后声明与合成账本，当前检查不调用这些步骤。所列平台页面本次在云环境重读遭代理拒绝，详见《官方规则》。
