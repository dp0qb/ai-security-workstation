# 仅回环客户端兼容验收 / Loopback-only client interoperability

实际在同一云端执行。父命名空间的临时 HTTP 适配器仅绑定 127.0.0.1，仅允许两个预定 GET，不转发请求正文、请求头或任意目标地址。隔离的子应用没有网络监听器，与适配器用有界标准输入输出交换固定 HTTP 消息。子应用从独立 PID 和网络命名空间尝试连接该自有父回环，实际得到 ENETUNREACH；隔离清除默认路由，无外部目的地。没有使用被拒绝的 AF_UNIX，也未公开端口、配置转发或打开 Web preview。

curl 8.14.1 实际访问首页与配置页，获得 2/2 个 200；校验首页 HTML 类型内容及配置 JSON，子端日志逐项一致。结束后父回环连接被拒绝，私有临时目录清理。执行时间见 [transport-observed.json](transport-observed.json)。

This proves a real local HTTP client can reach the deliberately bounded adapter and receive an application-generated response while the app itself cannot reach the adapter over TCP. It is **not** browser/TLS, separate-user filesystem isolation, Docker/Juice Shop, remote access, or public deployment validation. There is no additional service or dependency; billed usage is unknown. Adapter is suitable only for this owned experiment, never general forwarding.

```sh
timeout 15 python3 -B loopback.py
sha256sum -c TRANSPORT-SHA256SUMS
```
