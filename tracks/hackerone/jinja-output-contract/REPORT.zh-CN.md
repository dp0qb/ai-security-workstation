# Jinja：按输出位置分别回读 HTML 与 JSON

固定 Jinja 3.1.6 和 MarkupSafe 3.0.4。使用普通虚构文字，含引号、角括号、连接号和中文。模板开启 HTML 自动转义；结构化数据分别置于 application/json 内容与单引号属性。用标准 HTML 解析器与 JSON 解码器分别读回。文本和普通属性完全等于原文，JSON 两处均还原同一对象；缺少必填模板值由 StrictUndefined 拒绝。四项对照通过。

[官方 tojson 契约](https://jinja.palletsprojects.com/en/stable/templates/#jinja-filters.tojson)区分输出位置。不要从文本转义推断 JSON 或任意属性的语义；分别按实际消费者回读。此处无浏览器执行、安全测试、真实用户数据或未知模板。
