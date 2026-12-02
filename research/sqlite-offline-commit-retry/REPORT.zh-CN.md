# 离线批次提交遇到 SQLite 写入错误

基线 98e84253931f76b6cf0fd1aaf6dd4f8a527185ad，kev_digest.py 的 Git blob 为 e46ed5d2c638a206b46f46e19a7575f9290b7396。委派来源 6b0aaac4-f960-83ea-99eb-c941684010c3。本轮通过实际 CLI 的 enqueue --file 和 run，使用仓库既有 baseline.json 和 comparison.json 合成夹具。执行前对照了 tests/test_digest.py 的正常重放、无效检查点及恢复测试和历史 SQLite 备份、恢复及事务交接记录。未在所查证据内找到对本离线队列最终状态写入的同等验证。

|阶段|独立观测|
|---|---|
|首次成功|任务 1 导入，当前快照含 1001 和 1002；任务 2 已入队、待处理。|
|故障|仅在临时库安装触发器。任务 2 的快照和成功运行记录已在事务内可见，最后一次队列更新触发 SQLite ABORT。CLI 退出 1，返回 local_operation_failed。新进程只读查询六张表，包括完整快照内容、运行历史和自增序列，与运行前逐行一致。|
|恢复|移除触发器后再次 run，任务 2 的已提交尝试号为 1，新增、删除、变更各一条。最终队列两条均完成，两份历史快照，当前指针一条，当前业务记录为 1001、1003，各一次；任务 2 成功记录一条。再次 run 返回 idle，逐行读回保持一致。|

所有读回均记录 integrity_check=ok 和空的 foreign_key_check。raw.stdout 按顺序保存子进程参数、原始 stdout、stderr、退出码和完整状态。最外层退出码为 0，临时库已清理。仓库根目录执行 python3 research/sqlite-offline-commit-retry/regression.py 可复核。首轮编写测试时将新增计数字段误写为 added，按真实接口 new 更正后重新执行全流程。

该入口对存储错误回滚整个事务，队列仍为 pending，合法恢复操作是直接 run。retry 子命令用于已持久化为 failed 的任务。证据限于同一个已入队任务，无法推及再次 enqueue、断电、真实介质 I/O 故障、并发或提交回执丢失。触发器是唯一故障注入，读写均走真实 SQLite。未发现需要修改组件的问题。按 evidence-handoff 及 defensive-patch-verification 保存可重复执行的证据，未做生产验证或人工签核。
