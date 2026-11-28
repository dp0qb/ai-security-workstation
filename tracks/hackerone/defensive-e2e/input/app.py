"""Owned synthetic WSGI catalog. No listener, writes, or external calls."""
import json
from pathlib import Path

CONFIG = Path(__file__).with_name("profiles.json")

def load(mode):
    return json.loads(CONFIG.read_text())[mode]

def create(mode):
    profile = load(mode)

    def app(environ, start_response):
        if environ["REQUEST_METHOD"] != "GET" or environ["PATH_INFO"] != "/catalog":
            start_response("404 Not Found", [("Content-Type", "text/plain")])
            return [b"not found"]
        body = json.dumps({"collection":profile["collection"], "count":0}).encode()
        headers = [
            ("Content-Type", "application/json"),
            ("Content-Length", str(len(body))),
            ("Cache-Control", profile["cache_policy"]),
            ("X-Content-Type-Options", profile["mime_guard"]),
        ]
        start_response("200 OK", headers)
        return [body]
    return app
