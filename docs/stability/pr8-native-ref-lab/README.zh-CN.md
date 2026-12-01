# 已取消：PR #8 GitHub Actions 双 runner 验收

用户已撤销这一方案（2026-12-01）。截至取消前，测试分支 Actions 运行数为 0；始终未写入 `.github/workflows/`。保留 `.example` 与旧记录仅供研究查证，不得激活、补跑或要求用户确认旧的账单前置条件。

---

以下是历史方案，不是执行指令：

# PR #8：原生日期占位验收（未启动）

用户已批准一次隔离的 GitHub Actions 双 runner 验收。工作流先以不执行的 .example 保存；不在 .github/workflows 下，不会触发。

执行前确认此私有仓库的 Actions 有拒绝额外支出的保护（账号无有效付款方式，或相应预算明确启用停止用量并覆盖 Actions）。只用两个标准 Ubuntu runner，各限 1 分钟，不上传 artifacts。不改变账户级默认工作流权限。确认后，正常方法在本测试分支一次提交 .github/workflows/cisa-pr8-native-ref-lab.yml，禁止改 main 和 ops-state、禁止改排程和正式版本；若平台拒绝，停止。不重跑。

一个工作流，两个矩阵 job。GitHub 各签发短期、仅本私仓的 job token；两个 job 都只对固定仓库的实验名称提交一次竞争 POST，各自使用不同已存在的提交。只保留返回码、固定提交、开始结束时间和读回状态。两处 GitHub 任务日志必须显示同一个最终 SHA、恰好一个 201，另一个 409/422；若请求时间不重叠，在结果中明确，不冒称已验证竞争。当证据缺失或结果不明，只读对账，不删除占位。不会调用 CISA，不能代替正式发布器验收。
