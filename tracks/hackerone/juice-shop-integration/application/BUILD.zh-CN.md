# 固定官方源码构建记录

- 源固定 Juice Shop v20.5.0 `ab1f9935be5aaaaab0e9f9cfe5daf6f237764f23`。原始 SHA-256：根锁 `c3975955ea781a66dea0f1392846c8e116875d6875fa5ae49b1c569df864cdc7`，前端锁 `90212dbeb8391c9a38f34e39897320e73a41fbf45aed3fe21cac9c66e03c7ea7`。
- 已有 Node 24.22.3、npm 11.19.1。首轮根、前端的官方 npm 获取均因默认 `/home/agent/.npm` 不可创建而停止（ENOENT）；以现有自有目录作显式 `--cache`，对两处各跑 `npm ci --ignore-scripts --no-audit --no-fund --fetch-retries=0 --fetch-timeout=10000`。根与前端分别新增 1,250 和 699 个包，约 52、42 秒，均退出 0。没有启用默认安装生命周期；不声称原锁为每份传递依赖都提供独立预钉摘要。
- SQLite 的本机绑定没有经默认脚本安装，改为按已安装固定源码用项目已有 node-gyp、已有编译器和核对后的官方 Node 头文件在本地构建。`node-v24.22.3-headers.tar.gz` SHA-256 `bc93bde109befc916a62348caae708a48f9550150d786398fea2d773607c18da`，与 [Node 官方同版本发布校验清单](https://nodejs.org/dist/v24.22.3/SHASUMS256.txt)比对一致；未独立验签。进入本地 `node_modules/sqlite3`，执行 `node ../node-gyp/bin/node-gyp.js rebuild --nodedir=UNPACKED_NODE_HEADERS --jobs=2`，退出 0，不下载预构建二进制。
- 官方前端生产构建在隔离副本关闭外部字体内联（`production.optimization={scripts:true,styles:true,fonts:false}`，避免构建时外连字体），`NG_BUILD_MAX_WORKERS=2 ./node_modules/.bin/ng build --configuration production` 退出 0。防御补丁后官方 `npm run --silent build:server` 退出 0；TypeScript 6.0.3。未跑 SBOM 生成器或全套官方测试。
- 复跑只在固定自有副本：在源码根以 `patch -p1 < app-defense.patch` 应用差异，按上述方式构建；在仅回环网络的普通用户云端用 `NODE_ENV=test node app-normal.cjs PINNED_PATCHED_BUILT_CHECKOUT`（入口和源码路径均用绝对路径），不要在生产和原始未修补副本运行。脚本只记录状态/判断，不记录合成密码、token 或原响应。依赖、构建产物和数据不归档。
