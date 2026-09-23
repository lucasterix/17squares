"""Quick look at a campaign's sub-batches (floats, discovery only)."""
import json, sys
from pathlib import Path
c = Path(sys.argv[1]); top = int(sys.argv[2]) if len(sys.argv) > 2 else 6
for s in sorted(p for p in c.iterdir() if p.is_dir()):
    f = s / 'starts.jsonl'
    if not f.exists():
        continue
    rs = [json.loads(l) for l in open(f)]
    ok = [r for r in rs if r['ok']]
    Ls = sorted((round(r['L_best'], 10), r['start'], (r.get('class_info_slp') or r['class_info'])['wide_count_W'], (r.get('class_info_slp') or r['class_info'])['wide_count_M']) for r in ok)
    print(f'{s.name}: {len(rs)} starts, {len(ok)} feasible; best (L,start,wW,wM):', Ls[:top])
