# Django → Celery：业务提交后才投递，回滚不投递

Dot 云端以 Django 5.2.8、Celery 5.5.3 和 SQLite 3.53.1 跑了真实 ORM、事务、内存 broker 和一个非 eager worker 线程。18 个官方 PyPI wheel 按解析出的 SHA-256 核对后离线安装，Django 三个依赖文件另与此前冻结版本匹配。

|自有业务对照|事务内已可见/已投递|结束后投递|另起进程读回|
|---|---|---:|---|
|default 提交，使用 DjangoTask 帮助方法|否 / 否|1|一条订单与同键回执|
|business 提交，显式指定该连接|否 / 否|1|一条订单与同键回执|
|business 回滚，显式指定该连接|否 / 否|0|无该键的订单、回执|

发布信号中用另一个只读连接确认两笔订单已经可见，worker 又独立读到相同业务键后写回执；关闭应用连接后，独立进程重读两个库。注册时没有任务 ID；发布后观察到两个不同的生成 ID。关键根因是 [Celery 帮助方法未给 on_commit 传别名](https://docs.celeryq.dev/en/v5.5.3/_modules/celery/contrib/django/task.html)，[Django 缺省选择 default](https://github.com/django/django/blob/5.2.8/django/db/transaction.py#L16-L25)。多库应用要把回调明确绑到权威业务事务的连接，并分别记录发布、业务完成和回执。未运行把回调绑错别名的分支；该边界来自源码和先前独立事务观察。

内存 broker 和结果后端不证明真实跨进程交付、消息耐久性、数据库与投递原子性或补发；这不是漏洞结论。端到端本地程序 6.037025 秒（含 worker 生命周期，不含准备与归档），额度未知。三项通过后停止此代表性实验，下一项用真实第三方 Django 导入工作流与静态工具协作。
