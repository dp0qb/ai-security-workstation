# Starlette 双语短稿：匿名独立评读

2026-11-29 UTC。先按每个样稿的中、英文自身分别阅读和写下四个问题的答案，冻结后才读取公事实表 F1–F5。冻结先读记录 SHA-256：`f7880f4de124b5117930a473ccacefa5a05a61f111661c01d4cffbfaffcf82d8`。不判断作者身份。这是一次模型评读，不是人类阅读实验，也未计真实速读耗时。效率打分来自题目可重建程度和可见的段落、重复及查找负担。

## 冻结时可重建的信息

| 匿名稿 | 普通响应／无 Origin | 预检四输入 | 权限和认证边界 | 已验证／未验证 | 完整问题 |
|---|---|---|---|---|---:|
| A 中文 | 保留已有 Vary；来源策略有分歧时普通响应增加 Origin，含无 Origin 请求 | 来源、请求方法、请求头、私有网络请求，四个字段都明写 | 共享缓存分变体；不授权，也不替代服务端认证或授权 | 公开发布与代码观察；无浏览器、实时缓存测试 | 4/4 |
| A English | Existing Vary preserved; Origin included when policy varies, even if no Origin was sent | All four named precisely | Variant hint only, neither permission nor server authentication/authorization | Release/source only; no browser/live-cache run | 4/4 |
| B 中文 | 保留已有值；按来源变化时，无 Origin 的请求也加区分标记 | 明写方法、头字段、私有网络标记；“还会”可推测承接 Origin，但预检句子不明写 | 不授予跨域权限；未明确说不替代服务器认证和授权 | 发布记录、源码；未进行浏览器、真实缓存测试 | 2/4，另两项部分 |
| B English | Existing Vary preserved; conditional Origin, including absent Origin | Origin, requested method and headers, and private-network flag, clear without full header names | No permissions, no server-side authorization; authentication not expressed separately | Release/source only; no browser/live-cache test | 3/4，另一项部分 |

## 对照原事实及加权结果

| 匿名稿 | 准确 40 | 可读 25 | 信息密度 15 | 自然 10 | 读者效率 10 | 合计 |
|---|---:|---:|---:|---:|---:|---:|
| A 中文 | 39 | 20 | 11 | 8 | 10 | **88** |
| A English | 39 | 21 | 12 | 8 | 10 | **90** |
| B 中文 | 33 | 24 | 14 | 9 | 8 | **88** |
| B English | 38 | 24 | 14 | 10 | 9 | **95** |

- **准确与发布门槛：**四份均没有把这次改动称为漏洞、攻击、生产事件或实际验证，也没有说 Vary 自身授予权限。A 的“release merges PRs”不如“release includes two merged changes”精准，但没有改变技术结论。B 中文未带两个 PR 的追踪号（F1），预检 Origin 需要读者从上文补全（F3），且没有写出与服务端认证／授权的分界（F4）。这是发出完整工程更新前值得修补的实质信息缺口，不等于说它给了一个错误的预检清单。B 英文四个预检输入齐全，补明 authentication 即能避免把 F4 只理解成授权。
- **可读与密度：**A 中文术语“快取變體中繼資料”和连续完整字段挤在一段，A 英文连续三个网址增加了段尾负担；A 把“不授权限”和“不作认证／授权”紧挨排列，准确但可合并。B 直接说变化及后果，两个英文段落也利于扫描；中文“头字段”改成“请求头”更自然。“缓存标记”比“缓存变体元数据”容易理解，但最好让 Vary 和 Origin 在首句或第二句出现。
- **长度与查找负担：**按正文实际计数，中文 A/B 分别为 346/180 个非空白字符，含标点和内嵌英文；只计汉字则为 152/134，两种口径分开，不把字段名算作汉字。目标约为 160–240 中文字符，常规总字符口径下 B 符合、A 较长。英文 A/B 为 109/103 个词（排除 URL，连字符词作一词），均在 100–150 目标；A 一段且含 3 个裸链接，B 两段且未放链接。来源可另放在单独一行，不必牺牲正文可读性。

## 可采用的写法

英文采用 B 的两段结构，加一句容纳“describes cache variation only; it does not authenticate or authorize a request”的意思，按交付场景附短标签源链接。中文两稿总分相同：B 做结构底稿，但先补齐预检的 Origin、服务器认证与授权两项，PR 号适合短引；如果不许修改而必须二选一，选信息门槛已达的 A。这个判断针对一组稿件，不能推导作者或模型的总体能力。
