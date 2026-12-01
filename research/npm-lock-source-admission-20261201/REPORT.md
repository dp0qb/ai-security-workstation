# npm CLI 锁文件的来源准入

样本为 npm/cli 12.2.3，固定提交为 787f1520fa412e91a5792468f1c7f25b166867a6。提交日期 2026-11-18，主题为更新分诊工作流。项目本体使用 Artistic-2.0，各依赖保留各自许可。输入来自 Git 对象读取，未检出或运行上游代码。[锁文件](https://github.com/npm/cli/blob/787f1520fa412e91a5792468f1c7f25b166867a6/package-lock.json) · [许可](https://github.com/npm/cli/blob/787f1520fa412e91a5792468f1c7f25b166867a6/LICENSE)

|v3 packages 条目|数量|入库时应核对的证据|
|---|---:|---|
|项目根|1|项目 Git 提交与根清单|
|workspace 链接及目标|16 + 16|逐个核对根声明、链接位置、目标清单名称和版本及固定提交下的目标树；清单列出 16 个树 ID|
|显式 registry URL|394|对应 343 个不同 URL；全部带 SHA-512。绑定有效 registry、包名、版本、tarball URL 和压缩字节摘要；仅抽取两份产物实测|
|缺少 resolved 和 integrity，带 inBundle|191|要求能定位实际交付的父包并核验其字节、成员路径与内容；标志本身不能证明某个归档含有成员|
|缺少两字段，未标 inBundle|584|暂缓独立产物准入，补来源及字节证据。相同版号不足以推断下载位置|

共 1,202 条。用 git ls-tree 逐路径查上述 775 条的 package.json，191 条中有 28 条在此提交有对应文件，584 条中有 7 条。可将这 35 个路径作为源码快照继续审阅，未验证它们与已发布 tarball 的内容等价。未观察显式 Git 依赖、file tarball 或其他远程 URL。遇到 Git 来源应固定仓库与完整提交，并另核交付归档；本地 tarball 核受控路径和文件摘要，本地目录核快照树与路径归属，其他 HTTPS tarball 核准来源和压缩字节。上述未出现的类型没有实测结果。

npm 允许 resolved 中的默认 registry 主机表示当前配置的 registry，重放时应记录实际来源。本次按明确的公网 registry URL 下载，无重定向。SRI 对收到的压缩字节计算；同一算法的多个可选摘要及多算法选择应交给通用 SRI 实现，本次两条均为单一 SHA-512。仓库锁与 registry 元数据一致，仅表明两个记录一致，不能据此确认发布者身份或批准代码执行。[npm 锁规则](https://docs.npmjs.com/cli/v11/configuring-npm/package-lock-json/) · [npm SRI 实现](https://github.com/npm/ssri)

抽样覆盖根 node_modules 的 abbrev@5.0.0 与 docs 依赖 entities@6.0.1。分别下载 2,496、112,438 字节。以只读方式比对精确版本 registry 元数据投影与锁，hashlib 和 OpenSSL 对两份原始字节均给出相同 SHA-512。每份均拒绝首字节翻转样本及另一份完整 tarball。samples.json 保留 URL、摘要、路径与结果。未解包，未安装、执行包或生命周期脚本。余下 341 个不同 URL 无字节验证结论。首轮 inventory 预览因 head 截流出现 uniq Broken pipe，完整统计随后直接读 JSON 成功。

复核时用固定 Git 提交和 inventory.py；将 git show 的原始锁另存为 lock，按 samples.json 下载同名 .tgz，将精确版本元数据按该文件 metadata 结构投影为同名 .meta，再运行 python verify_samples.py 输入目录。脚本读本地文件，仅向标准输出写 JSON。阶段清单与最终清单记录脱敏输出；公开归档字节留在临时输入目录。已达到单案例停止条件。未购置服务，任务额度、计费、总墙钟和峰值内存未知。目标私库历史状态有仓库记录，本轮 gh repo view 的可见性查询返回 Forbidden，未切换网络或凭证。
