# Oscar 原生结账验收

固定 Oscar 4.2.1 对应官方提交 `d0a70850abf8e4229d4971aa7e8f4643326ec9f3`，Django 5.2.8，Python 3.12.14，SQLite 3.53.1，Pytest 9.2.0 / WebTest 3.0.7。官方归档 SHA-256 已固定，9 个篮子、结账、订单和库存模块与官方 PyPI wheel 同字节；40 个原始 wheel 加一个兼容 wheel 的大小和 SHA-256 均与对应 HTTPS PyPI 发布元数据一致。没有改动原生结账代码。

## 结果

3/3 实际通过，12.51 秒，最终退出 0。官方两条原样测试完成登录用户下单、访客下单并确认数据库保存其访客电子邮件字段。第三条本地测试同样驱动真实商品页入篮、地址、配送、结账预览、提交和感谢页，并检查：

- 篮子 Open → Submitted，商品数量 1；订单和明细从 0 → 1，订单关联原篮子、用户、商品、库存和配送地址。
- 实际 SQL 读到库存分配 0 → 1，账面库存 10 不变；感谢页 HTTP 200。
- GBP 34.00 = 商品 12.00 + 运输 0.00 + 附加费 22.00。附加费由[上游测试站明确配置的 10.00 和 12.00](https://github.com/django-oscar/django-oscar/blob/d0a70850abf8e4229d4971aa7e8f4643326ec9f3/tests/_site/apps/checkout/applicator.py)组成，独立核对订单、明细和价格分项。付款来源记录 0 → 0，没有支付处理器或实际收费。

本次为 Django 的内存 SQLite 测试事务：普通 WSGI 请求在进程内执行，在同一测试事务读到实际行；**未证明跨进程提交后的持久性**，也未测试 PostgreSQL 结账、真实浏览器、并发下单或第三方支付。Django 测试邮件使用 locmem，测试账户和地址为夹具；没有外发邮件。普通 UID，CapEff=0，仅回环，无外部路由；Python 审计拒绝 socket 和启动子进程并有自检。没有起监听器、访问真实目标或新增付费，实际平台消耗未知。

## 兼容性与早期修正

原始测试辅助组件 Haystack 导入缺失 `pkg_resources`，私下解包 setuptools 80.9.0 修复。然后仍因 Whoosh 适配器导入新版 Django 已删除的 `django.utils.datetime_safe` 失败；当前 PyPI wheel 路径上可取得版本最高为 3.2.dev0，运行器提供只映射到 Python 标准日期类型的兼容别名，不验证搜索功能。Django locmem 仍试图生成邮件 ID 的域名，设置固定 `fixture.invalid` 以维持 DNS 禁用，未使测试修改通知或结账程序。放置上游自带占位图片。补充用例纠正工厂默认第二库存及价格分项预期后通过。早期 runner 退出 3、3、1、1、1，最终退出 0；15 条已记录的依赖弃用提示不是应用错误。

## 复验

准备 `source-provenance.json` 固定的 GitHub 归档与 `wheel-provenance.json` 中的确切 wheel，验证 SHA-256 后将 wheel 私下解包到独立 vendor（`python -m pip --isolated install --no-index --no-deps --target VENDOR WHEELS/*.whl`）；不系统安装。把 `test_owned_checkout.py` 复制到归档的 `tests/functional/checkout/`，并将归档中 `src/oscar/static_src/oscar/img/image_not_found.jpg` 复制到 `tests/public/media/`。在归档根目录，清理环境后以 `PYTHONPATH=ROOT/src:ROOT:VENDOR PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -B /path/to/run_owned.py` 运行。环境保护不满足就拒绝执行。`observed.stdout` 和 `observed.stderr` 仅移除本地路径前缀；`SHA256SUMS` 固定证据、测试文件、原始来源元数据。
