# WP-CLI v2.12.0 配置来源及离线调用审阅 / Invocation policy review

本次仅审阅固定 WP-CLI v2.12.0 公共源码和本地合成调用计划。固定提交：03d30d4138d12b4bffd8b507b82e56e129e0523f。未执行 wp、PHP、WordPress、插件、包，也未确认实际运行权限、二进制来源或网络隔离。

|审阅点|固定来源与防御控制|
|---|---|
|全局和项目配置路径|[Runner.php:150–217](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/php/WP_CLI/Runner.php#L150-L217) 显示 WP_CLI_CONFIG_PATH 只是全局配置选择；项目配置仍从工作目录向上寻找。使用自有 0700 临时区、固定空全局 YAML、向上排除项目配置及 WordPress 引导文件；不执行仓库内发现的 WP-CLI 配置。|
|实际合并规则|[Runner.php:1061–1104](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/php/WP_CLI/Runner.php#L1061-L1104) 分别合并全局、项目和运行时参数，可能先解析别名。不要以为末端一个开关足以取代源头隔离。限定确切命令和 argv，不允许别名、其他运行方式、站点路径或身份选项。|
|环境及启动扩展|[Configurator.php:71–97](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/php/WP_CLI/Configurator.php#L71-L97) 会吸收 WP_CLI_REQUIRE；[配置项](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/php/config-spec.php#L39-L76) 含跳过包、插件、主题及预加载项；[启动处理](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/php/WP_CLI/Bootstrap/LoadExecCommand.php#L23-L37) 存在 early load，不能仅靠插件开关。只允许白名单替换进程环境并使用空目录；不继承任意 PHP/WP-CLI 环境、require 或 exec。|
|边界不是参数|[官方配置文档](https://make.wordpress.org/cli/handbook/references/config/) 明确 skip-plugins 不涵盖 must-use 插件。跳过标志只是额外约束，不能证明未加载 WordPress，也不构成运行时隔离。对任何后续允许的本地测试，另核验固定可执行文件、无 WordPress 挂载、只读范围、普通 UID、隔离网络、不带凭据。|

The checker statically admits only one declared version-only plan. It compares exact bytes for an empty mapping (not a general YAML parser), rejects a duplicate JSON key, requires the configured HOME, cwd, package and cache directories to be private/empty, checks upward-discoverable paths, and requires an exact argument and replacement-environment structure. Path values in plan.json are relative identifiers resolved by a future approved launcher against the same private root; **this checker is not a launcher**. It does not verify runtime executable existence, bundle hash, Composer/package metadata, operating system network controls or safety of a bootstrap. An accepted declaration does not authorize invocation. Runtime checks must be separate and apply to the actual process. Do not use this check for arbitrary user WordPress YAML or remote configurations.

实际结果：Python 标准库单元测试 9/9；CLI 通过样本退出 0，增加普通空父目录配置后退出 1，未执行 WP-CLI。复制到本地临时目录可重跑：
```sh
python3 -B -m unittest discover -v
outer="$(mktemp -d)"
python3 -B fixture.py "$outer/clean"
python3 -I -B check.py "$outer/clean"
```
