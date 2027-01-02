#!/bin/sh
# SKN-DIVERSITY-007.  sh run7.sh check       builds and tests, development seeds only (a few seconds)
#                     sh run7.sh rehearse    the whole path of the real run on 256 development seeds
#                     sh run7.sh registered COMMIT    the real run. Needs the file APPROVAL and a clean checkout of COMMIT, which is on main
set -eu
cd "$(dirname "$0")"
refuse() { echo "refused: $1"; exit 4; }
if command -v sha256sum > /dev/null; then sha() { sha256sum "$@"; }; else sha() { shasum -a 256 "$@"; }; fi
mode=${1:-check}
case $mode in check|rehearse|registered) ;; *) echo "usage: sh run7.sh check | rehearse | registered COMMIT"; exit 2;; esac
sha -c SHA256SUMS > /dev/null || refuse "a file is not the one in SHA256SUMS"
if [ "$mode" = registered ]; then  # every condition is checked before anything is built
    [ -f APPROVAL ] || refuse "no file APPROVAL: Chad Holland has not approved this study"
    plan=$(sha SHA256SUMS | cut -d ' ' -f 1)
    grep -Eqx "SKN-DIVERSITY-007 $plan approved by Chad Holland on 20[0-9][0-9]-[01][0-9]-[0-3][0-9]" APPROVAL && [ "$(wc -l < APPROVAL | tr -d ' ')" = 1 ] || refuse "APPROVAL is not one line that names this exact plan, $plan"
    grep -Eqx '[0-9a-f]{64}  second7\.py' SHA256SUMS || refuse "the plan holds no second scorer, second7.py"
    [ -n "${2:-}" ] || refuse "name the commit"
    here=$(git rev-parse --verify -q HEAD) && want=$(git rev-parse --verify -q "$2^{commit}") && dirt=$(git status --porcelain -- .) || refuse "not a git checkout, or no commit $2"
    [ "$here" = "$want" ] && [ -z "$dirt" ] && git ls-files --error-unmatch APPROVAL SHA256SUMS > /dev/null 2>&1 || refuse "not a clean checkout of $2"
    git merge-base --is-ancestor HEAD refs/remotes/origin/main 2> /dev/null || refuse "$2 is not on main"
fi
CXX=${CXX:-g++}; flags="-O2 -std=c++17 -ffp-contract=off"; work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
$CXX $flags hand7.cpp -o "$work/hand7"; "$work/hand7"
$CXX $flags search7.cpp -o "$work/search7"
"$work/search7" 72600000 2 0 1 > "$work/known.csv"; cmp "$work/known.csv" known_rows.csv || refuse "this machine does not give the known rows"
echo "known rows: 390 of 390 the same on this machine"
[ "$mode" = check ] && exit 0
if [ "$mode" = rehearse ]; then out=rehearsal; first=72600000; count=256; flag=; label="--development 72600000 256"
else $CXX $flags -DREGISTERED_RUN search7.cpp -o "$work/search7"; out=registered; first=73400000; count=8192; flag=--registered; label=--registered; fi
[ ! -e "$out" ] || refuse "$out exists"
mkdir "$out"; { $CXX --version | head -1; uname -sm; python3 --version; git rev-parse HEAD 2> /dev/null || true; } > "$out/machine.txt"
pids=; for part in 0 1 2 3 4 5 6 7; do "$work/search7" $first $count $part 8 $flag > "$out/part$part.csv" & pids="$pids $!"; done
for pid in $pids; do wait "$pid" || { echo "a part failed: the run is INVALID and stays as it is"; exit 5; }; done
cat "$out"/part?.csv | sha | cut -d ' ' -f 1 > "$out/rows.sha256"  # the same on every machine that runs the study right
for part in 0 1 2 3 4 5 6 7; do gzip -9n "$out/part$part.csv" & done; wait
status=0
python3 score7.py $label "$out"/part?.csv.gz > "$out/results.txt" || status=$?
(cd "$out" && sha machine.txt part?.csv.gz results.txt rows.sha256 > SHA256SUMS)
cat "$out/results.txt"; echo "rows: $(cat "$out/rows.sha256")"
exit "$status"
