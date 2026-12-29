#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-4}"
if [[ $# == 1 ]]; then
  python make_table.py "$1" | tee inference.txt
fi
echo "1cef1b7560356c182a325859a50587c1f0a6d220c0cb75e823a39e6d3f4150eb  table.txt" | sha256sum -c -
g++ -std=c++17 -O3 -ffp-contract=off -fopenmp -Wall -Wextra -pedantic sim.cpp -o sim
python - <<'PY' | tee run.txt
import time, subprocess, resource, os, platform, numpy, scipy, pandas
print(platform.python_version(),numpy.__version__,scipy.__version__,pandas.__version__,platform.machine(), flush=True)
print("OpenMP threads",os.environ["OMP_NUM_THREADS"],flush=True)
start=time.perf_counter()
subprocess.run(["./sim"],check=True)
r=resource.getrusage(resource.RUSAGE_CHILDREN)
print("Simulator elapsed seconds %.3f, user CPU seconds %.3f, Linux peak RSS KiB %d"%(time.perf_counter()-start,r.ru_utime,r.ru_maxrss))
PY
python score.py | tee output.txt
sha256sum raw.csv world.csv trace.csv paired.csv predictions.csv summary.csv table.txt | tee DATA.sha256
