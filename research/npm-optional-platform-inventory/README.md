# npm 可选依赖与安装清单

任务 npm-optional-platform-inventory-20261202，基线 995e7ebf173816d713429f01abf7e245927f901e。使用本机 Linux x64、Node v24.22.3 和 npm 11.19.1。复跑命令为 `python3 run.py new-evidence`，输出目录须不存在。脚本在临时目录生成三个仅含 package.json 的自有 tarball，npm 使用临时 HOME、空配置和离线模式，禁用脚本。

|设置|install / ci 锁定子包|实际安装|若逐条计为已安装则多列|
|---|---:|---|---:|
|默认|3|必需包、Linux 可选包|1|
|include optional|3|必需包、Linux 可选包|1|
|omit optional|3|必需包|2|

六组均从空目录开始，ci 的三组使用同一份默认 install 锁文件，执行前后逐字节一致。win32 可选包始终缺席。ls 未附加过滤开关，文本将缺席项标为 UNMET OPTIONAL DEPENDENCY，JSON 保留名称并给出空对象。六次安装和十二次 ls 的退出码均为 0。每组 commands.json 保存命令、stdout、stderr 和退出码，physical.json 保存实际读回的子包清单，lock.json 是该组原始锁文件。临时路径、耗时和 tarball 压缩时间可随复跑变化。

锁文件可提供候选组件；判断具体交付物是否带有组件需要检查该交付物。以上数量和 ls 输出形态限于本版本、本平台及这些直接依赖。实验没有运行部署产品，不能据此认定某款产品已误报，也不能判定代码是否加载或存在漏洞。
