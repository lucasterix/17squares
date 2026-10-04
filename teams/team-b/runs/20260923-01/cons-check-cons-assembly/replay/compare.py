"""Compare replayed results.jsonl rows with the producer's originals (all fields except wall-clock 'ms').
Usage: python replay/compare.py  -> out/replay_compare.json"""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
P = HERE.parents[1] / 'cons-assembly' / 'runs'
CASES = [('out-s603-1451', P / 'B6' / 'subU-uniform-s603' / 'results.jsonl', 1451),
         ('out-s101-205', P / 'B1' / 'wallcluster-s101' / 'results.jsonl', 205),
         ('out-s503-18', P / 'B5' / 'energy-twoclusters-s503' / 'results.jsonl', 18)]
res = {}
for d, orig, idx in CASES:
    rep = [json.loads(l) for l in (HERE / d / 'results.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
    org = [json.loads(l) for l in orig.read_text(encoding='utf-8').splitlines() if l.strip() and json.loads(l)['idx'] == idx]
    a, b = dict(rep[0]), dict(org[0])
    a.pop('ms', None); b.pop('ms', None)
    diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    res[d] = {'identical_except_ms': not diff, 'differing_keys': diff,
              'key_values': {k: a.get(k) for k in ('L_best', 'E', 'minWall', 'minPair', 'evals', 'success') if k in a}}
with open(HERE.parent / 'out' / 'replay_compare.json', 'w', encoding='utf-8', newline='\n') as fh:
    json.dump(res, fh, indent=1)
    fh.write('\n')
print(json.dumps(res, indent=1))
