#!/bin/sh
# Runs built QtTest programs side by side, one process per test function.
# Usage, inside `sfdk build-shell`: run-qttests.sh <tests build dir> [jobs [suite...]]
# Finds <dir>/<suite>/tst_*. Suites must not share ports, files or a display.
# The suites named run whole: their test functions depend on each other.
set -eu
[ $# -ge 1 ] || { echo "Usage: $0 <tests build dir> [jobs [suite...]]" >&2; exit 2; }
root=$(cd "$1" && pwd); jobs=${2:-4}
if [ $# -gt 2 ]; then shift 2; whole=" $* "; else whole=" "; fi
out=$(mktemp -d); export out
for bin in "$root"/*/tst_*; do
    [ -f "$bin" ] && [ -x "$bin" ] || continue
    names=$(cd "${bin%/*}" && "$bin" -functions 2>/dev/null | sed -n 's/()$//p') || true
    # A suite that lists nothing would otherwise count as "0 failed".
    [ -n "$names" ] || { echo "No test functions listed by $bin" >&2; exit 1; }
    suite=${bin%/*}; suite=${suite##*/}
    case $whole in *" $suite "*) names=--whole ;; esac
    for name in $names; do echo "$bin $name"; done
done > "$out/list"
[ -s "$out/list" ] || { echo "No test programs in $root" >&2; exit 1; }
status=0
xargs -P "$jobs" -L 1 sh -c '
    log=$out/${1##*/}.$2.log
    cd "${1%/*}" && if [ "$2" = --whole ]; then timeout 300 "$1"; else timeout 300 "$1" "$2"; fi > "$log" 2>&1 && exit 0
    echo "FAILED: ${1##*/} $2" >> "$out/failed"; exit 1' _ < "$out/list" || status=1
[ ! -f "$out/failed" ] || sort "$out/failed"
# Every process also reports initTestCase and cleanupTestCase as passed.
cat "$out"/*.log | awk -v n="$(wc -l < "$out/list")" '/^Totals:/ {t++; p+=$2; f+=$4; s+=$6}
    END {printf "%d runs, %d reports: %d passed, %d failed, %d skipped\n", n, t, p-2*t, f, s; exit t != n}' || status=1
echo "Logs: $out"
exit $status
