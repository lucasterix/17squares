#!/bin/zsh
# shard const-0: derive D-images (c14x_symm.py swapxy auto) of finished si 3 source jobs
cd "$(dirname "$0")"
for src in pairs_03_0000-0001_{pp,pm,mp,mm} pairs_03_0000-000B_{pp,pm,mp,mm} pairs_03_0000-010B_{pp,pm,mp,mm} \
           pairs_03_0000-0B0B_{pp,pm} pairs_03_0101-0101_{pp,mp} pairs_03_0001-0100_pp pairs_03_010B-0B01_pp \
           pairs_03_0001-010B_{pp,pm,mp,mm}; do
  [ -f certs/$src.jsonl.gz ] || continue
  [ -f certs/$src.summary.json ] || grep -q "\"$src\"" certs/pairs_summary.json || continue
  out=$(/opt/homebrew/bin/python3 c14x_symm.py pairs $src swapxy auto 2>&1) && echo "$out" || echo "skip $src: ${out##*$'\n'}"
done
