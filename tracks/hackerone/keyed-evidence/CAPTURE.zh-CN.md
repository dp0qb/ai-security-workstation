# 下一阶段实测：观测发出时带身份

前阶段的纯合成匹配通过后，立即使用开发任务加独立验收，工作不等定时。运行真正处理 HTTP 字节的最小自有测试应用；案例、资产名称及业务全是合成，不发送网络请求，无监听器，不访问目标。Python 标准库用子进程标准流，Linux unshare 分离网络和 PID，断言子驱动 PID 为 1 且两种 namespace 都与父进程不同。并未验证 TCP、TLS、浏览器、真实目标、第三方原生日志或赏金能力。

```sh
unshare --user --map-root-user --net --pid --fork -- python3 -I -B capture.py \
  "$(readlink /proc/self/ns/net)" "$(readlink /proc/self/ns/pid)" >capture-observed.json 2>capture-run.jsonl
python3 -I -B reconcile.py capture-observed.json >capture-reconciled.json
```

驱动预先列出两个批次，各放同短 ID。应用在标准输出写完响应后发记录，客户端另外解码收到的 HTTP 状态，并检查响应回显的请求身份。两种来源各有 2 条，健康 204、已知缺失 404，2/2 按批次和 ID 正确匹配。子任务与父任务的 captured JSON 逐字相同。另以 jq 只改变已记录的输入（删除一个批次两侧观测、不改独立清单），真实 CLI 正确拒收并点出缺失身份。两个校验断言通过。捕获 SHA-256 7a13894493d0ce7b29b0c7432ecbe7418430e086b58843801f98e6702d2058f4；对账 SHA-256 6578539225efb0277bf0fcce6278af5cd95cf9be3e1a4752c0ace78e8b02c756。父独立命令执行约 0.127 秒（含 jq），不代表云任务总时长。同一云，无新增付费服务，额度消耗未知。

没有 native early 观测；不可将旧原生日志按数组位置补成有键。下一阶段先审查应用是否有受支持的观测接口，为原生日志取得独立标识；如果不得不侵入性修改或提升权限，则只保留前述结论。
