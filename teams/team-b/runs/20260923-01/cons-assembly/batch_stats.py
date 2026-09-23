"""Hit statistics per campaign (float discovery data; no inference about s_17).
usage: python batch_stats.py OUT.json RUN_DIR...
U-hit = retained configuration whose SLP-polished side is within 1e-9 of U (polished_*.json records),
sub-4.7071 = start whose final side L_best < 4.70710 (results.jsonl)."""
import collections
import glob
import json
import sys
from pathlib import Path

U = 4.675530093604551


def main():
    out, dirs = sys.argv[1], sys.argv[2:]
    polished = []
    for f in glob.glob('pool/polished_B*.json'):
        polished += json.loads(Path(f).read_text(encoding='utf-8'))['records']
    rows_out = []
    for d in dirs:
        d = Path(d)
        s = json.loads((d / 'summary.json').read_text(encoding='utf-8'))
        rows = [json.loads(l) for l in (d / 'results.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
        n = len(rows)
        sub = [r['L_best'] for r in rows if r.get('L_best') is not None and r['L_best'] < 4.70710]
        key = d.as_posix().rstrip('/')
        pol = [r for r in polished if r['campaign_dir'].rstrip('/').endswith(key)]
        uh = sum(1 for r in pol if r['L_slp'] < U + 1e-9)
        vals = collections.Counter(round(r['L_slp'], 6) for r in pol)
        rows_out.append({'campaign_dir': key, 'mode': s.get('mode', 'compress'), 'family': s['family'], 'starts': n,
                         'wall_s': s['wall_s'], 'sub_4.7071_starts': len(sub),
                         'sub_4.7071_per_1000_starts': round(1000 * len(sub) / n, 2),
                         'sub_4.7071_per_cpu_minute': round(60 * len(sub) / s['wall_s'], 3),
                         'U_value_hits_among_retained_top12': uh,
                         'U_value_hits_all_starts': (sum(1 for x in sub if x < U + 1e-9) if s['options'].get('slpBelow') else 'n/a (no in-runner SLP in this run)'),
                         'distinct_final_values_below_4.70_rounded_1e-6': (dict(sorted(collections.Counter(str(round(x, 6)) for x in sub if x < 4.70).items()))
                                                                          if s['options'].get('slpBelow') else 'n/a'),
                         'polished_values_among_retained_top12': {str(k): v for k, v in sorted(vals.items())}})
    Path(out).write_text(json.dumps({'note': __doc__, 'rows': rows_out}, indent=1) + '\n', encoding='utf-8', newline='\n')
    for r in rows_out:
        print(r['campaign_dir'], r['mode'], r['starts'], r['sub_4.7071_starts'], r['sub_4.7071_per_1000_starts'], r['sub_4.7071_per_cpu_minute'], r['U_value_hits_among_retained_top12'], r['U_value_hits_all_starts'], r['distinct_final_values_below_4.70_rounded_1e-6'])


if __name__ == '__main__':
    main()
