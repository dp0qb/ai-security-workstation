# 公共 Python 依赖的证明覆盖：发布证明不等于构建证明

用固定 [Sigstore 4.6.0 实测依赖锁](https://github.com/dp0qb/ai-security-workstation/blob/1d57c4d7b1556fb8a29afa51880ac0fe744c427d/tracks/hackerone/sigstore-publisher-identity/source-and-dependency-lock.json) 的 26 个确切 wheel 文件名和 SHA-256，经 [PyPI Integrity API](https://docs.pypi.org/api/integrity/#get-provenance-for-file) 只读核对每个文件的公开证明元数据。不访问用户资产，不执行 wheel、安装、签名或验证被中止的 SLSA 作业。

总耗时 45.9614 秒（4 个并发请求、每个请求仅一次），有 10 个 200 响应，每个返回一份 PyPI Publish v1 证明且声明的文件名和摘要与锁完全匹配；6 个 404 响应明确返回 “No provenance available” 并给出相应文件名；另 10 个在传输层超时，不能归为缺失。16 份实际 HTTP 响应体另经独立离线进程核对字节长度、SHA-256、响应分类、证明类型和声明中的目标。已读的证明中没有 SLSA 构建谓词；对 10 个未能读取的文件不作判断。资源仅 Dot 既有云端，无新增付费，实际平台额度未见。

这一轮证明的是元数据覆盖及声明指向哪些文件，而不是签名验证、发布身份授权或递归依赖可靠性。发布者证明与构建证明不能互换，HTTP 200 和摘要声明匹配也不能替代签名验证。确切文件名很重要，例如已见到 pydantic wheel 有发布证明，但本锁指定的 pydantic-core wheel 无可用证明。面向依赖策略应分开计“有可核验记录、明确无证明、未知”，不要按包名或一次成功安装推断全覆盖。参照 [PEP 740](https://peps.python.org/pep-0740/) 与 [PyPI 消费者规则](https://docs.pypi.org/attestations/consuming-attestations/)。
