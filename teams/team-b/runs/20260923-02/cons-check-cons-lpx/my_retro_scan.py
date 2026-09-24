"""Independent retroactive near-U scan of the cons-lpx logs/outputs (checker-written; no producer code).

Scans every text file under the producer directory except code, __pycache__, the retention outputs
themselves (FROZEN/, NEAR_U/, controls/) and the exact candidate/cell files (exact records are scanned). For every line, every decimal
float literal x (a token with '.' or an exponent) is classified:
  apparent : x <  U_float (= 4.675530093604551)   and x >= 4.6
  near     : U_float <= x <= U_float + 1e-6
Values below 4.6 are ignored (no 17-square side below s_17 >= 147/32 = 4.59375 can be a real side).
Separately, JSON lines with a 'residuals' object having any value in (-1e-9, 0) are counted (residual band).
Output: my_retro_scan.json (per-file counts, list of (file,line,class,values)), compared with the
producer's FROZEN/retro_apparent.jsonl and NEAR_U/retro_near.jsonl.
Usage: python my_retro_scan.py
"""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

H = Path(__file__).resolve().parent
P = H.parents[1] / '20260923-01' / 'cons-lpx'
U_FLOAT = 4.675530093604551
TOK = re.compile(r'(?<![0-9/])-?[0-9]+\.[0-9]*(?:[eE][-+]?[0-9]+)?(?![0-9/])|(?<![0-9/.])-?[0-9]+[eE][-+]?[0-9]+')
SKIP_DIRS = {'FROZEN', 'NEAR_U', 'controls', '__pycache__'}
SKIP_EXT = {'.py', '.js', '.sh', '.pyc'}


def residual_band(o):
    hits = []
    def walk(v, key=''):
        if isinstance(v, dict):
            for k, w in v.items():
                if k == 'residuals' and isinstance(w, dict):
                    for kk, ww in w.items():
                        if isinstance(ww, (int, float)) and -1e-9 < ww < 0:
                            hits.append((kk, ww))
                else:
                    walk(w, k)
        elif isinstance(v, list):
            for w in v:
                walk(w, key)
    walk(o)
    return hits


def main():
    files = []
    for f in sorted(P.rglob('*')):
        if not f.is_file():
            continue
        rel = f.relative_to(P).as_posix()
        if rel.split('/')[0] in SKIP_DIRS or f.suffix in SKIP_EXT or rel in ('checkpoint.json', 'PINNED_HASHES.json'):
            continue
        if rel.endswith('.exact.json') or rel.endswith('.cell.json'):
            continue
        if rel.startswith('campaigns/') or rel.startswith('analysis/') or rel.startswith('configs/') or rel.startswith('inputs/'):
            continue
        files.append((rel, f))
    per_file = {}
    hits = []
    resid = Counter()
    for rel, f in files:
        try:
            text = f.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            continue
        c = Counter()
        for ln, line in enumerate(text.splitlines(), 1):
            vals = []
            for m in TOK.finditer(line):
                try:
                    x = float(m.group(0))
                except ValueError:
                    continue
                if 4.6 <= x < U_FLOAT:
                    vals.append(('apparent', m.group(0)))
                elif U_FLOAT <= x <= U_FLOAT + 1e-6:
                    vals.append(('near', m.group(0)))
            if vals:
                cls = 'apparent' if any(v[0] == 'apparent' for v in vals) else 'near'
                c[cls] += 1
                hits.append({'file': rel, 'line': ln, 'class': cls, 'values': sorted({v[1] for v in vals})})
            if line.startswith('{') and '"residuals"' in line:
                try:
                    o = json.loads(line)
                except ValueError:
                    continue
                if residual_band(o):
                    resid[rel] += 1
        if c:
            per_file[rel] = dict(c)
    # compare with producer retention files
    prod = {}
    for pf, cls in (('FROZEN/retro_apparent.jsonl', 'apparent'), ('NEAR_U/retro_near.jsonl', 'near')):
        for ln in open(P / pf, encoding='utf-8'):
            r = json.loads(ln)
            prod[(r['file'], r['line'])] = r['class']
    mine = {(h['file'], h['line']): h['class'] for h in hits}
    only_mine = sorted(k for k in mine if k not in prod)
    only_prod = sorted(k for k in prod if k not in mine)
    class_diff = sorted(k for k in mine if k in prod and mine[k] != prod[k])
    vals_all = sorted({float(v) for h in hits for v in h['values']})
    out = {'U_float': U_FLOAT, 'n_files_scanned': len(files), 'files_scanned': [r for r, _ in files],
           'n_lines_apparent': sum(1 for h in hits if h['class'] == 'apparent'),
           'n_lines_near': sum(1 for h in hits if h['class'] == 'near'),
           'per_file': per_file, 'residual_band_lines_per_file': dict(resid),
           'residual_band_lines_total': sum(resid.values()),
           'min_value': vals_all[0] if vals_all else None, 'max_value': vals_all[-1] if vals_all else None,
           'only_in_checker_scan': only_mine, 'only_in_producer_retention': only_prod,
           'class_differences': class_diff, 'hits': hits}
    json.dump(out, open(H / 'my_retro_scan.json', 'w', encoding='utf-8', newline='\n'), indent=0)
    print(json.dumps({k: v for k, v in out.items() if k not in ('hits', 'files_scanned')}, indent=1)[:8000])


if __name__ == '__main__':
    main()
