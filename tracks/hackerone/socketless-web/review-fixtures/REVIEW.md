# 离线防御审阅基准 / Offline defensive review benchmark

在现有云端，以 Python AST 和严格 JSON 解析器实际审阅 18 个自有、合成的小样本。没有执行 Python 样本，也没有网络访问、扫描、触发行为或提交。审阅的本地策略是审计事件仅含 event_id、route、status 三个唯一键；配置额外要求启动审计、保留 1–30 日。此为实验策略，不是通用标准或真实目标的安全结论。

先制作样本和期望判定、冻结 [SHA 清单](FROZEN-SHA256SUMS)，再写入并运行评估器。评分器检查冻结清单；评估器只经独立进程从标准输入接收一个样本文本、从参数得知族别，不接收路径、样本名或答案。评估器从临时干净目录运行；此处是接口隔离，不宣称文件系统隔离。答案是设计者依据规则人工编写的，设计者知道样本与标签，因此不属于盲测或独立验证集。

|族 / Family|样本|TP|TN|FP|FN|确有判定但弃权|正确判为证据不足|证据不足却作肯定/否定结论|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Python AST|9|3|2|0|0|1|3|0|
|JSON config|9|4|3|0|0|0|2|0|
|合计|18|7|5|0|0|1|5|0|

Positive means policy-nonconforming. FP/FN count only definite decisions; 12/13 determinate items received a definite correct decision. Six cases abstained; five had insufficient or unsupported evidence by design. The missed coverage was a conforming source fixture whose two explicit branches return matching key sets: evaluator abstained because it only reasons about a single literal return. It should remain a known limitation or be safely extended with independently selected held-out normal and nonconforming variants. Dynamic expressions, invalid text and ambiguous configuration are not presented as vulnerabilities.

Sanitized evidence keeps per-case synthetic ID, allowed verdict/reason tokens, SHA-256 and process exits, not raw records, error snippets, paths, secrets or outputs from real assets. The report hashes are integrity inputs for review, not evidence of an independent origin. [Actual output and full matrices](review-observed.json) · [exit status](review-exit.txt) · [source](evaluator.py) · [runner](benchmark.py). Tools: existing Python AST, json, SHA-256, and jq for display; exact Python and real elapsed time in run output. No added subscriptions or dependencies; billed resource usage unknown. The sample is small, intentionally selected, has no representative prevalence and does not estimate real-world false-positive or false-negative rates. No human action is required to continue safe offline work.

```sh
sha256sum -c FROZEN-SHA256SUMS
sha256sum -c REVIEW-SHA256SUMS
python3 -B benchmark.py
```
