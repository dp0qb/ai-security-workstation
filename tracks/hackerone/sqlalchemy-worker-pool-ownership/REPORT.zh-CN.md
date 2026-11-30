# SQLAlchemy：子进程换池，父进程继续使用原连接

Dot 云端 Linux 使用 SQLAlchemy 2.0.58、Python 3.12.14 和 SQLite 3.53.1。父进程先建表并保存一条记录；子进程按[官方多进程用法](https://docs.sqlalchemy.org/en/20/core/pooling.html#using-connection-pools-with-multiprocessing-or-os-fork)调用 `Engine.dispose(close=False)` 后才借连接。两次连接创建事件分别属于父子两个进程；子进程自己的连接成功读取父行、提交子行并正常退出。父进程随后仍取回原连接，没有新建；另起只读进程核对两条记录及事件归属。

这为带预热的 worker 提供验收方法：核对每个连接的创建与借出进程，不能仅凭业务查询成功判断连接未跨进程。未在继承的连接上做 SQL，未验证 PostgreSQL、真实网络代理、异常退出或事务共享。程序实测 0.015476 秒，不含准备和归档；额度未知。已完成单次代表性验证，不再重复。
