"""Offline regression. Exit 77 means neither dependency is available."""
import sys
from importlib.util import find_spec
from secrets import token_bytes


def flask_check():
    from flask import Flask, session
    app = Flask(__name__)
    assert "SECRET_KEY_FALLBACKS" in app.config, "fallback configuration unavailable"
    old, new = token_bytes(32), token_bytes(32)
    app.secret_key = old

    @app.post("/login")
    def login():
        session["subject"] = "fixture"
        return "", 204

    @app.get("/account")
    def account():
        return "", 200 if session.get("subject") == "fixture" else 401

    @app.post("/preference")
    def preference():
        if session.get("subject") != "fixture":
            return "", 401
        session["preference"] = "compact"
        return "", 204

    def check(label, response, expected, issued=None):
        count = len(response.headers.getlist("Set-Cookie"))
        print(label, "status", response.status_code, "set_cookie_count", count)
        assert response.status_code == expected
        if issued is not None:
            assert count == issued

    untouched, reader, writer, fresh = [app.test_client() for _ in range(4)]
    for client in (untouched, reader, writer):
        check("initial-login", client.post("/login"), 204, 1)
    app.config.update(SECRET_KEY=new, SECRET_KEY_FALLBACKS=[old])
    read = reader.get("/account")
    check("transition-read", read, 200)
    check("transition-write", writer.post("/preference"), 204, 1)
    check("transition-login", fresh.post("/login"), 204, 1)
    app.config["SECRET_KEY_FALLBACKS"] = []
    check("retired-untouched", untouched.get("/account"), 401)
    check("retired-reader", reader.get("/account"), 200 if "Set-Cookie" in read.headers else 401)
    check("retired-writer", writer.get("/account"), 200)
    check("retired-fresh", fresh.get("/account"), 200)


def library_check():
    from itsdangerous import BadSignature, URLSafeSerializer
    old, new = token_bytes(32), token_bytes(32)
    original = URLSafeSerializer(old).dumps("fixture")
    transition = URLSafeSerializer([old, new])
    assert transition.loads(original) == "fixture"
    current = transition.dumps("fixture")
    retired = URLSafeSerializer(new)
    try:
        retired.loads(original)
    except BadSignature:
        pass
    else:
        raise AssertionError("retired key accepted")
    assert retired.loads(current) == "fixture"
    print("library_checks_passed=3 application_checks=0")


if __name__ == "__main__":
    if find_spec("flask"):
        flask_check()
    elif find_spec("itsdangerous"):
        library_check()
    else:
        print("BLOCKED flask=absent itsdangerous=absent behavior_checks=0", file=sys.stderr)
        sys.exit(77)
