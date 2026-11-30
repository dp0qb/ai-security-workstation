# FastAPI 官方模板：数据库模型到响应字段

[官方模板 0.12.0](https://github.com/fastapi/full-stack-fastapi-template/tree/0.12.0)，固定 `84c5a9e11a9e58262599e3d772f5386924e02ca7`。参考 [FastAPI 官方 response_model 字段筛选说明](https://fastapi.tiangolo.com/tutorial/response-model/)。模板的 `backend/app/models.py:52–70` 把存储模型与输出模型分开。上游个人详情与管理列表分别在 `backend/app/api/routes/users.py:124,35` 声明不同外层结构，但用相同的公开字段契约。

用真实上游 SQLModel 类写入临时 SQLite，取得同一虚构对象，再通过本地 FastAPI TestClient 运行单条和嵌套列表两条输出路径。得到四类断言：ORM 有存储字段；单条输出不含该字段；嵌套输出不含该字段；两条路径保留相同 ID 与预期六个业务字段。检查的是精确字段集合，不只看 200 或仅查一个字段是否缺失。

最初 Python 3.12 导入失败；上游明确要求 3.14。使用用户目录内 uv 管理的 CPython 3.14.10，并按上游最低依赖约束安装隔离环境后通过。依赖解析结果与错误原件一并保存。

这次使用真实 ORM、响应模型、SQLite 和 ASGI 序列化，但夹具路由只复用同一 response_model；未启动完整模板、未验证登录与管理角色，也没有证明 PostgreSQL 结果与所有真实路由相同。
