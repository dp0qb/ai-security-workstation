# JS-02：重定向防御修补与正常回归

固定 Juice Shop v20.5.0 提交 `ab1f9935be5aaaaab0e9f9cfe5daf6f237764f23`。在原始 `lib/insecurity.ts` 和 `routes/redirect.ts` 的副本上打补丁：目的地必须为字符串并精确存在于批准列表；拒绝时不拼接输入到错误消息。保留固定版本原有的 8 个已批准地址，未擅自取消其旧版 HTTP 兼容；如果产品将来要提高为全 HTTPS，单独迁移，因为它不是这次目标。教学解题仪表不作为正常业务，未在修补运行流程中触发。

运行时使用补丁中的实际方法及原始列表提取为小模块，保留原始控制流，只替换测试入口的模块绑定。响应回调为内存替身；没有启动 Express、访问 URL 或执行端到端、挑战或官方测试。官方正常用例（逐一接受配置中目的地）作为对照契约，由独立 Node 标准库测试实现。四项通过：全部八个已批准目的地依然相同、未批准保留域拒绝、非字符串或空缺拒绝、去掉一条批准记录后它不再通过。一次原生 TS 链接因行内 type import 残留空 Express 导入失败，未执行业务；在测试适配器中改用纯类型 import，原始产品补丁不依赖此更改。

复跑（使用自有固定源码目录，临时目录是专用空目录）：

```sh
python3 -B stage.py PINNED_CHECKOUT TEMP_DIR
cp regression.test.mjs TEMP_DIR/
node --test --test-isolation=none --test-reporter=tap TEMP_DIR/regression.test.mjs
```

[外部官方固定版本](https://github.com/juice-shop/juice-shop/tree/ab1f9935be5aaaaab0e9f9cfe5daf6f237764f23) · [实际 TAP](result.tap) · [防御补丁](defensive.patch)。
