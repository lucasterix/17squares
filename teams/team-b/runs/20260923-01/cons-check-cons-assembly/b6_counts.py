"""Recount B6 energy statistics directly from the producer's results.jsonl (read-only; float discovery data).
Usage: python b6_counts.py  -> out/b6_counts.json"""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
B6 = HERE.parent / 'cons-assembly' / 'runs' / 'B6'
out = {}
for run in ('subU-gridholes-s601', 'subU-diagband-s602', 'subU-uniform-s603'):
    rows = [json.loads(l) for l in (B6 / run / 'results.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
    E = sorted(r['E'] for r in rows)
    moves = sum(sum(st['moves'] for st in r.get('stages', [])) for r in rows)
    tries = sum(sum(v[0] for v in r.get('stats', {}).values()) for r in rows)
    out[run] = {'starts': len(rows), 'idx_contiguous': sorted(r['idx'] for r in rows) == list(range(len(rows))),
                'successes': sum(1 for r in rows if r.get('success')), 'min_E': E[0],
                'n_E_le_2.3e-6': sum(e <= 2.35e-6 for e in E), 'n_E_lt_2.5e-6': sum(e < 2.55e-6 for e in E),
                'n_E_lt_3e-6': sum(e < 3.05e-6 for e in E), 'stage_moves_total': moves, 'move_tries_total': tries,
                'max_minWall': max(r['minWall'] for r in rows), 'max_minPair': max(r['minPair'] for r in rows)}
with open(HERE / 'out' / 'b6_counts.json', 'w', encoding='utf-8', newline='\n') as fh:
    json.dump(out, fh, indent=1)
    fh.write('\n')
print(json.dumps(out, indent=1))
