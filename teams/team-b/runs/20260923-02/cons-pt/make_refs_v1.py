"""Collect known structure families (float data, discovery only) for the basin penalty of cons-pt.
Sources (read-only; paths relative to the repository root, bytes hashed):
  cons-free  pool/pool_all.json   : every cluster config (30)
  cons-assembly pool/pool_final.json : every candidate config (21)
  cons-sym   pool/pool.json       : every entry config (136)
  E1  archive/legacy_workspace/candidate_data.json (60-digit data rounded to float)
Output refs/refs_raw_v1.json (not deduplicated; dedupe_refs_v1.js deduplicates)."""
import json, hashlib, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', '..'))
def rel(p): return os.path.join(ROOT, p)
def sha(p): return hashlib.sha256(open(rel(p), 'rb').read()).hexdigest()
out = {"generator": "make_refs_v1.py", "note": "float data for discovery-only basin penalty; not certificates", "sources": {}, "refs": []}
def add(tag, L, sq):
    out["refs"].append({"id": tag, "L": float(L), "squares": [[float(s['x']), float(s['y']), float(s['theta'])] for s in sq]})
p = 'teams/team-b/runs/20260923-01/cons-free/pool/pool_all.json'; out["sources"][p] = sha(p)
d = json.load(open(rel(p)))
for c in d['clusters']:
    add('free-c%02d-%s' % (c['cluster'], c.get('structure_family', '?')), c['config']['L'], c['config']['squares'])
p = 'teams/team-b/runs/20260923-01/cons-assembly/pool/pool_final.json'; out["sources"][p] = sha(p)
d = json.load(open(rel(p)))
for c in d['candidates']:
    add('asm-' + c['id'], c['config']['L'], c['config']['squares'])
p = 'teams/team-b/runs/20260923-01/cons-sym/pool/pool.json'; out["sources"][p] = sha(p)
d = json.load(open(rel(p)))
for e in d['entries']:
    add('sym-' + e['id'], e['config']['L'], e['config']['squares'])
p = 'archive/legacy_workspace/candidate_data.json'; out["sources"][p] = sha(p)
d = json.load(open(rel(p)))
add('E1', d['L'], d['squares'])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'refs', 'refs_raw_v1.json'), 'w', encoding='utf-8', newline='\n'), indent=0)
print(len(out['refs']), 'refs;', out['sources'])
