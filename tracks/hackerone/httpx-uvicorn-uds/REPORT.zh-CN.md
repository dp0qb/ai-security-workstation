# HTTPX / Uvicorn 应用级传输：当前环境拒绝本地套接字方案

Uvicorn 0.40.0、Starlette 0.52.1、HTTPX 0.28.1。设计只使用自己的临时目录 Unix 域套接字，不开 TCP 端口，不接触外部目标。实际进程退出 1；等待服务器任务时抛出 `PermissionError: [Errno 1] Operation not permitted`，没有成功回执。详细错误保留原样。现有回执不能定位更具体的系统调用，不能证明服务器已就绪、真实流已传输或服务端资源已关闭。

不重试本方案、不换端口回避权限。不把 [已成功的 HTTPX MockTransport 对照](../httpx-stream-ownership/REPORT.zh-CN.md)当成原生连接证据。其余独立、无需套接字的工作继续。只有环境明确提供受支持的本地传输能力，才考虑重新评估。
