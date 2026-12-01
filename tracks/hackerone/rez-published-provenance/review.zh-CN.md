# Rez 3.5.0：发布证明、构建证明和构建依赖不同

实际下载 PyPI 的 2,551,154 字节 wheel，仅作数据，不安装执行。SHA-256 与 PyPI 文件记录一致，并匹配 [发布文件列表](https://github.com/AcademySoftwareFoundation/rez/releases/expanded_assets/3.5.0) 和两份公开证明内的 subject。留存官方 API 原始 JSON、工具输入和输出。

证明一为 PyPI Publish；证明二为 SLSA 构建来源。后者只列 1 项解析材料，即 [固定版本的仓库源码](https://github.com/AcademySoftwareFoundation/rez/blob/c463aab2bd430c8f46d8d77ec2344a19ce8e7013/.github/workflows/pypi.yaml#L7-L44)，未列同一工作流实际安装的 Python build 前端或版本。不能从证据空白判断它是否安全、不安全或没有运行，也不能把源码材料当成递归依赖链。此实测为下载字节哈希及公开声明内容核对，没有对两个 envelope 做密码学验签。代码和证明字段均只作数据。
