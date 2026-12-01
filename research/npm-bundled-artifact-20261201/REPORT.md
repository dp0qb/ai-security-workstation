# npm@12.2.3 父归档交付核验

官方精确版本元数据 https://registry.npmjs.org/npm/12.2.3 给出的 SHA-512 SRI 与父 tarball 的 3,072,353 个压缩字节相符。父归档 SHA-256 为 fa0711dd513fa1386bbad3962a292cb813461cb57dedf07d6eb7efe76dffe897。核验后仅在内存中读取 tar，拒绝异常路径、重复路径和超限项，只读取普通文件，不跟随链接，不安装或执行包。

固定 npm/cli 提交为 787f1520fa412e91a5792468f1c7f25b166867a6。锁中 node_modules/abbrev 同时有 inBundle、独立 URL 和 SRI。旧归档目录仅保留结果，按 samples.json 的固定 URL 一次取回 2,496 字节参考包，复核旧 SRI、SHA-256 和长度。该独立包的压缩字节验证沿用旧基准。

父归档 package/node_modules/abbrev/ 与独立归档 package/ 的 manifest 均声明 abbrev@5.0.0。三个共同的普通文件 LICENSE、lib/index.js、package.json 的相对路径、长度和 SHA-256 逐一相同。独立包另有 499 字节的 README.md，父归档该前缀下没有此普通文件。因此共同文件内容匹配，完整普通文件清单有一项差异。未判定省略原因。

根 manifest 将 @isaacs/string-locale-compare 列入 bundleDependencies。锁记录版本 1.1.0、inBundle 为 true，缺少 resolved 与 integrity。父归档 package/node_modules/@isaacs/string-locale-compare/ 内含 LICENSE、index.js、package.json，后者声明同名同版本。父归档证明这些文件随包交付。其独立归档 URL、压缩字节及独立成员等价性均未验证。

result.json 记录源文件 Git blob、归档摘要及成员相对路径、长度与摘要。版本来自清单，父包和独立包的 SRI 分别约束各自压缩字节，成员 SHA-256 约束相应普通文件内容。上述检查不能确定发布者身份或构建来源。仅检查两个包，无其他依赖的成员等价性结论。
