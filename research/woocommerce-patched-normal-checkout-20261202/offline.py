from pathlib import Path
import re, hashlib, zipfile
source = zipfile.ZipFile('/tmp/wc1131.zip').read('woocommerce/src/StoreApi/Authentication.php').decode()
test = Path('/tmp/wc-auth-test.php').read_text()
assert re.search(r"if \( \$allowed_origin \) \{\s*\$server->send_header\( 'Access-Control-Allow-Credentials', 'true' \);\s*\}", source)
assert "CartTokenUtils::validate_cart_token( $this->get_cart_token( $request ) ) || $allowed_origin" in source
for case, expected in [('allowed origin', "'allowed', 'none', true, true"), ('unknown origin valid token', "'unknown', 'valid', true, false")]:
    assert re.search(re.escape("'"+case+"'")+r'\s*=> array\( '+re.escape(expected)+r' \)', test)
    print('PASS static upstream provider row:',case,expected)
print('PASS static packaged credential guard and token/origin condition')
print('Official test file SHA-256:',hashlib.sha256(test.encode()).hexdigest())
