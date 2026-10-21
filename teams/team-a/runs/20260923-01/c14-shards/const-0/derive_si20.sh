#!/bin/zsh
# shard const-0: derive images under D (swapxy), H (flip), DH of finished si 20 decoupled jobs
cd "$(dirname "$0")"
try() {  # src map
  local src=$1 m=$2
  [ -f certs/$src.jsonl.gz ] || return
  [ -f certs/$src.summary.json ] || [ -f symm_staged/$src.summary.json ] || grep -q "\"$src\"" certs/pairs_summary.json || return
  out=$(/opt/homebrew/bin/python3 c14x_symm.py pairs $src $m auto 2>&1) && echo "$out" || echo "skip $src $m: ${out##*$'\n'}"
}
# round 1: DH on (0102,BB) and D on (0101,BB)
for s in pp pm; do try pairs_20_0102-0B0B_$s swapxy+flip; try pairs_20_0101-0B0B_$s swapxy; done
# round 2: H on all (0102,BB), (0101,BB); D, H, DH on (010B,BB)
for s in pp pm mp mm; do
  try pairs_20_0102-0B0B_$s flip; try pairs_20_0101-0B0B_$s flip
  for m in swapxy flip swapxy+flip; do try pairs_20_010B-0B0B_$s $m; done
done
