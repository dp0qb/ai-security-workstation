# Symfony 依赖上下文复核：平台检查已通过，项目安装未完成

固定 Symfony Demo v2.9.0 及原有分析源提交；Composer 2.11.3 下载通过官方 SHA-256 核对。最初按 composer.lock 检查得退出 2，缺 dom、simplexml、xml、xmlwriter。核对 Debian 签名索引、有效期及软件包 SHA-256 后，在工作区解包与 PHP 8.4.28 同版本的 php8.4-xml。未更改系统目录。重复 Composer 锁定平台检查退出 0，缺少的四项均通过；mbstring 由锁定的官方 Symfony polyfill 满足。

Composer 使用既有公开锁、无账号凭据、禁用插件与项目脚本，在设定的 80 秒范围内尝试安装 156 项锁定依赖，退出 124。仅有下载进度，不能据此认定网络或平台明确拒绝，也不能写成 vendor 已完成。此次没有生成项目容器、没有执行带框架上下文的 PHPStan，更没有运行应用授权测试。下一次只在可验证的完整依赖能取得时恢复；优先继续其他不依赖 Symfony 的任务。不要重新运行上次无 vendor 产生的 113 条符号提示。使用 [Composer 锁定平台检查说明](https://getcomposer.org/doc/03-cli.md#check-platform-reqs) 区分平台要求与真实依赖可用性。
