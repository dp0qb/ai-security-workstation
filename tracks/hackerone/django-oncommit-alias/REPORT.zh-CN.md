# Django：on_commit 属于连接，不属于代码缩进

使用 Django 5.2.8、SQLite 3.53.1，两个独立的虚构数据库。每个回调使用新建只读连接核对实际持久行。独立依据：[Django 上游事务钩子测试](https://github.com/django/django/blob/5.2.8/tests/transaction_hooks/tests.py)、[官方回调文档](https://docs.djangoproject.com/en/5.2/topics/db/transactions/#performing-actions-after-commit)。

- 只有 work 有事务时，省略 using 的 on_commit 在默认连接上立即执行，通过独立连接看不到 work 尚未提交的行；指定 using="work" 的回调到提交后才运行，读到该行。
- 默认连接外层事务随后故意回滚，另一连接的内层提交及已发生回调不受影响。独立回读显示默认库为空，work 保留两行。
- work 自身事务回滚时，注册在该连接的回调未执行，待写入行未出现。

Django 固定 wheel 中 db/transaction.py:18–25,129–135 决定连接，db/backends/base/base.py:727–766 执行排队与清空。业务审阅应分别核对写入和回调注册的连接；跨库业务如需一致性，不能靠嵌套两个 atomic 块获得。只验证了这两个连接的真实提交和回滚，未声称外部副作用、跨库事务协议或并发成立。
