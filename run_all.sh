#!/bin/bash
# Usage: run_all.sh <cp2k.psmp> <output folder> <MPI ranks> <cases at the same time>
# Runs every case of the list CASES (default inputs/cases.txt) in <output folder>/<case>. Cases marked "echo" only read the input and print it again (cp2k.psmp -e).
BIN=$1; OUT=$2; RANKS=$3; PARALLEL=$4
HERE=$(cd "$(dirname "$0")" && pwd)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 BIN OUT RANKS HERE
mkdir -p "$OUT"
one_case() {
  mkdir -p "$OUT/$1"; cp "$HERE/inputs/$1/"* "$OUT/$1/"; cd "$OUT/$1" || exit 1
  if [ "$2" = echo ]; then option=-e; else option=-i; fi
  nice -n 10 timeout 300 mpirun --bind-to none -n "$RANKS" "$BIN" $option run.inp > run.out 2> run.err
  echo "$1 exit $?" >> "$OUT/exit_codes.txt"
}
export -f one_case
xargs -r -P "$PARALLEL" -L 1 bash -c 'one_case "$0" "$1"' < "${CASES:-$HERE/inputs/cases.txt}"
echo ALL_CASES_DONE >> "$OUT/exit_codes.txt"
