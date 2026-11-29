# Dot 原生 PHP 最小运行（已执行）

2026-11-29 · Dot 自身 Debian 13.7 amd64 云端 Linux，UID 1000。没有安装系统软件、sudo、Docker、Codex Cloud、GitHub Actions 或个人设备。平台的系统 APT 配置读取权限不变；直接用当前环境本来可达的 Debian 官方 HTTPS 仓库、已有发行版钥匙和 `dpkg-deb -x` 把字节已核验的包解包到普通用户目录，不调用包配置脚本、不改系统目录或网络设置。

- `sqv` 检验 trixie 与 trixie-security 的 InRelease 签名；安全仓库带有效期 2026-12-06，稳定仓库未发布该字段，另要求签名日期不超过 60 日。两份包索引与签名清单的 SHA-256 和大小一致。非信任钥匙提示未被视为验证成功，针对每个 feed 只接受现有对应发行版钥匙；sqv 成功退出且输出有效签名指纹。
- `php8.4-cli` 8.4.28-1~deb13u1 及唯一观察到缺失的动态库 `libargon2-1` 合计 1,899,956 字节；包的内容和提取后关键文件都记录固定摘要。首个只含 PHP 包的版本检查因缺 `libargon2.so.1` 退出 127，补齐该已验证库后 `php -n -v` 成功。其他库由宿主已有 ABI 提供；不是可跨所有 Linux 的完整发行包；未安装 Composer、PHPUnit、curl 扩展或 WordPress。
- **实测**：在新目录还原已验两份包，库与 PHP 二进制无变；在干净环境、独立 PID/网络命名空间、普通 UID 不变且仅有回环时运行固定 CSV。固定上游 [CSV.php](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/php/WP_CLI/Iterators/CSV.php) 的 Git blob 和 SHA-256 一致。原生 PHP 8.4.28 返回 `ordinary_csv_ok`（stdout 16 B，stderr 0 B，退出 0，0.083 秒），未启动 WordPress 或执行网络交互。两次较早的运行器预检查分别因空 IPv4 路由表格式和 shell 引号问题终止，均未运行 PHP 样本；修正后执行一次正式样本。
- **恢复**：用 [restore.py](restore.py) 在另一干净目录从两份固定包缓存恢复，独立进程核验包及二进制摘要后报告相同版本，退出 0。不是平台跨新任务的证明，待另一独立任务只恢复版本、更不重跑样本。冷恢复默认可从 Debian 官方固定路径读取；旧包撤架、身份不符或平台网络拒绝都按失败处理，不拉替代未知软件。历史锁用于重现，不替代新版本的签名与新鲜度核验。
- 采集索引、校验、提取与运行记录都可查。平台额度精确增量未知，无新增付费。正式 CISA、PR #5 与四项排程不动。

运行：`python3 -I -B restore.py <新路径> --offline-cache <包缓存>`。已有固定包时不联网。需要一次正常样本时，从官方固定提交取 CSV.php，把 [smoke.php](smoke.php) 和 [fixture.csv](fixture.csv) 放入只含这些样本文件的私有目录，从恢复得到的 prefix 运行 `bash run-fixed.sh <prefix> <样本目录>`。当前只校验 CSV 子模块功能，不外推 WP-CLI 命令或安全机制的运行表现。