# npm v12.2.3：发布物完整性、仓库签名与构建证明分别核验

日期：2026-12-02。独立公开源码与现有证据复核。未下载或执行包、调用 `npm audit signatures` 或接触真实目标。

- GitHub 的 v12.2.3 标签直接指向 `cfd03796843cc9ae26c7034ab99bae6c002a4ba4`（轻量标签）；GitHub 将该提交的签名状态记录为 `verified=false, reason=unsigned`。标签和提交提供可定位的源码版本，不提供已核实的签名身份。[GitHub 发布页](https://github.com/npm/cli/releases/tag/v12.2.3)
- [固定验证源码](https://github.com/npm/cli/blob/cfd03796843cc9ae26c7034ab99bae6c002a4ba4/lib/utils/verify-signatures.js#L257-L375) 区分可审计对象、仓库签名与证明；对具有仓库签名公钥的来源判断签名是否缺失，已核验的证明另计。工作区、本地或非仓库来源等不在同一统计范围。不能拿一个通过状态替代包的来源、覆盖范围或发布者身份。
- [先前归档](https://github.com/dp0qb/ai-security-workstation/blob/e6b45e14bb2e2f8e4d67aef089c2c9c80590bbd1/research/npm-bundled-artifact-20261201/result.json) 的外层包和独立 abbrev 包有实测 SRI；同时确认目标捆绑依赖在父包里存在，但其锁文件行没有独立 resolved/SRI。这次未核实两个包的仓库签名或任何构建证明。父包字节匹配不自动把对子依赖的独立身份核验变成通过。
- 准入表分别填：固定源码、实际交付字节、仓库签名、构建证明及每项覆盖范围；空白保留未知。没有新漏洞结论。

## 跨版本对照：Node Official Image 候选

[固定镜像清单](https://github.com/docker-library/repo-info/blob/4845bfecd9dad9e4165c002fd88405ddfa61832c/repos/node/remote/lts-alpine.md)记录的 Node 26.14.0 源码[内置 npm 11.21.3](https://github.com/nodejs/node/blob/v26.14.0/deps/npm/package.json)。逐字节比较：Node 内置配置和独立 npm 11.21.3 配置相同，Git blob 为 `eb20294073a65c839810fd5ea55203ec42a8b36e`。这版的 `allow-git` 和 `allow-remote` 源码默认皆为 `all`；[本文固定的 12.2.3 源码](https://github.com/npm/cli/blob/cfd03796843cc9ae26c7034ab99bae6c002a4ba4/workspaces/config/lib/definitions/definitions.js) 两项默认皆为 `none`。对实际安装环境应用准入结论前，应确认运行时版本和生效配置；源码默认值不是实测容器配置。

清单中的两个证明描述符共列出 639,580 字节的 in-toto 层，两个可运行平台共列出 130,984,224 字节的压缩层，约相差 205 倍。这是清单的分层数据量对照，不是网络实测。未拉取或运行镜像，未取得原始 OCI 索引及证明来验证描述符与主体摘要的绑定，也未验证发布者签名。
