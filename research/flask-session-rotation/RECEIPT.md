# 本地会话签名密钥轮换回执

状态：环境缺少依赖，行为断言执行 0 项。两个解释器分别运行同一个测试，无新增依赖。未生成会话、密钥或 cookie。跨 worker 与真实浏览器未验证。

本地审阅版本 067c607a7c790ce63144c48c36959d6f9f0f950f 的 docs/v3/skills-index.zh-CN.md 指向 owned-app-session-lifecycle。Flaskr 既有报告核验应用控制链和示例配置，shared-cache-profile-defense 与 starlette-cache-defense 涉及缓存。本测试关注会话签名轮换和停用。

|实际 CLI（运行目录 /workspace）|stdout|stderr|退出码|
|---|---|---|---|
|python rotation_check.py|空|BLOCKED flask=absent itsdangerous=absent behavior_checks=0|77|
|/usr/bin/python3 rotation_check.py|空|BLOCKED flask=absent itsdangerous=absent behavior_checks=0|77|

两个 stderr 各为上述单行并以换行结束。初次探测命令 `python -c 'from importlib.metadata import version; print(version("flask"))'` 退出 1，报告 PackageNotFoundError。测试可在已有 Flask 的环境从本目录以相同命令运行。仅有 itsdangerous 时运行库级对照。