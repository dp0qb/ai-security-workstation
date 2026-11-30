#!/bin/bash
set -eu
base="${1:?runtime location}"
root="$(cd "$(dirname -- "$0")" && pwd)"
p="$base/wpcli-dot-runtime/restore-prefix"; e="$base/wpcli-native-app/ext/usr/lib/php/20240924"
x="$root/debian/prefix/usr/lib/php/20240924"
export LD_LIBRARY_PATH="$p/usr/lib/x86_64-linux-gnu" COMPOSER_HOME="$root/home" COMPOSER_CACHE_DIR="$root/cache" COMPOSER_AUTH='{}' COMPOSER_PROCESS_TIMEOUT=15 COMPOSER_MAX_PARALLEL_HTTP=4
php=("$p/usr/bin/php8.4" -n -d "extension_dir=$e" -d extension=phar -d extension=ctype -d extension=iconv -d extension=pdo -d extension=pdo_sqlite -d extension=tokenizer -d "extension=$x/dom.so" -d "extension=$x/simplexml.so" -d "extension=$x/xml.so" -d "extension=$x/xmlreader.so" -d "extension=$x/xmlwriter.so")
cd "$root/app"
"${php[@]}" ../composer.phar --no-plugins --no-scripts check-platform-reqs --lock >../out/composer-with-xml.stdout 2>../out/composer-with-xml.stderr
echo 0 >../out/composer-with-xml.exit
timeout -k 5s 80s "${php[@]}" ../composer.phar --no-plugins --no-scripts --no-interaction install --prefer-dist --no-progress >../out/composer-install.stdout 2>../out/composer-install.stderr || { echo "$?" >../out/composer-install.exit; exit 0; }
echo 0 >../out/composer-install.exit
