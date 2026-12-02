# 本地 SPDX 准入回归

任务 npm-spdx-policy-eval-20261202。基线提交 6329f00daea7e53f14245e380aa8d4d661e5e4e5。工作站入口为 docs/v3/skills-index.zh-CN.md。使用 Node 和 npm 发行目录内已安装的解析器，输入为 check.cjs 中的固定合成样例。

虚构规则把 MIT、Apache-2.0、GPL-2.0-only WITH Classpath-exception-2.0 列作通过，单独的 GPL-2.0-only 列作暂缓，其余叶子交人工确认。AND 取较严结果，OR 取较宽结果；顺序为暂缓、人工确认、通过。文本基线优先搜索 MIT 或 Apache-2.0，其次搜索 GPL-2.0-only，其余交人工。预期逐例写在入口中。11 个语法有效样例全部符合预期，文本基线偏离 6 次。样例刻意覆盖边界，比例不能外推。分类仅用于该假设规则。本实验未核实包内容或作法律判断。

在本目录用 Bash 执行以下原始命令即可复跑。result.log 包含展开后的命令、解析器版本和路径、每例 AST、两种分类、预期及退出码。需要 PATH 中的 npm 指向带有该解析器的 npm CLI，并有可用 Node。缺少解析器时入口报错退出。

```bash
bash run.sh > result.log 2>&1
rc=$?
echo "exit=$rc" >> result.log
exit "$rc"
```
