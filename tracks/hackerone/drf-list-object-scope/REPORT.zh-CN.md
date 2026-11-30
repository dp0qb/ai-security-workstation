# DRF：列表范围与单对象权限要分别验收

使用 Django 5.2.8、DRF 3.16.1、真实 SQLite 和 DRF 请求工厂；不启动服务端。两个虚构工作区、三条记录。业务规则约定：列表允许本人看到草稿标题；详情只开放本人已完成记录。测试故意注入已认证的虚构主体，不测试凭据或会话。

五组全部符合参考：两个列表分别只返回各自范围内的两条和一条记录，且单对象裁决未调用；本人已完成详情返回 200 且调用一次裁决；本人草稿详情返回 403 且调用一次裁决；超出当前查询范围的记录返回 404，未到对象裁决。成功响应使用同一脱敏字段集合，测试后数据库仍是原三条。

上游 `rest_framework/mixins.py:37–47` 在列表路径消费过滤后的查询并序列化；`generics.py:79–104` 在对象路径先应用查询范围再调用对象权限。官方 [权限限制说明](https://www.django-rest-framework.org/api-guide/permissions/#limitations-of-object-level-permissions) 与 [按当前身份过滤](https://www.django-rest-framework.org/api-guide/filtering/#filtering-against-the-current-user) 独立说明这两层。评审时不要拿详情拒绝证明列表安全，分别验证查询行、回调调用、响应字段。这不是上游漏洞或全面认证验收。
