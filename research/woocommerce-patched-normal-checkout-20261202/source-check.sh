set -eu
ref=89153b67a27a0bcbf983d4ffd020a86f90e493ec
base=https://raw.githubusercontent.com/woocommerce/woocommerce/$ref/plugins/woocommerce
curl -fsSL "$base/src/StoreApi/Authentication.php" -o /tmp/wc-auth.php
curl -fsSL "$base/tests/php/src/StoreApi/AuthenticationTest.php" -o /tmp/wc-auth-test.php
curl -fsSL https://api.github.com/repos/woocommerce/woocommerce/releases/tags/11.3.1 -o /tmp/wc-release.json
python - <<'PY'
import json,hashlib,zipfile
asset=next(a for a in json.load(open('/tmp/wc-release.json'))['assets'] if a['name']=='woocommerce.zip')
b=open('/tmp/wc1131.zip','rb').read()
assert 'sha256:'+hashlib.sha256(b).hexdigest()==asset['digest'] and len(b)==asset['size']
print(asset['browser_download_url'],asset['digest'],len(b))
s=zipfile.ZipFile('/tmp/wc1131.zip').read('woocommerce/src/StoreApi/Authentication.php')
assert s==open('/tmp/wc-auth.php','rb').read()
print('Authentication.php byte match',hashlib.sha256(s).hexdigest(),len(s))
PY
sed -n '153,166p' /tmp/wc-auth.php
rg -n 'function test_' /tmp/wc-auth-test.php
