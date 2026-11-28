# 云端隔离 Web 防御验收 / Isolated web defense acceptance

2026-11-28 UTC。私有仓库的起点为 h1-defensive-e2e @ c4503a7a7c1c669c0c654525bab46a8e9c439d02。observed.json 记录既有 report.json 的摘要以便追溯。既有 RUN.md 的人工审批仅为离线演示。此次同一临时 SQLite 文件复用治理 status 和独立观测表，approval.json 显示 review_due=true、live_testing=false。此次自有良性服务运行依据用户的单独指令。

|判定 / Classification|实际依据 / Evidence|
|---|---|
|运行观测 / Observed|内核分配 127.0.0.1:44973。固定 GET /health 200、/config 200、/expected-missing 404。三个应答的完整正文和所有响应头与常量逐项匹配。JSON、no-store、nosniff、实际长度均符合。服务仅实现 GET，读取固定内存值。|
|合成异常 / Synthetic deviation|verify.py 在内存副本中改为 writable，触发只读基线告警。服务实测仍为 read-only。|
|上下文误报 / Contextual false positive|通用 HTTP 错误规则命中预定缺失路径。路径、404 和固定正文均符合预期，故事件告警为误报。|
|未知 / Unknown|真实系统影响、漏洞、奖励、人工专家结论、实际费用和剩余用量均无证据。|

The cloud fixture served three allowlisted GET observations in 0.507839 seconds, including shutdown. The kernel reported ECONNREFUSED (111) on the exact socket after closure. The client used a direct HTTPConnection without proxy, redirects or destination options. Complete response headers and bodies matched fixed synthetic values. The cloud configuration listed only an existing SSH portal. The exercise created no forwarding or web preview. A fresh process opened a SQLite backup read-only, checked integrity and reproduced the full capture byte for byte. The restored database also contains the original governance tables. Human review remains due.

## 环境兼容 / Compatibility

|候选或工具|实测|决策|
|---|---|---|
|Juice Shop|Node v24.22.3|官方表支持 24.x，提供容器分发。仅主要版本匹配，依赖和实际部署未验。 [OWASP](https://owasp.org/projects/juice-shop) · [官方 README](https://github.com/juice-shop/juice-shop/blob/master/README.md)|
|WebGoat|OpenJDK 21.0.13|当前源码要求 Java 25。官方另列容器方式，并警告应断开互联网，默认监听 localhost。此云环境出站受限但非断网。 [官方 README](https://github.com/WebGoat/WebGoat/blob/main/README.md)|
|容器|Docker CLI/daemon 29.9.2；本地 Unix socket 查询成功，none 网络驱动返回 null；Podman 缺失|已确认 daemon 和网络定义，工作负载网络隔离未实测。未安装或启动候选应用。|
|本次路径|Python 3.12.14、SQLite 库 3.53.1、sha256sum 9.7|仅现有依赖。SQLite CLI 缺失，使用标准库。curl 8.14.1、jq 1.7 可用。|

The Node major version matches the upstream Juice Shop matrix. Java 21 falls below the current WebGoat source requirement of Java 25. Docker answered a local daemon query. Container workload isolation and application deployment remain unverified. We chose a fixed Python fixture to measure real loopback HTTP within the authorized scope.

## 复核命令 / Reproduction

在本目录执行，临时库位于仓库外。运行端口和时长会变化。

```sh
set -e
D=$(mktemp -d)
python3 ../governance.py --db "$D/run.sqlite" status
python3 observe.py run "$D/run.sqlite" > "$D/run.json"
python3 - "$D" <<'PY'
import sqlite3, sys
from pathlib import Path
p = Path(sys.argv[1])
with sqlite3.connect(p / 'run.sqlite') as src, sqlite3.connect(p / 'restored.sqlite') as dst:
    src.backup(dst)
PY
python3 observe.py restore "$D/restored.sqlite" > "$D/restored.json"
cmp "$D/run.json" "$D/restored.json"
python3 verify.py
sha256sum -c SHA256SUMS
```

云端实际退出码：status、run、SQLite backup、restore、cmp、verify 均为 0。附加目标参数退出 1，进入参数拒绝分支，错误见 rejected.log。回归命令在仓库根运行：python3 -m unittest discover -s tests，17 项通过，退出 0，9.310 秒。新增验收以 observed.json 和恢复比对为据。单次运行只使用一个临时监听、三个固定 GET 和一次关闭核验，无依赖安装或收费变更。账单不可见。

下一步由人类专家检查响应、恢复记录与告警上下文，记录实质判断。扩大范围或采取任何后续行动须等待用户指令和适用项目授权。此次未形成赏金提交，单次验收不足以新增 Skill。

An expert must review the captured evidence and record their own conclusion. Further work requires a new user instruction and applicable scope authorization. No bounty claim or external submission resulted. [HackerOne Code of Conduct](https://www.hackerone.com/policies/code-of-conduct)
