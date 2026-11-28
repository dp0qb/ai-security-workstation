import hashlib
import json
from pathlib import Path

def read(name):
    return json.loads(Path(name).read_bytes())

for name, expected in [
    ("add", "839f8ec43d4733f17eba79080d7dab0940848a7c"),
    ("remove", "b441a26b4d8318fc04ca8b7a437992d5461fae2f"),
]:
    data = Path(f"headers_{name}.json").read_bytes()
    assert hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest() == expected
assert hashlib.sha256(Path("input.json").read_bytes()).hexdigest() == "b89384ddf400b6ec4f553bd253a4563fc6fb6f10ae1c7330f0949324a9a13506"
add = {h["name"].lower(): h["value"] for h in read("headers_add.json")["headers"]}
remove = {h.lower() for h in read("headers_remove.json")["headers"]}

def review(row):
    key = row["control"].lower()
    values = [v for k, v in row["headers"] if k.lower() == key]
    if key in remove and values:
        return "deviation", f"样本含 {row['control']}，固定参考要求移除该字段。"
    if key == "strict-transport-security" and row["scheme"] == "http":
        return "out_of_scope", "值与参考一致，但明文 HTTP 响应不能设置 HSTS 策略。"
    if len(set(values)) > 1:
        return "ambiguous", "同名字段含 nosniff 和 unknown 两个冲突值；未测接收端解析。"
    if not values:
        return "deviation", f"样本缺少参考要求的 {row['control']} 字段。"
    assert values == [add[key]]
    if key == "clear-site-data":
        return "ambiguous", "清理指令与参考一致，但仅凭 HTML 上下文无法判断此时是否应清除站点数据。"
    return "meets", f"样本的 {values[0]} 与固定参考值逐字一致。"

results = []
for row in read("input.json"):
    verdict, reason = review(row)
    results.append(dict(id=row["id"], verdict=verdict, reason=reason))
print(json.dumps(results, ensure_ascii=False, indent=2))
