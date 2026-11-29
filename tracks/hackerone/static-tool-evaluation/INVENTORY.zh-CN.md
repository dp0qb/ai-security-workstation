# Dot 云 Linux 工具使用清单 · 2026-11-29

这里分别记录当时能从 PATH 找到、在私有工具目录可用、和有实际工作证据；一次版本查询不算实际使用。只盘点任务相关工具，不扫整个用户目录或 Git 历史，不把 Codex Cloud 的工具算成本机。

|类别|已实际使用|当期可用性及证据|
|---|---|---|
|通用开发|Python 3.12.14、Node 24.22.3/npm 11.19.1、Git 2.56.1、PHP CLI/WP-CLI、pip/venv|Python/Node/npm/Git 在 PATH；PHP 8.4.28 在校验过的私有前缀（需要该前缀库路径），未全局安装。参考 [WP-CLI 原生运行](https://github.com/dp0qb/ai-security-workstation/blob/92eee7858aa165a8d15c50df77a2e45b509b9243/tracks/hackerone/wp-cli-defensive/native-wordpress/README.zh-CN.md)、[Node 与 Juice Shop 应用](https://github.com/dp0qb/ai-security-workstation/blob/090a32946efd789ac71a13e0ae086228e689abdb/tracks/hackerone/juice-shop-integration/application/README.zh-CN.md)。Composer 不在当期 PATH，未将它记为已实用。|
|源码分析|Bandit 1.9.2、ripgrep、Python AST/固定差异检查、Git 固定版本|Bandit 为本轮私有 venv，不在系统 PATH；[盲测与本项目结果](REPORT.zh-CN.md)。ripgrep 15.2.0 在 PATH，源码查阅使用；不是安全扫描器。jq 1.7 在 PATH，不以版本查询作研究证据。|
|依赖检查|pip check、签名/哈希锁核验、pip-audit 2.10.1|pip check 验证元数据兼容，不是漏洞检查；pip-audit 查询公告而不执行被审计版。运行状态和适用边界见[评估](REPORT.zh-CN.md)。|
|HTTP 分析|curl 8.14.1、Python http.client/Django test client、实际 Nginx 与 Uvicorn|curl 在 PATH，已用于公开制品获取；HTTP 响应状态、响应头和源站调用见[真实缓存验证](https://github.com/dp0qb/ai-security-workstation/blob/f985403e20529dd9ee052902d235f63b852859e2/tracks/hackerone/shared-cache-profile-defense/CACHE-CONTROL.zh-CN.md)。没有把代理运行当抓包或 TLS 深度分析。|
|数据库分析与队列|Python SQLite 3.53.1；独立只读连接核对事务；真实 Redis Streams / redis-cli|SQLite 通过 Python 自带模块使用，sqlite3 CLI 不在 PATH。redis-cli 与服务端使用签名 Debian 制品的临时前缀。上一轮[真实库存与 Redis 回查](https://github.com/dp0qb/ai-security-workstation/blob/312806973d6c97942a88df49432fd5f43629dd1f/tracks/hackerone/oscar-stock-defense/OSCAR-REDIS.zh-CN.md)。本轮 PostgreSQL 17.12 隔离运行采用私有前缀、以数据库视图核对阻塞，不是全局装机。|
|网络诊断|既有回归脚本核对 /proc 的接口、路由与有效权限，以及受控 loopback socket 的启停|ip、ss（iproute2 6.15.0）在 PATH；本次只查询版本，未把它们记作本轮独立网络诊断。dig、tcpdump、nmap 不在所查 PATH，没有运行扫描。OpenSSL 3.5.9 可由系统与 curl 使用，本轮未单独执行 TLS 审计。|

## 五个优先工具如何安排

- [Bandit](https://github.com/PyCQA/bandit)：Python AST 与规则定位。适合快速筛查和做独立对照，不适用于跨模块业务状态证明。已经实测。
- [Semgrep CE](https://semgrep.dev/docs/semgrep-code/overview)：多语言规则，把规则版本、扫描范围和匿名样本锁定，再测固定本地规则。未安装、未跑、未计分；不假定 CE 等同付费跨文件能力。
- [PHPStan](https://phpstan.org/user-guide/getting-started)：下轮适合 WP-CLI/PHP 类型、契约、非法分支；不是通用安全覆盖率的替代。未安装、未跑。
- [pip-audit](https://github.com/pypa/pip-audit)：输入公开固定包版本、输出已知公告结果；不期待它测源码，也不默认上传私有依赖清单。已进行安装和公开版本对照，结果见报告。
- [Gitleaks](https://github.com/gitleaks/gitleaks)：有公开或自有可分享样本时，用非活跃合成标记和脱敏输出验证；不先扫描实际秘密或无授权历史。未安装、未跑、未计分。

暂不把新工具加入监督排程。优先分别用独立标注数据度量源码告警、类型诊断、依赖公告和秘密匹配，分母互不混用。
