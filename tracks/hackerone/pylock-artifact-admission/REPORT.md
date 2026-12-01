# 两种目标平台的 wheel 准入实测

研究日期 2026-12-01，工作站基线 10f4466b7797ce7952035c51424d30e3418384ff。原有 26 项清单 tracks/hackerone/pypi-lock-provenance-coverage/locked.json 固定了文件，但缺少本实验需要的条件边。采用 MIT 许可的 pydantic/pydantic v2.11.3 上游 uv.lock，提交 876bf76f34f9ab313923a3428a4d4aaf00144f43。独立规范为 python/peps 提交 c2b8c13f4d01ee1de83f54de794d433a61f1a2fd 的 PEP 751，见归档原文 931–978 行。

以 Click 8.1.8 和 charset-normalizer 3.4.1 为两个根。上游只为 Click 声明一条依赖边，目标为 Colorama 0.4.6，条件是 sys_platform == 'win32'。另一个根在该锁中没有依赖。prepare.py 从这两个根的闭包导出 pylock 1.0，只保留两个明确的 CPython 3.12 原生 wheel 和 Click、Colorama 的通用 wheel。此裁剪排除了上游其他 wheel（包括纯 Python 备选）、sdist 和其他项目。结果适用于这个明确的 wheel 准入集合。inputs/uv.lock 是第三方原件，pylock.study.toml 是本研究的派生件。

Python 3.12.14 的 tomllib 解析两份 TOML，packaging 26.3 的 Pylock.from_dict、validate、select 选择目标产物，hashlib 对实际文件取 SHA-256。通过 zipfile、email 和 Requirement 独立读取 Click wheel 的 Requires-Dist，其条件为 platform_system == "Windows"。两种条件表示在所选目标上给出一致结果。初次试验仅覆盖 sys_platform，保留了 Linux 主机的 platform_system，Windows 对照断言失败。最终脚本同步设置 sys_platform、platform_system、os_name 和 platform_machine，并为两个目标显式生成标签。这里比较目标模型，无 Windows 主机安装或可运行性测试。

Linux manylinux_2_17_x86_64 选中两个包；Windows win_amd64 选中三个，多出 Colorama。两个目标为同一 charset-normalizer 名称和版本选择不同文件。四个唯一 wheel 的实测长度和摘要均与 uv.lock 及派生锁一致。每一端都验证了另一个平台的 wheel 虽同名同版本却没有兼容标签；删掉唯一兼容 wheel 后 PylockSelectError 明确报告没有匹配产物。只在内存翻转第一个字节，沿用文件名和长度，SHA-256 对照在两端均拒绝。该字节检查由脚本显式执行，Pylock.select 负责选择。实测摘要、拒绝原因见 results.txt。

文件哈希将内容与给定锁钉住。发布证明是针对产物的发布声明，签署身份还需要对凭据、签名、可信根和授权规则做独立核验。本次未取证发布声明或签署身份，也未验证上游锁的签名。未运行或安装 wheel。后续可将此固定回归用例用于核对准入程序是否正确提供跨平台环境，并在使用选定文件前核验字节。停止条件是两个目标独立对照一致且完整正负对照可重放。使用现有账户和环境，无新购或升级，实际额度消耗未知。

## 获取与离线复核命令

在本目录操作。静态输入获取阶段使用 HTTPS，验证阶段只读本地文件。prepare.py 在本地已有 wheel 时直接复用。上游文件可用下面的固定路径复取。

```sh
p=https://raw.githubusercontent.com/pydantic/pydantic/876bf76f34f9ab313923a3428a4d4aaf00144f43
curl -fsSL "$p/uv.lock" -o inputs/uv.lock
curl -fsSL "$p/LICENSE" -o inputs/LICENSE-pydantic
curl -fsSL https://raw.githubusercontent.com/python/peps/c2b8c13f4d01ee1de83f54de794d433a61f1a2fd/peps/pep-0751.rst -o inputs/pep-0751.rst
python prepare.py
sha256sum -c inputs.sha256
python -I verify.py > /tmp/pylock-readback.txt
cmp /tmp/pylock-readback.txt results.txt
```
