# 固定 WP-CLI CSV 实例离线运行器 / Pinned WP-CLI CSV offline runner

[WP-CLI v2.12.0 release](https://github.com/wp-cli/wp-cli/releases/tag/v2.12.0), commit `03d30d4138d12b4bffd8b507b82e56e129e0523f`. Manifest in runner.py fixes both Git blob SHA-1 and SHA-256 for [CSV.php](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/php/WP_CLI/Iterators/CSV.php) and [CSVTest.php](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/tests/WP_CLI/Iterators/CSVTest.php). The latter is checked as provenance for the case, never executed: the fixed PHP harness only duplicates the upstream normal first iteration with a local two-line CSV, verifying the entire returned row. It is not PHPUnit, production WP-CLI, WordPress, or a vulnerability test.

```sh
python3 -I -B runner.py source --verify-only
python3 -I -B runner.py source --boundary-probe
python3 -I -B runner.py source
python3 -B -m unittest discover -v
```

Runner processes local source only. It restricts valid input to known source bytes, stages only the class, constant fixture and fixed PHP harness in a private directory, then rechecks bytes inside separate unprivileged PID and net namespaces. It preserves ordinary UID, requires only loopback and no external routes, does not elevate host permissions, strips child environment, does not invoke a shell, sets bounded CPU/runtime and fixed PHP CLI options (no ini load, URL include/fopen disabled, scope open_basedir). The OS net namespace is the network control; PHP options are supplementary, not a general PHP sandbox. If any gate fails there is no fallback. Admit only an existing recognized system PHP CLI; no installing, fetching from the runner, user devices, listeners, command payloads, or target interaction.

实际结果：官方 pinned 文件两份哈希验证通过；命名空间探针退出 0（只见 lo、零 IPv4/非回环 IPv6 路由、UID 不变），不执行 PHP；默认执行路径明确退出 69：该环境没有可用 PHP CLI。因此 **未运行 PHP 或上游测试套件**，不能描述为本地 PHP 通过。单元测试的模拟子进程仅检查 argv、环境、超时、固定暂存和拒绝门禁，不是 PHP 实测。没有付费/安装；精确计费未知。
