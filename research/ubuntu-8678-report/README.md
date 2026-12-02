# Ubuntu 26.04 软件包判读候选

任务 6b0aaac4-f960-83ea-99eb-c941684010c3。入口基线 4d7ab45fcde66f60867c9334e155daaf403fbb71。依照项目 evidence-handoff Skill，已对照[原始清单](https://github.com/dp0qb/ai-security-workstation/blob/8c211aeee56d7a679098547f635e859a6a8511b3/research/ubuntu-8678/manifest.json)核验全部三份文件字节数与 SHA-256。归档 README 的 Canonical 更正邮件与 CVE 状态表共同支持此历史下限。原独立对照未重跑。

在仓库根目录执行，下面三个命令退出码依次为 0、0、0。第一条在代码变更前执行。目录与检查点沿用仓库固定的合成输入。

```sh
c=research/inventory-ambiguities/raw
r=research/ubuntu-8678-report
python patch_decisions.py --catalog "$c/synthetic-catalog.json" --checkpoint "$c/synthetic-checkpoint.json" --output "$r/before.md"
python patch_decisions.py --catalog "$c/synthetic-catalog.json" --checkpoint "$c/synthetic-checkpoint.json" --output "$r/after.md"
cmp "$r/before.md" "$r/after.md"
```

启用选项的完整入口、子进程参数与退出码见 commands.log。report.md 为实际生成的报告。报告尾部原有配对总数只统计目录名称匹配。附加表的七笔合成记录独立于目录。输入中安装编号唯一，来源和安装状态均为夹具声明。候选只接受 Ubuntu 26.04 的两个具名二进制包，逐行比较；不汇总整机，不判断启动后的进程或固件，不接收重启完成证明。此验证只支持这组输入的默认输出兼容。停止于私有研究提交回读，正式采用仍需另行审核。
