# 离线 HTTP 响应配置审阅

执行环境为 Codex Cloud。2026-11-28T13:49:01Z (UTC)。Python 3.12.14、Git 2.56.1、curl 8.14.1。上游提交 2c9702a2e49f46599ed6fab9f6b5fa6286b85e1f。GitHub 连接器未返回旧仓库路径的文件内容；云端 curl 从该提交的 GitHub raw 地址只读获取两个 JSON，两个下载均退出 0。

```sh
for n in add remove
do
  curl -fsSL --proto '=https' "https://raw.githubusercontent.com/OWASP/www-project-secure-headers/2c9702a2e49f46599ed6fab9f6b5fa6286b85e1f/ci/headers_${n}.json" -o "headers_${n}.json"
done
git hash-object headers_*.json
sha256sum input.json
python3 review.py > results.json
sha256sum results.json
```

输入 SHA-256 为 b89384ddf400b6ec4f553bd253a4563fc6fb6f10ae1c7330f0949324a9a13506。add/remove Git blob SHA-1 依次为 839f8ec43d4733f17eba79080d7dab0940848a7c 和 b441a26b4d8318fc04ca8b7a437992d5461fae2f。Python 在审阅前独立检查三项摘要，脚本退出 0。输出 SHA-256 为 89b28b389f9ff9c4075c752c4e5d852d90828940f0d423213a1bf45765a51cca。

该目录包含复跑所需全部输入。复跑时可直接从 Python 命令开始。规则仅用于给定样本与指定 control。字段名忽略大小写并保留重复值；对单一参考值作字面比较。scheme 和 context 来自样本。结果只描述配置和已知适用条件，未发出样本 HTTP 请求，未测服务器、浏览器、缓存或攻击效果，未评估完整 ASVS。B-25 接续需补充端点用途，B-62 接续需明确重复字段的判定层次。
