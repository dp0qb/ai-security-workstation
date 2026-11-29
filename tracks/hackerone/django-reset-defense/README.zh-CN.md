# Django 密码重置：从公开修补到真实应用级回归

2026-11-29 · 新案例，未重跑 Python 题库、WordPress、Juice Shop 或归档检查。使用统一索引的 source / application，读固定版本的源码、防御回归及证据交接条款；程序与证据均归档到私有研发分支。

## 识别、根因和修补

[官方公告](https://www.djangoproject.com/weblog/2024/sep/03/security-releases/#cve-2024-45231-potential-user-email-enumeration-via-response-status-on-password-reset)与[官方补丁](https://github.com/django/django/commit/8c35a0a903fd979e3262fe300ca084ffbfb300d6)明确说明历史缺口：密码重置只会给符合条件的账号构建并发送邮件，旧实现未在这个发送边界处理异常。运维故障有机会造成不同的公开响应，让有无账号成为可被观察的差异。本轮只运行包含官方防御修补的 Django 5.2.8 固定版，历史版本未执行；不声称发现新缺陷。

当前精确锚点：

1. [路由 urls.py:20–34](https://github.com/django/django/blob/47fe39af56ecd0ad73b9c7562511015e96b91b80/django/contrib/auth/urls.py#L20-L34) 将请求与确认送到官方视图。[`views.py:242–243`](https://github.com/django/django/blob/47fe39af56ecd0ad73b9c7562511015e96b91b80/django/contrib/auth/views.py#L242-L243) 先调用表单，再进入通用成功响应。
2. [`forms.py:433–438`](https://github.com/django/django/blob/47fe39af56ecd0ad73b9c7562511015e96b91b80/django/contrib/auth/forms.py#L433-L438) 将实际发信错误留在服务端；[同文件 447–458](https://github.com/django/django/blob/47fe39af56ecd0ad73b9c7562511015e96b91b80/django/contrib/auth/forms.py#L447-L458) 是账号资格的独立边界，不等于对外承诺已发信。
3. [`views.py:321–326`](https://github.com/django/django/blob/47fe39af56ecd0ad73b9c7562511015e96b91b80/django/contrib/auth/views.py#L321-L326) 保存密码并删除内部会话的重置值；需要真实数据库读回，不能靠 302 判断密码确实改变。
4. 相邻观察：邮件模板渲染在发送异常保护的外侧（forms.py:423–431）；本轮无证据表明存在可由外部触发的模板错误，不将其列为漏洞。日志消息正文不含虚构电邮，但未验证真实 SMTP 异常堆栈或外部日志收集器会怎样红删。

## 修补版实际证据

- Python 3.12.14、Django 5.2.8、真实 Django auth URL、CSRF/会话中间件、模板、ORM 与独立临时文件 SQLite。运行通过进程内 WSGI Test Client，不开启 TCP 监听，无实际 SMTP；正常用内存邮箱，故障场景只替换发送后端。
- 正常路径：账号请求 302，真实框架生成 1 封本地邮件；使用自有临时令牌走确认页，最终完成页 200，数据库接受新密码并拒绝旧密码。缺 CSRF 的提交 403；不存在的虚构账号得到同样的正常重定向且不投递第二封。
- 主风险对照：向修补版注入本地发信不可用，存在与不存在的虚构账号均 302 到同一确认页，最终 200，页面字节相同；只有实际发送失败记 1 条 ERROR，验证后数据库不发生额外变化。本轮实际结论只覆盖这条发送失败响应差异；不能外推响应时间、第三方账号、外部 SMTP 或所有错误条件。
- 最终执行退出 0，用时 1.600795 秒（不含下载、安装或研究），临时模板、账号数据与 SQLite 已移除。首轮试跑因自编 JSON 回执括号错误在启动前退出 1，修正后再完成真实验证；最初成功回执只核对跳转，随后补最终页面实测。不把夹具错误算作上游缺陷或隐去失败。
- 三个 wheel 从 PyPI 官方元数据取得并核对 SHA-256，再离线、哈希锁定安装到本地前缀。固定运行版本为研究夹具，不是对生产部署或最新版本的推荐。运行的 forms、views、urls 文件与固定 Git blob 逐一一致。源码直读链接短暂超时后由已连接 GitHub 只读核对；未修改网络策略。

[实际输出](observed.json) · [可复跑入口](reset-regression.py) · [来源及 Skill 摘要](provenance.json) · [轮子摘要和来源](wheel-manifest.json) · [锁定依赖](requirements.txt)

复跑次序：在空私有目录用 `python -B acquire.py` 获取本轮固定公有包，再执行 `python -m pip install --no-index --find-links ./wheels --require-hashes --target ./prefix -r requirements.txt`，最后 `PYTHONPATH="$PWD/prefix" python -B reset-regression.py`。原始令牌、邮件正文、密码、日志或数据库均不归档。

## 对下轮的价值

正确识别：区分用户能看到的结果、实际投递结果和后台告警；用确认流程及真实状态读回证明正常业务保留。遗漏已补：除了 302 状态和 Location，还检查了最终页面。未验证：时序、真实投递和日志收集。没有只靠这一次公开已知案例声称检测成绩提高；这次的直接价值是把修补后的故障边界落实到框架、数据库和业务回归。经验已被现有“实际状态读回、相邻观察分列”条款覆盖，不修改 Skill。无新增费用；额度未知。
