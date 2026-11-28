"""Defensive AST policy review for a strictly bounded two-return shape."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

C2_SHA = "3843597f678fa13deab93c955bf0ba88ec695d67ecb012d9bdce29cc19bde5fb"
OLD = Path(__file__).resolve().parent.parent / "review-fixtures" / "evaluator.py"
MAX = 8192


def old_evaluator():
    if hashlib.sha256(OLD.read_bytes()).hexdigest()!=C2_SHA:
        raise ValueError("unexpected C2 evaluator bytes")
    spec=importlib.util.spec_from_file_location("pinned_c2_review",OLD)
    old=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    return old


def record_shape(module):
    if len(module.body)!=1:
        return None
    f=module.body[0]
    return f if isinstance(f,ast.FunctionDef) and f.name=="record" else None


def simple_condition(expr, parameter):
    direct=isinstance(expr,ast.Name) and expr.id==parameter
    member=isinstance(expr,ast.Attribute) and isinstance(expr.value,ast.Name) and expr.value.id==parameter
    return direct or member


def keys_in(statement):
    if not isinstance(statement,ast.Return) or not isinstance(statement.value,ast.Dict):
        return None
    keys=statement.value.keys
    if not all(isinstance(k,ast.Constant) and type(k.value) is str for k in keys):
        return None
    return [k.value for k in keys]


def two_returns(f):
    if (f.decorator_list or len(f.args.args)!=1 or f.args.posonlyargs or f.args.kwonlyargs
        or f.args.vararg or f.args.kwarg or f.args.defaults
        or not f.body or not isinstance(f.body[0],ast.If)):
        return None
    conditional=f.body[0]
    if len(conditional.body)!=1 or not simple_condition(conditional.test,f.args.args[0].arg):
        return None
    if len(f.body)==1 and len(conditional.orelse)==1:
        return conditional.body[0],conditional.orelse[0]
    if len(f.body)==2 and not conditional.orelse:
        return conditional.body[0],f.body[1]
    return None


def inspect(raw,old):
    base=old.source(raw)
    if base["reason"]!="unsupported_control_flow":
        return base
    f=record_shape(ast.parse(raw))
    branches=two_returns(f) if f is not None else None
    if branches is None:
        return old.result("indeterminate","unsupported_two_return_shape")
    lists=[keys_in(row) for row in branches]
    if any(items is None for items in lists):
        return old.result("indeterminate","nonliteral_branch_keys")
    if any(old.fields(items)["verdict"]!="conforming" for items in lists):
        return old.result("nonconforming","two_return_branch_field_policy")
    return old.result("conforming","both_literal_branches_match")


def main():
    if len(sys.argv)!=1:
        raise SystemExit("Only the source default is supported")
    raw=sys.stdin.buffer.read(MAX+1)
    old=old_evaluator()
    row=old.result("indeterminate","input_budget") if len(raw)>MAX else inspect(raw,old)
    print(json.dumps(row,sort_keys=True))


if __name__=="__main__":
    main()
