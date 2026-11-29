#!/bin/bash
set -euo pipefail
umask 077
base="$(realpath -- "$1")"; app="$(realpath -- "$2")"
cd "$app"
php="$base/usr/bin/php8.4"; export LD_LIBRARY_PATH="$base/usr/lib/x86_64-linux-gnu"
ext="$app/ext/usr/lib/php/20240924"
test "$(id -u)" != 0 && test "$$" -eq 1
test "$(readlink /proc/self/ns/net)" != "$3"
test "$(awk -F: 'NR>2 { gsub(/ /,"",$1); print $1 }' /proc/net/dev)" = lo
test "$(awk '$1!="Iface" && NF {n++} END {print n+0}' /proc/net/route)" = 0
test "$(awk '$NF!="lo" {n++} END {print n+0}' /proc/net/ipv6_route)" = 0
printf 'isolation=ordinary-uid-%s; loopback-only; no-external-route\n' "$(id -u)"
site="$app/site-input/wordpress"
db="$app/db-state"
mkdir -m 700 "$db"
cp "$site/wp-content/plugins/sqlite-database-integration/db.copy" "$site/wp-content/db.php"
cat >"$site/wp-config.php" <<'PHP'
<?php
define('DB_NAME','dot_fixture');
define('DB_USER','unused');
define('DB_PASSWORD','unused');
define('DB_HOST','localhost');
define('DB_CHARSET','utf8mb4');
define('DB_COLLATE','');
define('DB_PATH', dirname(__DIR__, 2).'/db-state/site.sqlite');
define('DISABLE_WP_CRON', true);
define('WP_HTTP_BLOCK_EXTERNAL', true);
define('AUTOMATIC_UPDATER_DISABLED', true);
define('DISALLOW_FILE_EDIT', true);
$table_prefix = 'wp_';
if (!defined('ABSPATH')) { define('ABSPATH', __DIR__.'/'); }
require_once ABSPATH.'wp-settings.php';
PHP
wp() {
 "$php" -n -d "extension_dir=$ext" -d extension=phar -d extension=iconv -d extension=pdo -d extension=pdo_sqlite -d extension=sqlite3 \
  -d memory_limit=192M "$app/wp-cli.phar" --path="$site" --skip-packages --skip-plugins --skip-themes "$@"
}
wp cli version
wp core version
password="$("$php" -n -r 'echo bin2hex(random_bytes(18));')"
wp core install --url='http://wp-local.invalid' --title='Dot Offline Fixture' --admin_user='labadmin' --admin_password="$password" --admin_email='labadmin@example.invalid' --skip-email
unset password
wp core is-installed
test "$(wp option get blogname)" = 'Dot Offline Fixture'
wp option update blogdescription 'Offline normal workflow'
test "$(wp option get blogdescription)" = 'Offline normal workflow'
id="$(wp post create --post_title='Offline Fixture Record' --post_status=draft --porcelain)"
[[ "$id" =~ ^[0-9]+$ ]]
test "$(wp post get "$id" --field=post_title)" = 'Offline Fixture Record'
test "$(wp post get "$id" --field=post_status)" = draft
test -f "$db/site.sqlite" && test "$(stat -c %a "$db/site.sqlite")" = 600
test "$(stat -c %a "$site/wp-config.php")" = 600
case "$(realpath "$db/site.sqlite")" in "$(realpath "$site")"/*) exit 1;; esac
printf 'wp_cli_normal=passed; sqlite_outside_docroot=passed; local_file_modes=600/600\n'
