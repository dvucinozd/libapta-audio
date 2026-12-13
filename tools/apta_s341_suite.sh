#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Run in WSL with the development Python environment active.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
ulimit -v 3145728
tools=$(cd "$(dirname "$0")" && pwd)
base=${1:?private rust-rewrite archive}
outputs=${2:?LIBAPTA outputs}
labels=${3:?spent DJ labels}
out=${4:?new private result directory}
umask 077
mkdir "$out"
python -m unittest discover -s "$tools/tests" -p 'test_apta_*py'
python "$tools/apta_s341.py" "$base" "$outputs" | tee "$out/replay.log"
python "$tools/apta_s341_audit.py" "$base" "$out/cases.json"
python "$tools/apta_s341_origin.py" "$base" > "$out/origin-all.log"
python "$tools/apta_s341_report.py" "$base" "$labels" "$out/cases.json" > "$out/report.txt"
tail -2 "$out/origin-all.log"
head -5 "$out/report.txt"
echo "S341 control and reference checks complete"
