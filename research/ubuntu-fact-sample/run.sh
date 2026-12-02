# 从报告入口固定提交的仓库根目录执行。先把导出 CLI 固定原件置于 /tmp/sample-export.py。
set -eu
r=research/ubuntu-fact-sample
c=research/inventory-ambiguities/raw
test "$(git hash-object /tmp/sample-export.py)" = 4e606141caefcf817c878ec2c921074b69dd486b
set +e
python3 patch_decisions.py --catalog "$c/synthetic-catalog.json" --checkpoint "$c/synthetic-checkpoint.json" --output "$r/raw.md" --ubuntu-8678-inventory "$r/inventory.json" > "$r/report.stdout" 2> "$r/report.stderr"
rc=$?
echo "patch_decisions.py $rc" > "$r/exits.txt"
[ "$rc" = 0 ] || exit "$rc"
python3 /tmp/sample-export.py "$r/archive.json" "$r/ledger.json" > "$r/handoff.json" 2> "$r/export.stderr"
rc=$?
echo "export.py $rc" >> "$r/exits.txt"
exit "$rc"
