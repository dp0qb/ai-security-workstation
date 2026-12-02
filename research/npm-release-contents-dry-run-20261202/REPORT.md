# npm 发布清单回归

任务 npm-release-contents-dry-run-20261202。委派来源 6b0aaac4-f960-83ea-99eb-c941684010c3。任务记录、统一技能索引和 evidence-handoff 取自 1be92f4c5112e6d1f91ff140aa75f4a3434b349d。归档只含本报告、夹具生成和断言程序、两项版本命令与三项 dry-run 的原始双流及退出码、三份逐文件对照和完整性清单。

Node v24.22.3，npm 11.19.1。运行 python3 run.py raw（输出目录须尚未存在）。每个包在独立临时目录生成。默认组未声明 files，三组都含根 .npmignore。files 组仅新增 files=["dist"]，最后一组仅新增 dist/.npmignore。

默认组包含 internal/notes.md，排除 dist/draft.txt。files 组排除内部文档，却包含 dist/draft.txt。子目录规则使草稿再次排除。三组均包含 package.json、entry.js、README.md、LICENSE 和 dist/public.txt。程序逐一核对完整清单及运行前后夹具文件集合；三组与预期一致，退出码均为 0，stderr 为空。维护者允许整个目录时，应检查其内部文件，并将所需的排除规则放在适当层级。

观测仅涵盖这个 npm 版本的本地 dry-run 和这些虚构文件。README、LICENSE 和 main 指定的入口均未列入 files，仍被收录。没有运行入口或生命周期脚本，也没有执行发布、签名验证、漏洞或 registry 测试。
