# WP-CLI PHP 独立云环境

方案固定上游 v2.12.0 提交 `03d30d4138d12b4bffd8b507b82e56e129e0523f`。上游 composer.json 允许 PHP 8.x，并要求 ext-curl；轻量 CSV 固定样本本身不要求 Composer 或 PHPUnit。建议从平台许可的 Ubuntu 24.04 官方签名更新源准备 PHP 8.3 CLI、同版 ext-curl 及 Composer 2。不装 PHPUnit，不拉取浮动项目依赖，不运行项目安装脚本，不扩大网络。

[准备与验收规则](PROVISIONING.md) · [官方创建界面提示](UI-PROMPT.md) · [离线版本检查脚本](verify-runtime.sh) · [脚本检查记录](draft-checks.txt)。这些是可复用配置草案，不证明软件已装、托管快照已发布或原生样本已执行。脚本在本次 Dot 执行环境仅通过语法检查并实际拒绝非目标发行版。托管实例安装与结果另记。

发布时只用于账号本人，不附加密钥、出站身份或 VPN。正式 CISA 环境及仓库正式分支不改。新任务以已准备文件系统复用为验收对象；使用原独立研发工具运行正常 CSV 一次，不重复五项既有 Python 测试。