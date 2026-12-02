# Ubuntu 修补下限的离线对照

仅核对 CVE-2026-75803 的历史下限。假设各行版本来自对应发行版的官方包，重启证据如为 true，表示在本行全部更新之后。运行 ./check.py（Python 3.10+ 标准库及 dpkg），逐行输出比较参数、退出码、包版本判定及部署判定。退出码 0 表示该包达到下限，1 表示未达到。EDK II 使用源包版本。

* 2026-08-25，[USN-8678-1，Update instructions](https://ubuntu.com/security/notices/USN-8678-1) 列出 openssl 与共享库。26.04、24.04 的库为 libssl3t64，22.04 为 libssl3。三版原下限依次是 3.5.5-1ubuntu3.4、3.0.13-0ubuntu3.15、3.0.2-0ubuntu1.29；更新后要求重启。
* 2026-08-31，[USN-8678-3 邮件，Summary、Update instructions 与 References](https://lists.ubuntu.com/archives/ubuntu-security-announce/2026-August/011102.html) 将 26.04 的两个包修正至 3.5.5-1ubuntu3.5，仍要求重启。Details 一处写 USN-8673-1，与摘要和尾部引用不一致。更正关系由摘要、引用和 CVE 状态表共同支持，只针对本 CVE 与发行版。
* [Canonical 状态表和 Notes](https://ubuntu.com/security/CVE-2026-75803#status)（页面标记 2026-10-05 更新）核实上述三个 OpenSSL 下限。独立源包 edk2 在 26.04、24.04 下限分别为 2025.11-3ubuntu7.3、2024.02-2ubuntu0.10，22.04 标为不受影响。edk2-hwe 在 26.04 另标 Vulnerable。OpenSSL 公告的重启要求和版本号均不能用于证明固件部署。

夹具只回答这些虚构组合的历史问题。旧版与更正版的上游号均为 3.5.5；旧版即使有重启记录仍需更新。混合修订只满足一个包。两个包均达标且缺少重启证据时，部署完成待证。EDK II 的运行中固件、真实机器的包来源、版本及启动记录均未检查。当前更新建议应核对当时的发行版状态。

交接依据：项目修订 ad9671b45cc307407f0d164585c7ff639f005980 的 docs/v3/skills-index.zh-CN.md 和 .agents/skills/evidence-handoff/SKILL.md。父任务 6b0aaac4-f960-83ea-99eb-c941684010c3。原始输出 results.jsonl；manifest.json 记录交付字节。复核到固定提交即停止。
