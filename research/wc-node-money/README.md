# WooCommerce 11.3.1 金额显示

问题：legacy 前端的 accounting.formatMoney 如何显示指定精度、舍入边界和自定义分隔符？来源为 [WooCommerce 固定源码](https://github.com/woocommerce/woocommerce/blob/89153b67a27a0bcbf983d4ffd020a86f90e493ec/plugins/woocommerce/client/legacy/js/accounting/accounting.js)。文件头署名 Open Exchange Rates、标 v0.4.2，运行导出的 version 为 0.4.1，因此以 WooCommerce 提交和 Git blob 确定实现。已查阅工作站历史研究 98e8425 的 README 与当前任务记录。源码树中按 accounting 名称检索仅命中这份实现，核对了该文件 24–35 行的默认配置、211–221 行的 0.615 舍入说明和 269 行起的公开参数约定。未运行上游测试套件。

以下为执行命令。获取和执行分开，运行期使用本地文件和现有 Node 权限模式。

```sh
git ls-remote https://github.com/woocommerce/woocommerce.git refs/tags/11.3.1 'refs/tags/11.3.1^{}'
git clone -q --branch 11.3.1 --single-branch --depth=1 --filter=blob:none --no-checkout https://github.com/woocommerce/woocommerce.git /tmp/wc-index
git -C /tmp/wc-index show HEAD:plugins/woocommerce/client/legacy/js/accounting/accounting.js > /tmp/wc-accounting.js
cp /tmp/wc-accounting.js accounting.js
node --permission --allow-fs-read=. cases.cjs > stdout.log 2> stderr.log
echo $? > exit.log
git -C /tmp/wc-index rev-parse HEAD
git -C /tmp/wc-index ls-tree HEAD plugins/woocommerce/client/legacy/js/accounting/accounting.js
git hash-object accounting.js
```

七个虚构输入、预期字符串及实测字符串见 stdout.log。两位默认精度下 ±0.615 的显示分别是 $0.62 和 $-0.62。显式零位时 1234.5 进为 1,235，显式三位时 12.3 补为 12.300。调用者提供符号、精度和分隔符。本次结论仅覆盖该格式化函数及这些输入，未验证币种设置来源、税额、汇率换算或订单结算。退出码为 0，达到本次停止条件。
