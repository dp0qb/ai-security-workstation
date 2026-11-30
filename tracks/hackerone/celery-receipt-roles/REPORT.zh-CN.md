# Celery：任务成功、回执、业务落库并非一回事

固定 Celery 5.5.3 / `088c39c0f78b23a9cdf8d1c9e265ea64d02cfd86`，依据 [Celery 官方任务文档](https://docs.celeryq.dev/en/v5.5.3/userguide/tasks.html)。`celery/worker/request.py:507–515,540–555` 区分早回执与成功后回执；`celery/backends/base.py:963–980` 处理已有成功结果。五项维护者测试均实际通过，涉及接收、成功回执、结果读写和同 task ID 的成功结果保留；这几项是单元证据。

另用真实 Celery solo worker、进程内消息队列和 SQLAlchemy SQLite 结果库。两次发布不同任务 ID、相同业务键，两个任务均办理成功；两个结果库记录，但业务库只有一条收据，第二次正常调用没有新增行。业务幂等来自业务库唯一键，不是 Celery 自动保证。未直接观测 broker 回执、未验证重投策略或多进程生产部署。
