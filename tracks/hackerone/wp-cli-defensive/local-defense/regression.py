#!/usr/bin/env python3
"""Run only normal UI reads and local WordPress policy checks; no external URLs are fetched."""
import argparse, contextlib, hashlib, http.client, json, os, re, secrets, shutil, socket, sqlite3, stat, subprocess, tarfile, tempfile, time
from http.cookies import SimpleCookie
from pathlib import Path
from urllib.parse import urlencode, urlsplit

def ensure(ok, reason):
    if not ok:
        raise RuntimeError(reason)

def routes():
    interfaces = [x.split(":")[0].strip() for x in Path("/proc/net/dev").read_text().splitlines()[2:]]
    v4 = Path("/proc/net/route").read_text().splitlines()[1:]
    v6 = [x for x in Path("/proc/net/ipv6_route").read_text().splitlines() if x.split()[-1] != "lo"]
    uid = os.getuid()
    cap = int(re.search(r"^CapEff:\s+([\da-f]+)",Path("/proc/self/status").read_text(),re.M)[1],16)
    ensure(uid != 0 and cap == 0 and interfaces == ["lo"] and not v4 and not v6, "Requires ordinary UID and isolated loopback-only cloud shell")
    return {"uid":uid, "effective_caps":cap, "interfaces":interfaces, "ipv4_routes":len(v4), "non_loopback_ipv6_routes":len(v6)}

def request(port, path, method="GET", data=None, jar=None):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=4)
    headers = {}
    if jar:
        headers["Cookie"] = "; ".join(k+"="+v for k,v in jar.items())
    if data is not None:
        data = urlencode(data)
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    try:
        connection.request(method, path, body=data, headers=headers)
        response = connection.getresponse()
        observed = {"status":response.status, "headers":response.getheaders(), "body":response.read(4_000_000).decode("utf-8","replace")}
    finally:
        connection.close()
    if jar is not None:
        for name, value in observed["headers"]:
            if name.lower() == "set-cookie":
                cookie = SimpleCookie()
                cookie.load(value)
                jar.update({k:m.value for k,m in cookie.items() if m.value and m.value != "deleted"})
    return observed

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("native_app",type=Path)
    parser.add_argument("php_prefix",type=Path)
    args=parser.parse_args()
    if os.name != "posix":
        raise RuntimeError("Linux cloud fixture only")
    start=time.monotonic()
    os.umask(0o077)
    isolation=routes()
    app, prefix=args.native_app.resolve(), args.php_prefix.resolve()
    source=app/"site-input/wordpress"
    database=app/"db-state/site.sqlite"
    configure=(source/"wp-config.php").read_text()
    archived=(app/"wordpress.tar.gz").open("rb")
    with archived:
        ensure(hashlib.file_digest(archived,"sha256").hexdigest()=="786bf2fc7b2dfa0e2cc5d7833b1e360bfec304d56bae841626b5bb9863e5ac8c","Unexpected archived fixture version")
    # Bind the reviewed policy and login code to the already verified archive.
    reviewed=["wp-login.php","wp-admin/options-general.php","wp-includes/capabilities.php","wp-includes/load.php",
              "wp-includes/pluggable.php","wp-includes/class-wp-http.php","wp-includes/cron.php"]
    with tarfile.open(app/"wordpress.tar.gz", "r:gz") as tar:
        for rel in reviewed:
            with tar.extractfile("wordpress/"+rel) as original:
                ensure(hashlib.file_digest(original,"sha256").digest()==hashlib.sha256((source/rel).read_bytes()).digest(),
                       "Reviewed source mismatch: "+rel)
    ensure(not any(p.is_symlink() for p in source.rglob("*")), "Fixture source contains symlink")
    php=[str(prefix/"usr/bin/php8.4"),"-n","-d",f"extension_dir={app/'ext/usr/lib/php/20240924'}"]
    for extension in ("phar","iconv","pdo","pdo_sqlite","sqlite3"):
        php.extend(("-d",f"extension={extension}"))
    php.extend(("-d","memory_limit=192M","-d","allow_url_fopen=0","-d","display_errors=0"))
    steps={}
    with tempfile.TemporaryDirectory(prefix="wp-defense-") as directory:
        temp=Path(directory).resolve()
        env={"PATH":"/usr/bin:/bin","HOME":str(temp),"LD_LIBRARY_PATH":str(prefix/"usr/lib/x86_64-linux-gnu"),"LC_ALL":"C"}
        site=temp/"site-input/wordpress"
        db=temp/"db-state/site.sqlite"
        shutil.copytree(source,site)
        def backup(src,dst):
            with contextlib.closing(sqlite3.connect(src.resolve().as_uri()+"?mode=ro",uri=True)) as original, contextlib.closing(sqlite3.connect(dst)) as snapshot:
                original.backup(snapshot)
        db.parent.mkdir(mode=0o700)
        backup(database,db)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port=sock.getsockname()[1]
        url=f"http://127.0.0.1:{port}"
        ensure(configure.startswith("<?php\n"), "Unexpected trusted fixture config format")
        fixed=f"define('WP_HOME','{url}');\ndefine('WP_SITEURL','{url}');\n"
        for key in ("AUTH_KEY","SECURE_AUTH_KEY","LOGGED_IN_KEY","NONCE_KEY","AUTH_SALT","SECURE_AUTH_SALT","LOGGED_IN_SALT","NONCE_SALT"):
            fixed+=f"define('{key}','{secrets.token_hex(32)}');\n"
        config=site/"wp-config.php"
        config.write_text("<?php\n"+fixed+configure[6:])
        secret=temp/"roles.json"
        roles={role:secrets.token_hex(24) for role in ("subscriber","author","editor","administrator")}
        secret.write_text(json.dumps(roles))
        def mode(path): return oct(stat.S_IMODE(path.stat().st_mode))
        protection={"db_outside_root":not db.resolve().is_relative_to(site.resolve()),"database_mode":mode(db),
                    "database_dir_mode":mode(db.parent),"config_mode":mode(config),"fixture_secret_outside_root":not secret.resolve().is_relative_to(site.resolve())}
        ensure(protection=={"db_outside_root":True,"database_mode":"0o600","database_dir_mode":"0o700","config_mode":"0o600","fixture_secret_outside_root":True}, "Fixture file containment failed")
        role_proc=subprocess.run(php+[str(Path(__file__).with_name("roles.php").resolve()),str(site),str(secret)],env=env,capture_output=True,text=True,timeout=25)
        ensure(role_proc.returncode==0,f"Policy regression PHP exit {role_proc.returncode}; stderr bytes={len(role_proc.stderr)}")
        policy=json.loads(role_proc.stdout)
        secret.unlink()
        ensure(all(row["pass"] for row in policy["rows"].values()) and all(policy["config"].values()),"Role/config policy mismatch")
        def check(name,result,expected,marker=None,redirect=None):
            matched=None if marker is None else marker in result["body"]
            route=None if redirect is None else next((v for k,v in result["headers"] if k.lower()=="location"),"")
            redirect_ok=None if redirect is None else (
                urlsplit(route).path==redirect and
                urlsplit(route).netloc in ("",f"127.0.0.1:{port}") and
                urlsplit(route).scheme in ("","http"))
            steps[name]={"status":result["status"],"content_marker":matched,"redirect_matches":redirect_ok}
            ensure(result["status"]==expected and matched is not False and redirect_ok is not False,f"{name}: {steps[name]}")
        with tempfile.TemporaryFile(mode="w+b") as server_log:
            process=subprocess.Popen(php+["-S",f"127.0.0.1:{port}","-t",str(site)],env=env,stdout=server_log,stderr=server_log)
            try:
                for _ in range(50):
                    ensure(process.poll() is None,"PHP local listener exited before ready")
                    try:
                        probe=request(port,"/wp-login.php")
                        break
                    except OSError:
                        time.sleep(0.04)
                else:
                    raise RuntimeError("PHP local listener not ready")
                check("anonymous_login_form",probe,200,'name="log"')
                check("anonymous_home",request(port,"/"),200,"Dot Defense Public Fixture")
                check("anonymous_published_post",request(port,"/?p="+str(policy["public_post_id"])),200,"Synthetic business content.")
                check("anonymous_dashboard_redirect",request(port,"/wp-admin/"),302,redirect="/wp-login.php")
                for role in ("subscriber","administrator"):
                    jar={}
                    check(role+"_login_form",request(port,"/wp-login.php",jar=jar),200,'name="log"')
                    response=request(port,"/wp-login.php","POST",{"log":"fixture_"+role,"pwd":roles[role],
                        "testcookie":"1","redirect_to":url+"/wp-admin/","wp-submit":"Log In"},jar)
                    check(role+"_login_success",response,302,redirect="/wp-admin/profile.php" if role=="subscriber" else "/wp-admin/")
                    session=[]
                    for key,value in response["headers"]:
                        if key.lower()=="set-cookie":
                            cookie=SimpleCookie()
                            cookie.load(value)
                            session.extend(bool(m["httponly"]) for k,m in cookie.items() if re.match(r"^wordpress_(?:logged_in_)?[0-9a-f]{32}$",k) and m.value and m.value!="deleted")
                    ensure(session and all(session),"Expected HttpOnly on session cookies")
                    steps[role+"_login_success"]["session_cookie_http_only"]=True
                    check(role+"_profile",request(port,"/wp-admin/profile.php",jar=jar),200,"profile-page")
                    if role=="administrator":
                        check("administrator_settings",request(port,"/wp-admin/options-general.php",jar=jar),200,"options-general-php")
                    else:
                        check("subscriber_settings_denied",request(port,"/wp-admin/options-general.php",jar=jar),403)
            finally:
                process.terminate()
                process.wait(timeout=5)
            server_log.seek(0)
            log=server_log.read().decode("utf-8","replace")
            log_evidence={"request_status_lines":len(re.findall(r"\[\d{3}\]:",log)),"php_error_lines":len(re.findall(r"PHP (?:Warning|Fatal error|Parse error|Notice)",log))}
            ensure(log_evidence=={"request_status_lines":len(steps),"php_error_lines":0},f"Unexpected server log summary: {log_evidence}")
        ensure(policy["file_mods_baseline"]=={"install_plugins":True,"update_plugins":True,"manage_options":True},
               "Unexpected baseline file modification policy")
        config.write_text(config.read_text().replace("<?php\n","<?php\ndefine('DISALLOW_FILE_MODS',true);\n",1))
        hardened=subprocess.run(php+[str(Path(__file__).with_name("roles.php").resolve()),str(site),"--verify-file-mods"],
                                env=env,capture_output=True,text=True,timeout=25)
        ensure(hardened.returncode==0,f"Hardened policy PHP exit {hardened.returncode}; stderr bytes={len(hardened.stderr)}")
        policy["file_mods_hardened"]=json.loads(hardened.stdout)
        ensure(policy["file_mods_hardened"]=={"install_plugins":False,"update_plugins":False,"manage_options":True},
               "File modification hardening did not match policy")
        ensure(routes()==isolation,"Observed network boundary changed")
        with contextlib.closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True)) as conn:
            health=conn.execute("PRAGMA quick_check").fetchone()[0]
            persistent=conn.execute("SELECT COUNT(*) FROM wp_posts WHERE post_title=? AND post_status=?",("Dot Defense Public Fixture","publish")).fetchone()[0]
        ensure(health=="ok" and persistent==1,"Unexpected persistence readback")
    print(json.dumps({"elapsed_seconds":round(time.monotonic()-start,3),"isolation":isolation,"http":steps,
        "reviewed_core_files_archive_matched":len(reviewed),"listen_address":"127.0.0.1; ephemeral port","php_server_log":log_evidence,"policy":policy,"files":protection,
        "sqlite":{"quick_check":health,"published_rows":persistent},"cleanup":{"server_stopped":True,"temporary_fixture_removed":not temp.exists()}},indent=2))
if __name__=="__main__":
    main()
