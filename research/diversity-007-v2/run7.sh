#!/bin/sh
# SKN-DIVERSITY-007.  sh run7.sh check       builds and tests, development seeds only (about a minute)
#                     sh run7.sh rehearse    the whole path of the real run on 256 development seeds
#                     sh run7.sh registered FREEZE_COMMIT    the real run, once, after the freeze and the owner's go-ahead
set -eu
# This branch is a pre-freeze draft. A separately reviewed authorization
# change is required before registered mode can be enabled.
if [ "${1:-check}" = registered ]; then
    echo "refused: pre-freeze draft; registered mode not authorized"
    exit 4
fi
cd "$(dirname "$0")"
sha256sum -c SHA256SUMS --quiet
CXX=${CXX:-g++}; work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
$CXX -O2 -std=c++17 hand7.cpp -o "$work/hand7"; "$work/hand7"
$CXX -O2 -std=c++17 search7.cpp -o "$work/search7"
"$work/search7" 72600000 2 0 1 > "$work/known.csv"; cmp "$work/known.csv" known_rows.csv; echo "known rows: 390 of 390 the same on this machine"
[ "${1:-check}" = check ] && exit 0
if [ "$1" = rehearse ]; then out=rehearsal; first=72600000; count=256; flag=; label="--development 72600000 256"
elif [ "$1" = registered ]; then
    [ -n "${2:-}" ] || { echo "refused: name the freeze commit"; exit 4; }
    here=$(git rev-parse --verify -q HEAD) && want=$(git rev-parse --verify -q "$2^{commit}") && dirt=$(git status --porcelain -- .) || { echo "refused: not a git checkout, or no commit $2"; exit 4; }
    [ -n "$here" ] && [ "$here" = "$want" ] && [ -z "$dirt" ] || { echo "refused: not a clean checkout of $2"; exit 4; }
    $CXX -O2 -std=c++17 -DREGISTERED_RUN search7.cpp -o "$work/search7"; out=registered; first=73400000; count=8192; flag=--registered; label=--registered
else echo "usage: sh run7.sh check | rehearse | registered FREEZE_COMMIT"; exit 2; fi
[ ! -e "$out" ] || { echo "refused: $out exists; a second run is a new study"; exit 4; }
mkdir "$out"; $CXX --version | head -1 > "$out/machine.txt"; uname -m >> "$out/machine.txt"
pids=; for part in 0 1 2 3 4 5 6 7; do "$work/search7" $first $count $part 8 $flag > "$out/part$part.csv" & pids="$pids $!"; done
for pid in $pids; do wait "$pid" || { echo "a part failed: the run is INVALID and stays as it is"; exit 5; }; done
for part in 0 1 2 3 4 5 6 7; do gzip -9n "$out/part$part.csv"; done
status=0
python3 score7.py $label "$out"/part?.csv.gz > "$out/results.txt" || status=$?
(cd "$out" && sha256sum machine.txt part?.csv.gz results.txt > SHA256SUMS)
cat "$out/results.txt"
exit "$status"
