# 印刷间更新演练｜内部样品

虚构印刷间的三条记录中，值班人员应先更新共享库，再核实更新后的重启记录。三条记录均无部署完成证据。

| 虚构记录 | 安装证据 | 值班判断 |
| --- | --- | --- |
| DEMO-press-cli | Ubuntu 26.04 官方 openssl，已安装 3.5.5-1ubuntu3.5 | 这个包达到更正下限。更新后是否重启仍待核实。 |
| DEMO-press-library | 同发行版官方 libssl3t64，已安装 3.5.5-1ubuntu3.4 | 仍低于下限，需更新该库。 |
| DEMO-shelf-cache | openssl 缓存标有 3.5.5-1ubuntu3.5，只有下载记录 | 先查实际安装清册。缓存版本不足以判断部署。 |

**供审批的事实。** Canonical 的 USN-8678-3 对 CVE-2026-75803 更正了 Ubuntu 26.04 两个官方包的历史下限，并要求更新后重启。安装判断仅适用于所列包和安装记录。原始报告在章节中给出 CVE、公告链接、适用范围和逐行判断；交接 JSON 以公告号为 fact_id，在 statement 中保留 CVE、包名、版本和重启要求，在 conditions 中保留判定范围，在 source 中保留同一公告地址。审批人只会看到这一条公开事实及条件，值班人员还能看到虚构记录及下一步。[Canonical 更正公告](https://lists.ubuntu.com/archives/ubuntu-security-announce/2026-August/011102.html) · [已保存的来源说明](https://github.com/dp0qb/ai-security-workstation/blob/8c211aeee56d7a679098547f635e859a6a8511b3/research/ubuntu-8678/README.md)

**实际复核。** 在本目录运行 `python3 review.py > review.stdout 2> review.stderr`，将 [原始报告](raw.md)、[交接材料（待审批）](handoff.json) 与样品清单逐项比对，结果见 [复核输出](review.stdout)。安装记录和内部标记均为新造假数据。没有真人评阅或实际安装、重启观测。

**接口局限。** 报告入口输出 Markdown，导出 CLI 读取结构化归档与清单。本次按报告的公告号手工对齐公开事实，再分别核对两端文件。导出程序没有从 Markdown 直接提取事实，也不判断清单的事实真伪或授予审批。原始报告自带合成目录演示和配对总数；它们与本页三个 Ubuntu 安装记录分别计数。

**复跑与回执。** 从报告入口提交 cba8c108e9308aae96a88307a3084a2bfd222b47 的仓库根目录运行以下命令（固定 CLI 提交需已存在于本地 Git 对象库）。本次通过 GitHub 文件接口读取同一原件，blob 核验见 run.sh。两个入口的完整命令及重定向见 [run.sh](run.sh)。报告 stdout、两个入口 stderr 及复核 stderr 均为空；导出 stdout 原样保存为 handoff.json。[退出码](exits.txt)

```sh
git show 9cb6a0e154b0d5647e7b002277beb02798fe242f:research/editor-export/export.py > /tmp/sample-export.py
sh research/ubuntu-fact-sample/run.sh
cd research/ubuntu-fact-sample
python3 review.py > review.stdout 2> review.stderr
```
