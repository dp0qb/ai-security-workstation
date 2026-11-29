# WP-CLI PHP 托管环境：实际创建记录

2026-11-29（UTC+8）。使用 [现行 Codex Cloud 环境页](https://chatgpt.com/settings/codex-cloud) 的 Create environment，选择现有已授权工作站仓库。创建新设置会话；环境默认名称与旧配置重名，引导任务按默认拒绝只读检查，未安装和未改正式配置。随后在列表看到单独的 Unpublished 条目，已将新条目命名 `WP-CLI PHP Offline`。刷新后回读新草稿和原私有环境各自独立。未选择 Publish。

设置会话（UI 显示活动约 45 秒）报告 Debian 13.7、当前运行工具未准备、配置的 Debian 官方快照域不在有效允许列表、无本机包索引，唯读访问平台 APT 配置报 Permission denied。会话 checkout 的 work 分支未含研发固定提交，须在获准工具下重新固定到 ceeae16b1cdd00c6a3051cbbc3308a3523ad203c；不得将自动 checkout 视为成果。只读状态证据：[设置会话](https://chatgpt.com/local/6b0c1718-637c-83e9-80c0-6ca3b27340f5?hostId=local)。

Debian 分支的理论兼容组合为 [PHP 8.4 CLI](https://packages.debian.org/trixie/php8.4-cli)、[同版 cURL 扩展](https://packages.debian.org/trixie/php8.4-curl) 和 [Composer 2](https://packages.debian.org/trixie/composer)。这些是发行版公开条目，不是账号快照候选或实际版本，不把 Ubuntu 8.3 方案套进 Debian。WP-CLI 固定版本 composer.json 允许 8.x 并要求 ext-curl。支持 Debian/Ubuntu 的新版离线检查脚本通过 bash -n；在 Dot 云端因缺少 PHP 或 Composer 正确退出 69，尚无正向测试。上一轮的 Python 护栏不重复。

[Legacy 官方文档](https://learn.chatgpt.com/docs/environments/cloud-environment)和 [universal 参考镜像](https://github.com/openai/codex-universal)支持 PHP 版本配置；此次在当前登录账户打开官方 Legacy 设置 URL，重定向回主页，未发现可操作的 Legacy 设置，没有创建或计费运行。此观察不代表所有账户或集成均不可用。

没有更改网络权限、安装、拉新容器或发布。没有 PHP 原生执行、样本通过或新任务复用证据。进一步交付条件：确认新草稿上存在用户授权且平台准许的签名发行版来源和原生安装权限；否则保留阻塞，绝不通过改系统权限或换路由绕过。若获准，先在独立草稿仅以安装所需的官方来源准备并验证精确版本、签名与包来源，然后移除临时域、关闭公开及软件包网络，复核后再发布私有快照。最后从新任务读取同一工具链版本及已准备文件、运行冻结正常样本一次，不复跑 Python 测试；须实测资源，额度增量尚不明。正式 CISA、PR #5 与四个排程均不变。