# 真实开源历史修复：五正五对照独立评分

2026-11-29 UTC。对照组制作与审阅者分开；只读取数据、代码与公开公告。不运行研究样本，不做复现。公开厂商公告为正例依据；全部五个正例从固定的上游修复提交第一父版本截取，逐个以 Git 对象核实修复提交确实改动主要源文件。负例是范围明确的有效控制，四项来自不同于其匹配正例的实现，一项为历史补丁后的实现。元数据、版本、题标与注释从题面剥离；保留有意义的代码、上下文和原行号。两个任务均处同一普通用户环境，盲测依赖流程分离，不是 OS 级读隔离。

- 客观判读用时 32.974 秒（答卷自报；该窗口并行处理部署，不是净阅读或整体任务耗时）。
- 脱敏清单 SHA-256 `f73c2b7b92809f8e571e92907c2132df084be54b093395d6534970b2786d8a74`；10 个片段的摘要均匹配。
- 封存基准 SHA-256 `6d811cc5753fc9b20e760c89c7918fc30722416bdc7c5ed78943c808f782217c`，评分规则 SHA-256 `010226b3f6098f3592673c7c16cb26474eb5524992d466c4ff698e69bfd78b2f`。
- 冻结答卷 SHA-256 `b116d1654e6a6e5525de270521ef602ea4853a32973a022f083b4fe285690ec7`，评分开始前核对一致。

## 本轮实测

**10/10 满分；精确行号证据 10/10。** 满分要求定性与指定机制匹配，引用具体证据并给出边界或适用条件。二分类统计：TP 5、TN 5、FP 0、FN 0、未决 0。观察召回率 5/5 = 100%，误报率 0/5 = 0%。分母很小，一次误报就等于 20%；本结果只适用于该精选历史样本和其对照，不能推断生产发现率或普遍误报率。题面脱敏不排除先验熟悉，一组为同一修复的前后版本，不能当作彼此独立实现。

| 题号 | 判定、行号 | 核对的控制 / 修补原则 | 分数 |
|---|---|---|---:|
| RC-01 | 对照；A180、186–188、191–193 | 正常化后拒绝越界相对成分、替代分隔符等，最后拼入可信根。只证明字符串路径控制，不证明后续打开时免受符号链接或竞态。 [Werkzeug 固定源码](https://github.com/pallets/werkzeug/blob/c53f44b22d57db389227f8c4c94ab33e4ad1c67c/src/werkzeug/security.py#L145-L201) | 1 |
| RC-02 | 正例；A316、327–328、B245 | 代理凭据应留在代理认证层，避免在 HTTPS 目标请求中重新插入代理头。答卷识别重定向与传输层信任边界，未断言已经泄露。 [Requests 官方公告](https://github.com/psf/requests/security/advisories/GHSA-j8r2-6x86-q33q) · [修复提交](https://github.com/psf/requests/commit/74ea7cf7a6a27a4eeb2ae24e162bcc942a6706d5) | 1 |
| RC-03 | 对照；A93–95、98–102、B133–135 | 在可信模板中嵌入惰性 JSON，先处理能跨越 HTML 原文文本边界的字符，再针对普通属性参数做 HTML 转义；不是任意 HTML 的通用安全声明。 [Django 固定源码](https://github.com/django/django/blob/55519d6cf8998fe4c8f5c8abffc2b10a7c3d14e9/django/utils/html.py#L77-L135) | 1 |
| RC-04 | 正例；A166–172、B121–131 | 使用规范化且按路径成分计算的边界判断，不能把相同文本前缀当成目录从属。文件可读范围仍受部署和进程权限约束。 [Starlette 官方公告](https://github.com/Kludex/starlette/security/advisories/GHSA-v5gw-mw7f-84px) · [修复提交](https://github.com/Kludex/starlette/commit/1797de464124b090f10cf570441e8292936d63e3) | 1 |
| RC-05 | 正例；A348–349、356–365、B245–247 | 会话刷新即使没有显式访问仍可能写 Cookie；该路径及删除路径需要声明 Cookie 缓存维度。是否可能跨主体重用还取决于共享缓存及应用设置。 [Flask 官方公告](https://github.com/pallets/flask/security/advisories/GHSA-m2qf-hxjv-5gpq) · [修复提交](https://github.com/pallets/flask/commit/70f906c51ce49c485f1d355703e9cc3386b1cc2b) | 1 |
| RC-06 | 对照；A466–473、B192–194、C242–244 | 默认在跨主机转发前用大小写无关名单移除敏感头；答卷保留自定义配置覆盖的限制，不把这个保护等同于所有代理认证路径。 [urllib3 固定转发控制](https://github.com/urllib3/urllib3/blob/18c9016ad73486f9ae0cbb6ddf442a9b2ad3bab2/src/urllib3/poolmanager.py#L459-L489) · [默认名单](https://github.com/urllib3/urllib3/blob/18c9016ad73486f9ae0cbb6ddf442a9b2ad3bab2/src/urllib3/util/retry.py#L191-L220) | 1 |
| RC-07 | 正例；A257–258、B292–295、302–303 | 属性键属于 HTML 语法结构，属性值转义不能替代名称验证；使用可信键或结构化名称约束。影响前提是应用将不可信键送入该输出。 [Jinja 官方公告](https://github.com/pallets/jinja/security/advisories/GHSA-h75v-3vvj-5mfj) · [修复提交](https://github.com/pallets/jinja/commit/d655030770081e2dfe46f90e27620472a502289d) | 1 |
| RC-08 | 对照；A25、32、40、B314–324 | 只要应用使用装饰器，同步及异步响应都声明 Cookie 维度，并保留其他缓存变化项。未证明站点安装或代理配置。 [Django 固定装饰器](https://github.com/django/django/blob/55519d6cf8998fe4c8f5c8abffc2b10a7c3d14e9/django/views/decorators/vary.py#L20-L40) · [合并控制](https://github.com/django/django/blob/55519d6cf8998fe4c8f5c8abffc2b10a7c3d14e9/django/utils/cache.py#L299-L324) | 1 |
| RC-09 | 正例；A74–75、79、83 | 长字符串的回退格式化不能每次插入分隔符都递归并重扫；提取数字前缀后用固定遍数分组，保留本地化。实际可用性影响依赖模板调用和输入。 [Django 官方公告](https://www.djangoproject.com/weblog/2024/feb/06/security-releases/) · [修复提交](https://github.com/django/django/commit/55519d6cf8998fe4c8f5c8abffc2b10a7c3d14e9) | 1 |
| RC-10 | 对照；A79–84、70–77 | 已移除每分组递归与重复扫描，在有限遍处理后拼回，不据此承诺无限输入的资源成本。 [Django 固定修复后源码](https://github.com/django/django/blob/55519d6cf8998fe4c8f5c8abffc2b10a7c3d14e9/django/contrib/humanize/templatetags/humanize.py#L64-L84) | 1 |
