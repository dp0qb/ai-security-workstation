# WP-CLI PHP Offline：获准安装尝试与回滚

2026-11-29（UTC+8）。用户仅批准独立私有草稿安装阶段通过官方 UI 临时放行 `snapshot.debian.org`。确认草稿名与旧环境区分、Only me、全公开网络关闭。添加唯一域并保存草稿，未动正式配置；只送一次限时安装验收。设置任务界面显示约 17 秒。

任务以现有普通 agent 账号首次权限检查即停止，命令和原始错误如下：

```text
timeout 15s bash -c ': < /etc/apt/apt.conf.d/80-applied-apt-retries'
exit code: 1
bash: line 1: /etc/apt/apt.conf.d/80-applied-apt-retries: Permission denied
```

据同一任务报告，配置的快照源虽然引用 Debian archive keyring，但已设 `check-valid-until=no`。这是索引有效期设置，不等于关掉签名验证；本次没有改动该参数或进行任何验签。没有执行 APT 更新、下载包或安装，也未证实临时网络域确能从该任务访问。没有原生 PHP、Composer 2 或扩展的实际版本，没有发布或启动复用验收。

第一时间在草稿设置移除该域、关闭包管理网络，回读 `No additional domains`、公开网络 off、包管理网络 off、`Only me`、`Draft saved · Not published`。没有重试、提权、换源、付费或扩大 Docker 负载。运行成本的套餐增量未知。设置过程：[Codex 设置会话](https://chatgpt.com/local/6b0c1718-637c-83e9-80c0-6ca3b27340f5?hostId=local)。

后续仅在有明确可用的官方途径时恢复运行时安装：预装 PHP 的平台环境且费用与权限已核实，或平台授权的包配置入口提供可读、有效且签名的 Debian 发行版源，并允许正常安装；替换源或新增域不是本轮授权。此前已核对当前账号 Legacy 官方设置链接重定向主页，不再次启动相同环境。[Codex 环境指南](https://learn.chatgpt.com/docs/environments/cloud-environments) · [Debian 有效期规则](https://manpages.debian.org/trixie/apt/sources.list.5.en.html)。保留 PHP 固定正常样本与现有静态防御路径，CISA、PR #5 与四项排程不变。