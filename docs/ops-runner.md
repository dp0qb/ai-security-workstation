# 官方 KEV 离线交接

外层已批准的连接在私有临时目录中准备两个常规文件。先从已验证的私有 origin 读取 ops-state 的 tip，记录完整提交号，按该提交取 ops/checkpoint.json，保存为 checkpoint.json。核对同一提交 ops/manifest.json 里的 checkpoint_sha256。如有失败或待处理任务，走原队列恢复流程。

在 GitHub 连接上调用 fetch_file，仓库固定为 cisagov/kev-data，ref 为 develop，路径为 known_exploited_vulnerabilities.json。取返回的 blob SHA，再对同一仓库调用 fetch_blob。将完整内容按原字节写到同名文件，勿解析重排、补换行或输出日志。外层记录该次交接的原始 SHA-256。只有这条可信读取链建立来源；自行填写 SHA 或替换输入目录无法证明来源。代码仅从私有仓库的审核提交运行。工作目录及文件只允许外层写入。

在输入临时目录执行（CODE 指私有代码检出目录）：

```sh
python3 -B "$CODE/ops_runner.py" --git-blob "$BLOB" --raw-sha256 "$RAW_SHA256"
```

命令成功时输出新的私有 /tmp 目录。核对其中 manifest 的两个输出 SHA-256，使用 kev_digest.py 的 restore、report、checkpoint 命令在空临时数据库重建并逐字节比较两个文件。相同输入保留原报告及游标。错误以非零退出码返回，原状态可继续使用。

仅供已有授权的根工作流发布：以读取的 ops-state 提交为唯一父提交在隔离检出中准备三个 ops 文件。保留既有发布 manifest 契约，在根工作流中填充运行时间、代码提交及原有统计字段，并核对本次证据。相同检查点及报告跳过发布。确认只有预期文件变更后一次提交，普通 git push origin HEAD:refs/heads/ops-state；禁止 force、自动 rebase 或合并旧候选。普通 push 拒绝并发分叉时，弃置候选，从最新 tip 重新核对数据与队列后运行。遇到删除或改写分支应停止发布并由 owner 处理。既有根工作流须维持分支只前进的约束。验证结束后外层清理暂存输入和结果目录。
