#!/usr/bin/env python3
"""Verify session lifecycle in an existing disposable, loopback-only WordPress fixture."""
import contextlib
import hashlib
from html.parser import HTMLParser
from http.cookiejar import CookieJar
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
import time
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPCookieProcessor, HTTPRedirectHandler, ProxyHandler, Request, build_opener

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from regression import ensure, routes
from recovery import sqlite_copy

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

class LogoutLink(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and attrs.get("href") and "action=logout" in attrs["href"]:
            self.links.append(attrs["href"])

def run(app, prefix):
    started = time.monotonic()
    os.umask(0o077)
    isolation = routes()
    source = app/"site-input/wordpress"
    archive = app/"wordpress.tar.gz"
    with archive.open("rb") as f:
        ensure(hashlib.file_digest(f,"sha256").hexdigest()=="786bf2fc7b2dfa0e2cc5d7833b1e360bfec304d56bae841626b5bb9863e5ac8c",
               "Expected locked core archive")
    ensure(not any(p.is_symlink() for p in source.rglob("*")), "No symlinks allowed in baseline")
    reviewed = ["wp-login.php", "wp-includes/pluggable.php", "wp-includes/user.php",
                "wp-includes/class-wp-user.php", "wp-includes/class-wp-session-tokens.php", "wp-admin/options-general.php"]
    with tarfile.open(archive,"r:gz") as tar:
        for filename in reviewed:
            with tar.extractfile("wordpress/"+filename) as item:
                ensure(hashlib.file_digest(item,"sha256").digest()==hashlib.sha256((source/filename).read_bytes()).digest(),
                       "Reviewed source differs from archive: "+filename)
    with tempfile.TemporaryDirectory(prefix="wp-session-") as directory:
        temp = Path(directory).resolve()
        site, db = temp/"site-input/wordpress", temp/"db-state/site.sqlite"
        db.parent.mkdir(mode=0o700)
        shutil.copytree(source,site)
        sqlite_copy(app/"db-state/site.sqlite",db)
        ensure(not db.resolve().is_relative_to(site) and db.stat().st_mode & 0o777==0o600,"Uncontained fixture data")
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port = sock.getsockname()[1]
        origin = f"http://127.0.0.1:{port}"
        config = site/"wp-config.php"
        contents = config.read_text()
        ensure(contents.startswith("<?php\n"),"Expected verified fixture config")
        salt_keys = ("AUTH_KEY","SECURE_AUTH_KEY","LOGGED_IN_KEY","NONCE_KEY","AUTH_SALT","SECURE_AUTH_SALT","LOGGED_IN_SALT","NONCE_SALT")
        fixed = f"define('WP_HOME','{origin}');\ndefine('WP_SITEURL','{origin}');\n"
        fixed += "".join(f"define('{name}','{secrets.token_hex(32)}');\n" for name in salt_keys)
        config.write_text("<?php\n"+fixed+contents[6:])
        passwords = {key:secrets.token_hex(24) for key in ("subject","control")}
        secret = temp/"fixture.json"
        secret.write_text(json.dumps(passwords))
        php = [str(prefix/"usr/bin/php8.4"),"-n","-d",f"extension_dir={app/'ext/usr/lib/php/20240924'}"]
        for extension in ("phar","iconv","pdo","pdo_sqlite","sqlite3"):
            php.extend(("-d",f"extension={extension}"))
        php.extend(("-d","display_errors=0","-d","allow_url_fopen=0","-d","memory_limit=192M"))
        env = {"PATH":"/usr/bin:/bin","HOME":directory,"LD_LIBRARY_PATH":str(prefix/"usr/lib/x86_64-linux-gnu"),"LC_ALL":"C"}
        tool = str(Path(__file__).with_name("session-fixture.php").resolve())
        def fixture(op,*args):
            p = subprocess.run(php+[tool,str(site),op,*args],env=env,capture_output=True,text=True,timeout=15)
            ensure(p.returncode==0 and not p.stderr,f"Local fixture step {op} failed, exit={p.returncode}, stderr bytes={len(p.stderr)}")
            return json.loads(p.stdout)
        ensure(fixture("seed",str(secret))=={"seeded":True},"Could not initialize owned fixture")
        secret.unlink()
        def client():
            return build_opener(ProxyHandler({}),NoRedirect(),HTTPCookieProcessor(CookieJar()))
        steps = {}
        def go(browser, path, data=None):
            dst = urlsplit(path)
            ensure(not dst.netloc and not dst.scheme and path.startswith("/") and not path.startswith("//"),"Expected local site path only")
            req = Request(origin+path,data=None if data is None else urlencode(data).encode())
            try:
                response = browser.open(req,timeout=4)
            except HTTPError as http:
                response = http
            with contextlib.closing(response):
                return response.code,response.headers.get("Location",""),response.read(2_000_000).decode("utf-8","replace")
        def inspect(name, observed, expected, marker=None, redirect=None):
            code, loc, body = observed
            result = {"http_status":code}
            ok = code==expected
            if redirect is not None:
                location = urlsplit(loc)
                result["redirect_path_matches"] = location.path==redirect and location.netloc in ("",f"127.0.0.1:{port}") and location.scheme in ("","http")
                ok &= result["redirect_path_matches"]
            if marker is not None:
                result["page_matches"] = marker in body
                ok &= result["page_matches"]
            steps[name] = result
            ensure(ok,f"{name} unexpected: {result}")
            return body
        profile, settings = "/wp-admin/profile.php", "/wp-admin/options-general.php"
        def login(name, account, browser, prereq=False):
            if not prereq:
                inspect(name+"_form",go(browser,"/wp-login.php"),200,'name="log"')
            inspect(name+"_login",go(browser,"/wp-login.php",{"log":"fixture_"+account,"pwd":passwords[account],
                    "testcookie":"1","redirect_to":origin+profile,"wp-submit":"Log In"}),302,redirect=profile)
        def check(name,browser,path,expected,**kwargs):
            return inspect(name,go(browser,path),expected,**kwargs)
        subject_a, subject_b, control = client(), client(), client()
        with tempfile.TemporaryFile(mode="w+b") as local_log:
            proc = subprocess.Popen(php+["-S",f"127.0.0.1:{port}","-t",str(site)],env=env,stdout=local_log,stderr=local_log)
            try:
                for _ in range(50):
                    ensure(proc.poll() is None,"Local HTTP server exited before ready")
                    try:
                        probe = go(subject_a,"/wp-login.php")
                        break
                    except OSError:
                        time.sleep(.04)
                else:
                    raise RuntimeError("No loopback HTTP listener")
                inspect("a_form",probe,200,'name="log"')
                login("a","subject",subject_a,True)
                login("b","subject",subject_b)
                login("control","control",control)
                check("a_admin_before",subject_a,settings,200,marker="options-general-php")
                check("b_admin_before",subject_b,settings,200,marker="options-general-php")
                check("control_admin_before",control,settings,200,marker="options-general-php")
                store = {"before":fixture("count"),"after_demotion":fixture("demote")}
                for name,browser in (("a",subject_a),("b",subject_b)):
                    check(name+"_settings_after_demotion",browser,settings,403)
                    check(name+"_profile_after_demotion",browser,profile,200,marker="profile-page")
                body = check("a_profile_for_signout",subject_a,profile,200,marker="profile-page")
                parsed = LogoutLink()
                parsed.feed(body)
                ensure(bool(parsed.links),"Expected normal logout link in profile")
                logout = urlsplit(parsed.links[0])
                ensure(logout.scheme=="http" and logout.netloc==f"127.0.0.1:{port}" and logout.path=="/wp-login.php","Unexpected logout destination")
                check("a_signout",subject_a,logout.path+"?"+logout.query,302,redirect="/wp-login.php")
                check("a_profile_after_signout",subject_a,profile,302,redirect="/wp-login.php")
                check("b_profile_after_a_signout",subject_b,profile,200,marker="profile-page")
                store["after_signout"] = fixture("count")
                subject_a = client()
                login("a_fresh","subject",subject_a)
                check("a_fresh_profile_before_revoke",subject_a,profile,200,marker="profile-page")
                store["before_revoke"] = fixture("count")
                store["after_revoke"] = fixture("revoke")
                for name,browser in (("a_fresh",subject_a),("b",subject_b)):
                    check(name+"_profile_after_revoke",browser,profile,302,redirect="/wp-login.php")
                check("control_admin_after_revoke",control,settings,200,marker="options-general-php")
                fresh_browser = client()
                login("new_login_after_revoke","subject",fresh_browser)
                check("new_profile_after_revoke",fresh_browser,profile,200,marker="profile-page")
                store["after_new_login"] = fixture("count")
                replacement = secrets.token_hex(24)
                replacement_file = temp/"replacement.txt"
                replacement_file.write_text(replacement)
                store["after_password_rotation"] = fixture("rotate",str(replacement_file))
                replacement_file.unlink()
                check("old_session_after_password_rotation",fresh_browser,profile,302,redirect="/wp-login.php")
                denied = client()
                inspect("previous_password_form",go(denied,"/wp-login.php"),200,'name="log"')
                inspect("previous_password_rejected",go(denied,"/wp-login.php",{"log":"fixture_subject","pwd":passwords["subject"],
                        "testcookie":"1","redirect_to":origin+profile,"wp-submit":"Log In"}),200,marker='id="login_error"')
                check("previous_password_no_session",denied,profile,302,redirect="/wp-login.php")
                passwords["subject"] = replacement
                new = client()
                login("rotated_password","subject",new)
                check("rotated_password_profile",new,profile,200,marker="profile-page")
                store["after_rotated_password_login"] = fixture("count")
                store["after_explicit_final_revoke"] = fixture("revoke")
                check("rotated_session_after_explicit_revoke",new,profile,302,redirect="/wp-login.php")
                check("control_final",control,settings,200,marker="options-general-php")
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=4)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait(timeout=4)
            local_log.seek(0)
            logs = local_log.read().decode("utf-8","replace")
            counts = {"http_status_lines":len(re.findall(r"\[\d{3}\]:",logs)),
                      "php_diagnostic_lines":len(re.findall(r"PHP (?:Warning|Fatal error|Parse error|Notice)",logs))}
            ensure(counts=={"http_status_lines":len(steps),"php_diagnostic_lines":0},"Server status logs did not match")
        ensure([x["subject_sessions"] for x in store.values()]==[2,2,1,2,0,1,1,2,0],"Unexpected subject session lifecycle")
        ensure(all(x["control_sessions"]==1 for x in store.values()),"Control session changed")
        ensure(list(map(lambda x:x["subject_role"],store.values()))==[["administrator"]]+[["subscriber"]]*8,"Unexpected role transition")
        ensure(routes()==isolation,"Boundary observation changed")
    return {"elapsed_seconds":round(time.monotonic()-started,3),"isolation":isolation,
            "checked_core_files":len(reviewed),"http":steps,"application_session_counts":store,"logs":counts,
            "server_stopped":proc.poll() is not None,"fixture_removed":not temp.exists()}

if __name__=="__main__":
    if len(sys.argv)!=3:
        raise SystemExit("Usage: session-regression.py NATIVE_APP VERIFIED_PHP_PREFIX")
    print(json.dumps(run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve()),indent=2))
