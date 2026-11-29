# 可替换 WP-CLI PHP 执行后端（尚未触发）

本文件夹的 .yml.in 是惰性模板，不是 GitHub 工作流；不会因归档触发。仅使用现有私有库的独立分支，正式分支不可进入触发集合。移入 .github/workflows 前必须通过实际所属账号的当前剩余额度、无费用硬停（或无有效付款方式）和可用 Actions 执行权限，否则不触发。公开 Runner 镜像清单不是实际账号额度或已执行证据。工作流权限为空，不检出私有仓库内容、不引用 secrets、不存储 artifact/cache、不安装工具、不向外传输结果。加载精确公开源码，来源和内容不符即停；仅在干净子进程执行冻结正常 CSV 数据。GitHub Runner 自身有网络用于获取公开文件，PHP 级限制不等于主机级网络隔离。

替换后端接口：固定上游 commit + Git blob + SHA256、固定正常 CSV 输入、stdout 精确 ordinary_csv_ok、stderr 空、退出 0；另记已观测 PHP 版本、执行端和运行记录。既有 Python 执行器继续支持真正独立网络空间的后端。不要把后端准备、YAML 审查或公开 Runner 软件版本标作样本通过。