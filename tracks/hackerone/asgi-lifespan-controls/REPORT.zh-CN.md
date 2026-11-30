# ASGI：正常就绪与部分初始化失败要看真实资源

固定 Starlette 0.52.1，使用框架真实 Router 生命周期分发器、Python AsyncExitStack 和两个真实 SQLite 连接，仅进程内 ASGI 收发。按 [ASGI 生命周期规范](https://asgi.readthedocs.io/en/latest/specs/lifespan.html#startup-failed-send-event) 建立三项对照。框架分发代码定位于固定 wheel 的 starlette/routing.py:685–710；SHA-256 见源码标记。

- 正常启动：两条连接实际可用后才观察到 startup.complete 和就绪状态。关停按后进先出释放两条连接后，才收到 shutdown.complete。
- 初始化第二项资源失败：第一条已打开的连接释放，框架发 startup.failed，不发 startup.complete，scope 未得到就绪状态。
- 第二条连接关停报错：观察到 shutdown.failed，但栈仍释放第一条连接。检查不是仅收集标记；离开后尝试在已关闭对象上执行只读 SELECT 均按预期被拒绝。

不要用“收到错误”代替判断资源已经释放；也不要根据服务进程出现就假定初始化完整。本轮不是生产 ASGI server admission、并发、多 worker 或硬退出验收。临时数据库已清理。
