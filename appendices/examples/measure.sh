#!/bin/sh
# Appendix R examples: assemble each one three ways and report
#   T = (routine run) - (setup only), and the self-check exit code.
# usage: sh measure.sh [file.a80 ...]      needs sjasmplus and a current mze (MinZ);
# set MZE=/path/to/mze if the one on PATH is older than December 2026 (it would report 0 T)
cd "$(dirname "$0")" || exit 1
MZE="${MZE:-mze}"
out="${TMPDIR:-.}/appr_build.$$"; mkdir -p "$out"
[ $# -eq 0 ] && set -- appr_*.a80
fail=0
for f in "$@"; do
    n=$(basename "$f" .a80)
    sjasmplus --nologo --raw="$out/$n.run.bin" "$f" >/dev/null 2>&1 &&
    sjasmplus --nologo -DBASE --raw="$out/$n.base.bin" "$f" >/dev/null 2>&1 &&
    sjasmplus --nologo -DCHECK --raw="$out/$n.check.bin" "$f" >/dev/null 2>&1 || { echo "FAIL  $n (assembly)"; fail=1; continue; }
    run=$("$MZE" "$out/$n.run.bin" --cycles 2>&1 | sed -n 's/.*Total execution: \([0-9]*\).*/\1/p')
    base=$("$MZE" "$out/$n.base.bin" --cycles 2>&1 | sed -n 's/.*Total execution: \([0-9]*\).*/\1/p')
    "$MZE" "$out/$n.check.bin" >/dev/null 2>&1; rc=$?
    if [ -z "$run" ] || [ "$run" -eq 0 ]; then echo "FAIL  $n ($MZE reports no T-states: too old?)"; fail=1; continue; fi
    [ "$rc" -eq 0 ] && s="  OK" || { s="FAIL"; fail=1; }
    echo "$s  $n  routine $((run - base)) T  self-check exit $rc"
done
rm -rf "$out"
exit $fail
