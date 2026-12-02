# Node.js 包消费端回归

复跑命令 `./run.py > evidence.jsonl`。需要 Python 3、Node 和 npm。此次脚本退出 0。证据每行记录一次子进程的工作目录、完整参数、标准输出、标准错误和退出码。

Node v24.22.3、npm 11.19.1。临时生成无依赖 fixture-colors@1.0.0，离线打包并在独立消费项目安装本地 tgz。根入口按 require/import 分别返回 root-cjs/root-esm；公开子路径 palette 在两种模式均返回 blue。四次退出 0。internal.cjs 位列 tarball 的五个文件中，但不在 exports 中；两次普通包子路径导入都得到 ERR_PACKAGE_PATH_NOT_EXPORTED，探针记录错误码并退出 1。本次未发布到 registry。

工作站技能索引与任务记录取自 34428e064081ffd33f0b347a250904e939727f35。沿用[已有 npm 发布清单证据](https://github.com/dp0qb/ai-security-workstation/tree/9f5c8d8629029c6bbcab8808f202dc5124f2fe5e/research/npm-release-contents-dry-run-20261202)，本次只制作一份包供消费测试。支持范围限本次运行时、包和两个显式入口。清单、安装与六项导入断言完成即停止；任一命令或断言偏离预期就以失败结束。
