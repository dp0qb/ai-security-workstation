# Oscar 订单取消与库存释放：独立持久验收

本次只验证订单完成后的业务操作，没有重跑前面通过的结账用例。使用 [Oscar 4.2.1 固定提交](https://github.com/django-oscar/django-oscar/tree/d0a70850abf8e4229d4971aa7e8f4643326ec9f3)、Django 5.2.8、Python 3.12.14、SQLite 3.53.1 和 WebTest 3.0.7；官方源码归档及前置锁中的 41 个 wheel 均通过 SHA-256 确认（42/42）。未修改 Oscar 源码。

| 阶段 | 目标订单 / 明细 | 同库存对照订单 | 共享库存 | 审计记录 |
|---|---|---|---|---|
| 官方工厂调用原生 OrderCreator 创建两笔夹具订单 | Placed / Reserved，分配 2 | Placed / Reserved，分配 3 | 物理 10，已分配 5 | 0 |
| 通过原生后台状态表单取消 | Cancelled / Cancelled，分配仍为 2 | 状态、分配 3 不变 | 物理 10，已分配仍为 5 | 1 条 Placed→Cancelled 状态变更；1 条归属操作人的 System 备注 |
| 单独调用原生 EventHandler 释放 | Cancelled / Cancelled，分配 0，allocation_cancelled=true | 状态、分配 3 不变 | 物理 10，已分配下降至 3 | 两条原生记录数量和内容关系不变；释放本身未新增独立审计记录 |

关键点：**本次验证的原生后台改状态不自动释放库存。** 业务状态转换和库存释放是不同的原生接口。后台查询通过非超级管理员的虚构 staff 账号，显式授予 order.view_order / order.change_order，原生页面 GET 200、普通表单 POST 302。原生模型按已配置的状态级联将明细标为 Cancelled；释放通过 [EventHandler.cancel_stock_allocations](https://github.com/django-oscar/django-oscar/blob/d0a70850abf8e4229d4971aa7e8f4643326ec9f3/src/oscar/apps/order/processing.py) 作为内部业务调用，不是额外的后台表单。测试身份由框架提供，未验证真实身份认证或完整权限矩阵。

三个阶段均由独立进程以文件数据库只读模式在对应写进程退出后读回，全部快检 ok。真实数据库行、同库存对照、状态审计、操作者备注和付款表已查证；付款来源和付款事件始终为 0。6 个进程退出均为 0，运行 14.722 秒，临时库、依赖和未脱敏日志已删除。未做可选重复取消；未验证生产门户、角色矩阵、退款、并发、断电、PostgreSQL 或新组合流程的原子性。没有真实参与方、外部目标、监听器、外发邮件或新增付费；运行平台消耗未知。Python socket 审计自检被拒，云运行边界仅回环、零外部路由。

复验沿用前置 checkout 持久读回的 `restore.py` 和原有 provenance 锁。把官方归档验哈希后解开，将锁定 wheel 私下装入空 vendor，使用新 `mktemp -d /tmp/oscar-durable.XXXX` 准备目录，然后 `bash run.sh TEMP_ROOT`。阶段只读检查不通过会阻止后续阶段。归档只保存结构化 SQL 观察、状态/退出与可复验脚本。
