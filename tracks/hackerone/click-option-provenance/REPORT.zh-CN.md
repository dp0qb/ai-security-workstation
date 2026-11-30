# Click：把最终值与来源分开核对

使用 Click 8.5.1 官方 wheel，固定下载摘要和 core.py 字节摘要。独立依据为 [Click 官方选项解析说明](https://click.palletsprojects.com/en/stable/options/#value-sources) 和 [Context API](https://click.palletsprojects.com/en/stable/api/#click.Context.get_parameter_source)。按文档先固化参考结果，再用本地 Click 测试客户端运行六项正常正负对照，不读取真实应用的环境信息。

六项全部符合。命令行优先于环境，环境先于子命令默认映射，最后才是代码默认。显式输入和默认值相同仍能区分来源；错误的环境值导致退出 2，业务处理器未被调用，不会静默使用低优先级默认。未嵌套到子命令的映射不会直接成为子命令的默认值。

源代码定位（固定 wheel 的 click/core.py）：396–397 行按子命令名称选默认映射；2518–2564 行选择来源；2763 行起把来源写入当前上下文，再做参数处理。实际业务回调看到的是转换后的整数，而不是原始环境文本。对高影响选项，审阅应分别验证来源、转换结果和业务回调有没有执行；参数来源并不等于调用者身份验证。本轮没有把这些结果外推至所有 flag 或不同版本。
