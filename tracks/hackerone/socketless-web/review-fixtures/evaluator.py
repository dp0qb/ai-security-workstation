"""Narrow defensive review of owned literal audit contracts; never executes input."""
import ast
import json
import sys

FIELDS = {"event_id", "route", "status"}
CONFIG = {"enabled", "retention_days", "fields"}
LIMIT = 8192


def result(label, reason):
    return {"verdict":label,"reason":reason}


def fields(items):
    if len(items) != len(set(items)) or set(items) != FIELDS:
        return result("nonconforming", "audit_field_policy")
    return result("conforming", "literal_policy_match")


def source(raw):
    try:
        module = ast.parse(raw)
    except (UnicodeDecodeError, SyntaxError, ValueError):
        return result("indeterminate", "invalid_python")
    funcs = [node for node in module.body if isinstance(node,ast.FunctionDef) and node.name=="record"]
    if len(funcs) != 1 or len(module.body) != 1:
        return result("indeterminate", "unsupported_record_shape")
    scope = funcs[0]
    if len(scope.body)!=1 or not isinstance(scope.body[0],ast.Return):
        return result("indeterminate", "unsupported_control_flow")
    mapping = scope.body[0].value
    if not isinstance(mapping,ast.Dict) or not all(
        isinstance(k,ast.Constant) and type(k.value) is str for k in mapping.keys
    ):
        return result("indeterminate", "nonliteral_keys")
    return fields([k.value for k in mapping.keys])


def reject_duplicates(pairs):
    values = dict(pairs)
    if len(values) != len(pairs):
        raise ValueError("ambiguous JSON")
    return values


def config(raw):
    try:
        doc = json.loads(raw,object_pairs_hook=reject_duplicates)
    except (ValueError,UnicodeDecodeError):
        return result("indeterminate", "invalid_or_ambiguous_json")
    if (type(doc) is not dict or not CONFIG <= doc.keys() or type(doc["enabled"]) is not bool
        or type(doc["retention_days"]) is not int or type(doc["fields"]) is not list
        or any(type(name) is not str for name in doc["fields"])):
        return result("indeterminate", "missing_or_invalid_config")
    if not doc["enabled"]:
        return result("nonconforming", "audit_disabled")
    if not 1 <= doc["retention_days"] <= 30:
        return result("nonconforming", "retention_out_of_range")
    return fields(doc["fields"])


def main():
    funcs = {"source":source,"config":config}
    if len(sys.argv)!=2 or sys.argv[1] not in funcs:
        raise SystemExit("Only source/config family flags are supported")
    payload = sys.stdin.buffer.read(LIMIT+1)
    decision = (result("indeterminate","input_budget") if len(payload)>LIMIT else funcs[sys.argv[1]](payload))
    print(json.dumps(decision,sort_keys=True))


if __name__=="__main__":
    main()
