# Python 部署的直接依赖清单

基线 bb770e276ea5f8f22b731f0524bb61a2965f1536。已读统一 Skills 索引及既有 PyPI 证明覆盖报告。本实验仅读取本机 dist-info，用 importlib.metadata 查询发行包、用 packaging 26.3 解析 Requires-Dist 和求值。原始字段摘自已安装 AnyIO 4.14.2 的 METADATA，见 evidence/anyio.metadata-headers。未导入受检包。

Linux / CPython 3.12.14 下，四条声明中默认仅 idna 和 typing_extensions 适用且满足版本。exceptiongroup 仅在 Python <3.11 适用；trio 是声明的 extra。显式选择 trio 后增加一条适用且本环境缺失的依赖。把所有字段并入默认清单会多计两条，只取无 marker 字段会漏掉 typing_extensions。

自有对照验证默认必需项缺失、可选项转为缺失、Windows 与 extra 合取在当前环境始终为假、Linux 与 extra 析取在默认环境已生效、extra 大小写及分隔符归一化、已安装版本不满足。未声明的 extra 单独报错。环境不适用表示在当前平台及根包所有声明的 extra 上都不成立。

在本目录执行 python verify.py。五个子进程逐条对照预期，详见 evidence 下同名 stdout、stderr、exit。正常生成清单时即使发现缺失也返回 0，未知 extra 返回 2；断言测试整体返回 0。对照预期固定于实测环境。程序只盘点一个发行包的直接声明；未递归求解依赖、验证其他解释器或平台、推断部署时选择的 extra 或核实直接 URL 来源。元数据可见性不能证明运行时导入成功。
