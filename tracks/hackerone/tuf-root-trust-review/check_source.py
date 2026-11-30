import ast, hashlib, json
from pathlib import Path

trusted_path=Path("trusted-input.py")
updater_path=Path("updater-input.py")
trusted=ast.parse(trusted_path.read_bytes())
updater=ast.parse(updater_path.read_bytes())

def fn(syntax,name):
    return next(n for n in ast.walk(syntax) if isinstance(n, ast.FunctionDef) and n.name==name)
def methods(f,name):
    return sorted(n.lineno for n in ast.walk(f) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr==name)
root=fn(trusted,"update_root")
old=methods(root,"_load_data")
next_version=[n.lineno for n in ast.walk(root) if isinstance(n,ast.Compare) and "new_root.version" in ast.unparse(n) and "self.root.version + 1" in ast.unparse(n)]
new=methods(root,"verify_delegate")
admit=methods(root,"_add")
assert all(len(x)==1 for x in [old,next_version,new,admit]) and old[0]<next_version[0]<new[0]<admit[0]
legacy=methods(fn(trusted,"_load_from_metadata"),"verify_delegate")
envelope=methods(fn(trusted,"_load_from_simple_envelope"),"verify_delegate")
expiry=methods(fn(trusted,"update_timestamp"),"is_expired")
cache=methods(fn(updater,"_load_root"),"update_root")
persist=methods(fn(updater,"_load_root"),"_persist_root")
assert len(legacy)==len(envelope)==len(expiry)==len(persist)==1 and len(cache)==2 and cache[-1]<persist[0]
print(json.dumps({"input_sha256":{x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in [trusted_path,updater_path]},
    "observations":{"old_verification_entry":old,"version_successor":next_version,"new_verification":new,
    "admission":admit,"verify_legacy":legacy,"verify_simple_envelope":envelope,"root_expiry_in_timestamp":expiry,
    "cache_and_download_validate":cache,"remote_persist_after_validation":persist},
    "mode":"static source assertion; no runtime crypto or network repository"},indent=2))
