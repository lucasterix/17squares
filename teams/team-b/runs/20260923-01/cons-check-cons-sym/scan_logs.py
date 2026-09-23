"""FREEZE-rule and log-integrity scan of cons-sym runs (float data = discovery only).

- verifies each runs/**/results.jsonl.gz decompresses to the sha256/bytes/lines
  recorded in runs/packed_logs_manifest.json;
- collects the minimum of every numeric L-like field (Lf, Lpen, L_jam, deep.*)
  per batch from the per-start logs and from top.json, and counts values < U;
- compares with summary.json per-family/per-cell best_L and campaign best_numerical_side.
python scan_logs.py -> out/scan_logs.json
"""
import glob
import gzip
import hashlib
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROD = HERE.parent / 'cons-sym'
U = 4.6755300936045509516  # float approximation, discovery only (exact U checked elsewhere)
BATCHES = ['B1-sym', 'B1b-sym', 'B2-release', 'B3-mc', 'B4-mc-deep', 'B5-release-deep', 'B6-mc-relocate']


def walk_L(obj, key='', out=None):
    """Yield (key, value) for numeric fields whose name starts with L (Lf, Lpen, L, L_jam...)."""
    if out is None:
        out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ('config', 'params', 'squares'):
                if k == 'config' and isinstance(v, dict) and 'L' in v:
                    out.append(('config.L', float(v['L'])))
                continue
            walk_L(v, key + '.' + k if key else k, out)
    elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
        leaf = key.split('.')[-1]
        if leaf.startswith('L') and 'start' not in leaf and leaf not in ('L_init',):
            out.append((key, float(obj)))
    elif isinstance(obj, str):
        leaf = key.split('.')[-1]
        if leaf in ('L', 'Lf') :
            try:
                out.append((key, float(obj)))
            except ValueError:
                pass
    return out


def main():
    man = json.loads((PROD / 'runs/packed_logs_manifest.json').read_text(encoding='utf-8'))
    res = {'manifest': [], 'batches': {}}
    for e in man['files']:
        gz = PROD / (e['file'] + '.gz')
        h = hashlib.sha256()
        n = 0
        lines = 0
        with gzip.open(gz, 'rb') as f:
            while True:
                b = f.read(1 << 20)
                if not b:
                    break
                h.update(b)
                n += len(b)
                lines += b.count(b'\n')
        res['manifest'].append({'file': e['file'], 'sha_ok': h.hexdigest() == e['sha256'],
                                'bytes_ok': n == e['bytes'], 'lines_ok': lines == e['lines']})
    for b in BATCHES:
        rec = {'log_min': None, 'log_min_field': None, 'log_below_U': 0, 'log_records': 0,
               'top_min': None, 'top_below_U': 0, 'summary_min': None}
        for p in sorted(glob.glob(str(PROD / 'runs' / b / 'p*'))):
            if not os.path.isdir(p):
                continue
            with gzip.open(os.path.join(p, 'results.jsonl.gz'), 'rt', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    r = json.loads(line)
                    rec['log_records'] += 1
                    for k, v in walk_L(r):
                        if k in ('Lpen', 'L_jam') or k.endswith('.Lpen'):
                            continue  # penalty objective / jammed L are not packings
                        if v < U:
                            rec['log_below_U'] += 1
                            rec.setdefault('below_U_examples', []).append([k, v, r.get('rec'), os.path.basename(p)])
                        if rec['log_min'] is None or v < rec['log_min']:
                            rec['log_min'], rec['log_min_field'] = v, [k, os.path.basename(p)]
            t = json.loads(Path(p, 'top.json').read_text(encoding='utf-8'))
            for lst, arr in t.items():
                for e in arr:
                    for k, v in walk_L(e):
                        if k in ('Lpen',):
                            continue
                        if v < U:
                            rec['top_below_U'] += 1
                        if rec['top_min'] is None or v < rec['top_min']:
                            rec['top_min'] = v
            s = json.loads(Path(p, 'summary.json').read_text(encoding='utf-8'))
            fam = s.get('per_family') or s.get('per_cell') or s.get('per_source') or {}
            for k, v in fam.items():
                bl = v.get('best_L', v.get('best_release_L'))
                if bl is not None and (rec['summary_min'] is None or bl < rec['summary_min']):
                    rec['summary_min'] = bl
            if 'best_L' in s and s['best_L'] is not None:
                bl = s['best_L']
                if rec['summary_min'] is None or bl < rec['summary_min']:
                    rec['summary_min'] = bl
        c = json.loads((PROD / 'campaigns' / (b + '.json')).read_text(encoding='utf-8'))
        rec['campaign_best'] = c['best_numerical_side']
        if 'below_U_examples' in rec:
            rec['below_U_examples'] = rec['below_U_examples'][:10]
        res['batches'][b] = rec
    with open(HERE / 'out/scan_logs.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
