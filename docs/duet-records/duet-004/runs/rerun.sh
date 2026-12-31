#!/bin/bash
# reruns every study from its published seeds in a copy; compares raw files with the archived ones
cd /root/scratch/skn; mkdir -p log; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
one(){ d=$1; cd /root/scratch/skn; rm -rf new/$d; mkdir -p new; cp -r $d new/$d; mkdir -p new/diversity-001; cp -n diversity-001/{sim.cpp,table.txt} new/diversity-001/ 2>/dev/null; cd new/$d; s=$(date +%s)
case $d in
 diversity-001) gzip -dc raw.csv.gz > old.csv; g++ -std=c++17 -O3 -ffp-contract=off -fopenmp sim.cpp -o sim && ./sim > out.txt; cmp raw.csv old.csv && echo "$d raw same"; for f in trace world; do cmp $f.csv ../../$d/$f.csv && echo "$d $f same"; done; python3 audit.py > a.txt 2>&1; echo "audit exit $?"; tail -3 a.txt;;
 diversity-00[3-6]) mkdir o; mv raw*.csv o/; python3 run.py > run.log 2>&1; echo "$d run exit $?"; for f in o/*; do cmp $f $(basename $f) && echo "$d $(basename $f) same"; done; [ -f score.py ] && { python3 score.py > r.txt; cmp r.txt results.txt && echo "$d results same"; } || { cmp run.log results.txt && echo "$d results same"; };;
 eight-searchers) python3 search.py > r.txt; echo "$d exit $?"; cat r.txt;;
 hub-relay) mkdir c; cd c; python3 ../relay.py > results.txt; cmp raw.csv ../raw.csv && cmp results.txt ../results.txt && echo "$d same";;
 neural-00[24]) mkdir c; cd c; python3 ../run.py > results.txt; echo "$d exit $?"; [ -f ../raw.csv ] && { cmp raw.csv ../raw.csv && echo "$d raw same"; }; diff results.txt ../results.txt && echo "$d results same";;
esac; echo "$d $(( $(date +%s)-s ))s"; }
export -f one
printf '%s\n' diversity-005 diversity-006 diversity-003 diversity-004 diversity-001 neural-002 neural-004 hub-relay eight-searchers | xargs -P 4 -I{} bash -c 'one {} > log/{}.log 2>&1'
echo done > log/ALL
