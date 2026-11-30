# Alembic SQLite 批量迁移：基准已实跑

固定 Alembic 1.17.2 / `c8384551f41a4a06deefa61597a6f173fcb1a820`。参考 [批量迁移设计](https://alembic.sqlalchemy.org/en/latest/batch.html) 和固定源码 `alembic/operations/batch.py:442–473`。用真实 SQLite、SQLAlchemy 和 Alembic 重建子表，正常添加可空列。实测原行保留、具名外键保留、具名唯一约束保留、外键检查为空且检查仍开启，共五项。与上游 `tests/test_batch.py:750–759` 对照外键保留的预期。此结果仅覆盖子表成功路径，不外推父表引用、异常时回滚范围或其他数据库。下一步需要从迁移之前开始固定数据库快照，并独立区分应用数据、DDL 和迁移版本标记。
