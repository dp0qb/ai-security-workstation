#!/bin/bash
set -euo pipefail
test "$#" -eq 2
prefix="$(realpath -- "$1")"
cd -- "$2"
sample="$PWD"
test "$(git hash-object CSV.php)" = d6688b5b754402bb32541c5ce6d157d42f123daa
printf '%s  CSV.php\n' 8b0b68870b947ac1467bc5a40ab13b567cbc0ee5c8c5b5a0958a5a75a3cc34c9 | sha256sum --strict -c
printf 'foo,bar\nbaz,qux\n' | cmp - fixture.csv
test "$(sha256sum smoke.php | cut -d ' ' -f 1)" = '2036bf9684467ebd28e2522f9d857088d375c3688eaecc4ea2a6a4efe7b9a267'
before="$(readlink /proc/self/ns/net)"
id_before="$(id -u)"
test "$id_before" -ne 0
timeout 20s unshare --user --map-current-user --net --pid --fork --kill-child \
 env -i PATH=/usr/bin:/bin HOME="$sample" LC_ALL=C \
 /bin/bash -euo pipefail -c '
 test "$$" -eq 1
 test "$(id -u)" = "$3"
 test "$(readlink /proc/self/ns/net)" != "$4"
 test "$(awk -F: "NR > 2 {gsub(/ /,\"\",\$1); print \$1}" /proc/net/dev)" = lo
 test "$(awk "\$1 != \"Iface\" && NF {n++} END {print n+0}" /proc/net/route)" -eq 0
 test "$(awk "\$NF != \"lo\" {n++} END {print n+0}" /proc/net/ipv6_route)" -eq 0
 export LD_LIBRARY_PATH="$1/usr/lib/x86_64-linux-gnu"
 cd "$2"
 "$1/usr/bin/php8.4" -n -v
 "$1/usr/bin/php8.4" -n -d "open_basedir=$2" -d allow_url_fopen=0 -d allow_url_include=0 \
    -d memory_limit=64M smoke.php >stdout.txt 2>stderr.txt
 test ! -s stderr.txt
 printf "ordinary_csv_ok\n" | cmp - stdout.txt
 printf "boundary=separate-net-and-pid; loopback-only; ordinary-uid-unchanged\n"
 cat stdout.txt
 ' wpcli "$prefix" "$sample" "$id_before" "$before"
