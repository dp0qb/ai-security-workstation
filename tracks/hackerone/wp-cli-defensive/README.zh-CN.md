# WP-CLI 专项：固定源码与离线执行边界

固定上游：官方 WP-CLI v2.12.0，提交 `03d30d4138d12b4bffd8b507b82e56e129e0523f`，本轮不声称是最新，也不把活动范围扩展到 WordPress 服务。个人账户资格留待提交阶段；不是防御研发前置。GitLab 仍是备用。

## 架构和信任边界

- **启动与调度。** 启动阶段 LaunchRunner 将控制交给 Runner；Runner 解释参数、发现全局/项目配置、选择命令，并在需要时加载 WordPress。Dispatcher 的 CompositeCommand 查找子命令；单独迭代器测试不经过这条链。
- **输入、配置和扩展。** Runner 可从进程环境和目录层级发现配置；Configurator 解析/合并 YAML；包自动加载有独立入口。工作目录、HOME、环境、配置文件及所加载的本地 PHP 扩展属于操作者应控制的输入。验证时不得启动未知 checkout、项目 YAML、真实站点、已安装扩展或远程别名。配置可指定扩展是预期能力，不是安全问题证据。依据：[官方配置参考](https://make.wordpress.org/cli/handbook/references/config/) · [官方信任模型](https://make.wordpress.org/cli/handbook/contributions/security-vulnerability-reporting/)。
- **防御评估。** CSV 和 Transform 是合适的独立正常功能样本。通过固定源码和普通数据、明确期望输出，可避免用仓库级引导过程来初始化测试；不能据此确认 CLI 启动、全局配置、WordPress、网络或任何漏洞。无新安全问题或评级。

## 实际执行

- Dot 云端和一次独立 Codex Cloud 检查均未在当前 PATH 中找到 PHP、Composer、PHPUnit。独立 Codex 的三个探测退出均为 1，stdout/stderr 为空，未执行 Transform 的三个用例。该轮独立任务耗时 18.785 秒；检查命令耗时不能替代任务耗时。[Codex 任务](https://chatgpt.com/local/6b0bc163-18c4-83e9-b496-57097c05e01f)。此观察不代表所有 Codex 环境均无 PHP。[Legacy 环境官方说明](https://learn.chatgpt.com/docs/environments/cloud-environment)与当前配置分开。
- Dot 用独立编写的固定 CSV 运行器校验上游类和官方测试文件字节；5 项 Python 护栏单元测试通过，根任务重复核对相同结果。实际隔离探针在当前云端无提权切换、普通 UID 不变，观察到独立 PID/网络命名空间、仅 lo、没有 IPv4 路由或非回环 IPv6 路由，退出 0。原生执行明确因 PHP 缺失退出 69，**没有 PHP 样本通过**。命名空间结果不是 PHP 环境、容器限制或系统全面安全的证明。
- 保留已有 evidence-handoff、V3 索引和报告判断原则，新增只适用于已证明边界的明确调用 Skill。未验证自动发现。没有放开网络、安装软件、扩大容器负载或在目标上执行。启动前包含额度周限额剩余 93%，额度币 0，自动充值关闭；未购服务，准确增量用量未知。
- 退出记录及原始可复核结果见 [本目录证据](evidence/)，[运行器](runner.py) 与[测试](test_runner.py)。结项边界：本阶段完成源码地图、护栏与两环境工具存在性核对；原生测试未验收。下一次仅在现有、原生可用且支持离线的 PHP 环境被确认时，直接运行固定普通样本，不重跑前置检查、不因账户等待。若没有这样的环境，持续做有实际用途的公开防御分析，不重复启动缺 PHP 的同类环境。

## 本次所读固定源码索引

- [composer.json](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/composer.json) · Git blob `0b2810ee585c132a8c3b36c11adeeccff49655ba`
- [php/WP_CLI/Bootstrap/LaunchRunner.php](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/php/WP_CLI/Bootstrap/LaunchRunner.php) · Git blob `a7a1f7c179bbb63587a247a6fb33dcb86f42541a`
- [php/WP_CLI/Configurator.php](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/php/WP_CLI/Configurator.php) · Git blob `47dad255b053ced4ddff1244568ced865d9e786a`
- [php/WP_CLI/Runner.php](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/php/WP_CLI/Runner.php) · Git blob `7b0bec51f4745fb640f4231f479229eee6e65bb7`
- [php/WP_CLI/Iterators/Transform.php](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/php/WP_CLI/Iterators/Transform.php) · Git blob `42b7799e4ceb15b42e8f68f0d8d40a8ec011f27e`
- [php/WP_CLI/Iterators/CSV.php](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/php/WP_CLI/Iterators/CSV.php) · Git blob `d6688b5b754402bb32541c5ce6d157d42f123daa`
- [php/WP_CLI/Dispatcher/CompositeCommand.php](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/php/WP_CLI/Dispatcher/CompositeCommand.php) · Git blob `f69ed009b495b35ffc6db105d7fd1163cae90e8e`
- [php/WP_CLI/Bootstrap/IncludePackageAutoloader.php](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/php/WP_CLI/Bootstrap/IncludePackageAutoloader.php) · Git blob `46b6fe48b501545f59ba45bce5c444a0e20c019d`
