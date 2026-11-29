# Dot 云端原生 WordPress 与完整 WP-CLI（CLI 工作流）

2026-11-29 · Dot 云 Debian 13.7 amd64、原生 PHP 8.4.28。固定 WP-CLI v2.12.0 PHAR + WordPress 7.0.9 + WordPress.org SQLite Database Integration 3.1.3。本轮完成真实应用数据持久化，不是 CSV/参数模块重测。

## 已执行、可核查

- 在普通 UID 的独立 PID/网络空间中执行完整 WP-CLI PHAR，确认仅有回环、无外部路由。真实通过 `cli version`、`core version`、`core install`（无邮件）、`core is-installed`、站点选项读写、草稿创建及读回。样本数据完全自有；未记录临时密码，未连接该占位域。
- 执行结束退出 0，实际 4.543 秒（用户 CPU 3.363 秒、系统 CPU 1.163 秒）。第一次建立夹具时重复声明 ABSPATH，污染机器可读输出，流程停止；改成标准条件声明后，用新的空数据库完成整个流程。初次 `siteurl` 读回还揭示了本地子目录路径，不当成漏洞；最后只断言实际需要的隔离主机和保存的数据。
- 第二种检查路径使用 Python SQLite 只读直读：`quick_check=ok`、两项选项正确、仅一条目标草稿，确认数据库实际在 document root 外且文件权限 0600；wp-config.php 也为 0600。两次读取没有再安装应用。
- **控制结论：** `--skip-plugins` 并不关闭数据库 drop-in，本次 SQLite 在设置该开关时仍工作。这与固定 WordPress 7.0.9 的 `wp-settings.php:136` 和 `wp-includes/load.php:706–714` 的专门 `db.php` 加载路径一致。对可复用的本地审查，需实际锁定并核对 drop-in 文件，不以 CLI 开关替代可信工作目录和已核验源码。实验配置还关闭了 WordPress cron、外部 HTTP、自动更新和编辑器；只验证离线进程、文件权限和数据库位置，不声称已测试浏览器、网络配置项在生产的强制效果或渗透情形。
- [执行输出](app-observed.txt) · [SQLite 只读回读](db-independent.json) · [准备校验](staging-evidence.txt) · [两份新增包摘要](extensions.jsonl)。

## 最小依赖及来源

- [WordPress.org WP-CLI 签名指南](https://make.wordpress.org/cli/handbook/guides/verifying-downloads/) · [固定 WP-CLI 官方发布](https://github.com/wp-cli/wp-cli/releases/tag/v2.12.0)。从官方 release 下载 PHAR（7,142,777 B）、分离签名和上游公钥。实际 `sqv` 验证签名指纹 `63AF7AA15067C05616FDDD88A3A2E8F226F0BC06`，另比对 GitHub 官方发布 SHA-256。原始下载名映射：`wp-cli.phar` ← `wp-cli-2.12.0.phar`，`wp.1` ← 同发布的 `.phar.asc`，`wp.2` ← [官方公钥](https://raw.githubusercontent.com/wp-cli/builds/gh-pages/wp-cli.pgp)。
- [WordPress 发行档案](https://wordpress.org/download/releases/)的 `wordpress-7.0.9.tar.gz`（29,554,223 B）匹配官网通过 HTTPS 发布的 SHA-1；本地 SHA-256 固定用于重现，不声称独立数字签名。[官方插件目录](https://wordpress.org/plugins/sqlite-database-integration/)的 `sqlite-database-integration.3.1.3.zip`（243,270 B），将内部全部 41 个文件的 SHA-256 与 [WordPress.org 官方版本清单](https://downloads.wordpress.org/plugin-checksums/sqlite-database-integration/3.1.3.json) 精确比对；单独锁 ZIP SHA-256，不冒充签名。
- 复用 [Dot PHP 锁](../dot-php/README.zh-CN.md)，从已签名 Debian trixie-security 索引核对匹配 PHP 的 common/sqlite3 两包（830,376 B），仅用户目录解包，无系统写入，无 Composer、PHPUnit、Docker 或数据库服务。PHP 启用 PHAR、iconv、PDO、PDO SQLite、SQLite3。不新增付费服务，精确额度未知。

## 用固定缓存重建

1. 将 `stage.py` 和列出的固定公开文件放入新的私有目录，先用 `python3 -I -B stage.py` 验签、摘要核对，并安全展开，否则停止。所有预期 SHA-256、上游文件名与版本都已锁定。不把过期历史锁用于生产软件。
2. 以普通用户、现有允许的用户/网络/PID 命名空间运行：从该私有目录设置空 HOME，`timeout 45 unshare --user --map-current-user --net --pid --fork --kill-child env -i HOME="$PWD/home" PATH=/usr/bin:/bin LC_ALL=C /bin/bash <本目录脚本的绝对路径> <已核验PHP前缀> "$PWD" "$(readlink /proc/self/ns/net)"`。先建立私有 home 目录。网络/PID 前置不满足则脚本失败，不启服务。只执行固定正常命令，不使用生产 WordPress 文件。
3. 在应用目录运行 `python3 -I -B readback.py`。不得上传 SQLite 文件、密码或宿主内容。本轮只发布脚本、锁、输出和字段级证据。

下一步无须重复该工作流。只在有明确用途时，从本地 CLI 进入自有回环 HTTP 并验证保护配置；不对外提供服务，不扩大权限。正式 CISA、PR #5、四项排程未改。
