"""Compare the measured HTTPX graph with a hand-read default graph for this interpreter."""
import sys
from email.parser import Parser
from importlib import metadata
from types import SimpleNamespace

from closure import closure

expected = {
    "httpx": {"anyio", "certifi", "httpcore", "idna"},
    "anyio": {"idna", "typing-extensions"},
    "httpcore": {"certifi", "h11"},
    "certifi": set(), "h11": set(), "idna": set(), "typing-extensions": set(),
}
print(sys.version, "packaging", metadata.version("packaging"))
for name in expected:
    headers = Parser().parsestr(metadata.distribution(name).read_text("METADATA"))
    print(name, headers["Version"], headers.get_all("Requires-Dist", []))
result = closure("httpx")
assert {(e["parent"], e["child"]) for e in result["edges"]} == {
    (parent, child) for parent, children in expected.items() for child in children}
assert len(result["edges"]) == 8 and result["required"] == sorted(expected) and not result["problems"]

fixture = {"a": ["b", "c"], "b": ["shared>=1"], "c": ["shared>=2", "absent"], "shared": ["a"]}


def lookup(name):
    if name not in fixture:
        raise metadata.PackageNotFoundError(name)
    return SimpleNamespace(requires=fixture[name], version="1")


control = closure("a", lookup)
print(control)
assert control["required"] == ["a", "absent", "b", "c", "shared"]
assert len(control["edges"]) == 6
assert control["problems"] == ["c -> absent: missing", "c -> shared>=2: version_mismatch"]
print("PASS")
