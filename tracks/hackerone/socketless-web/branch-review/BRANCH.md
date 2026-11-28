# 有限双返回路径的 AST 防御审阅 / Bounded two-return AST review

仅扩充自有审计记录的字段策略。支持一个简单参数或其直接属性作为条件、两个静态返回路径，每条路径仅含一个 return。接受两种等价写法：显式 if/else；if 分支立即返回后紧跟函数唯一的末尾 return。两条返回都必须是字符串键字典字面量，键集恰好为 event_id、route、status 且无重复，才判为符合。已证明两条键集可静态枚举且任一不符合时标记策略偏差；遇到动态分支、合并字典、不可解析源码、复杂条件或额外语句均弃权，不把未知分支说成安全或有漏洞。

|实际执行 / Actual execution|结果 / Result|
|---|---|
|新增冻结样本|10/10 符合预先判定：2 合格、2 不合格、6 弃权（含混合动态＋已知不合格分支，仍保守弃权）。|
|C2 受影响源码回归|9/9 与原先的期望标签一致；先前弃权的 s08 现在两条显式返回可证明符合，其余 8 项判定保持。没有重跑不受影响的 JSON 配置族或运行时应用。|
|C3 历史绑定|验证现有 C3 工作流源码和其固定 C2 评估器 SHA-256；不替换旧评估器、历史结果或交接记录，未重跑 C3。|

[本次证据及逐案退出状态](branch-observed.json) · [整体退出状态](branch-exit.txt) · [预先冻结的样本与标签](FROZEN-SHA256SUMS) · [测试与证据校验清单](BRANCH-SHA256SUMS)。

The Python standard-library AST evaluator reads only input bytes, does not evaluate conditions or execute sample source, and recognizes exactly the two listed syntactic forms. Conformance is a structural audit-key policy decision, not a dataflow proof, a claim that both branches run, or a runtime or vulnerability finding. Branch values, runtime effects, general control flow, conditions beyond this subset, decorators and unmodeled syntax are outside this extension. The small, designer-labeled sample was frozen before the evaluator ran; it is not an independent benchmark. Evidence retains identifiers, verdict/reason tokens, hashes and exits without raw application records. There were no external requests, exploits or submissions. Existing Python/AST/hash tools only; billed usage unknown. No user action required. This closes only the documented finite-case gap and ends this bounded batch.

```sh
sha256sum -c FROZEN-SHA256SUMS
sha256sum -c BRANCH-SHA256SUMS
python3 -B verify.py
```
