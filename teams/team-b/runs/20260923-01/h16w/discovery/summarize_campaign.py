"""DISCOVERY ONLY: summarise the float falsifier records campaign/*.json into campaign/CAMPAIGNS.json.
usage (from the h16w directory): python discovery/summarize_campaign.py"""
import glob
import json
import os

V = 11689 / 2500
rows = []
tot = 0.0
starts = 0
for f in sorted(glob.glob(os.path.join('campaign', '*.json'))):
    if f.endswith('CAMPAIGNS.json'):
        continue
    d = json.load(open(f, encoding='utf-8'))
    tot += d['wall_seconds']
    starts += d['starts_done']
    b = d.get('best', {})
    rows.append({'file': os.path.basename(f), 'w1': d['w1'], 'family': d['family'], 'seed': d['seed'],
                 'starts_done': d['starts_done'], 'hops_per_start': d['hops_per_start'],
                 'seconds': d['wall_seconds'], 'stop': d['stop'], 'best_L': d.get('best_L'),
                 'best_below_V': d.get('best_below_V'), 'best_Z_width': b.get('Z_width'),
                 'best_residuals': b.get('residuals')})
    print('%-26s w1=%-6s starts=%3d best_L=%.7f below_V=%s Z_width=%.5f' % (
        os.path.basename(f), d['w1'], d['starts_done'], d['best_L'], d['best_below_V'], b.get('Z_width', 0)))
summary = {'note': 'DISCOVERY ONLY (floats). A failed search proves nothing and excludes nothing.',
           'tool': 'discovery/h16w_search.js (15 narrow + free Z + disk)', 'records': rows,
           'total_seconds': tot, 'total_starts': starts,
           'global_best_L': min(r['best_L'] for r in rows), 'any_below_V': any(r['best_below_V'] for r in rows)}
with open(os.path.join('campaign', 'CAMPAIGNS.json'), 'w', encoding='utf-8', newline='\n') as fh:
    fh.write(json.dumps(summary, indent=1) + '\n')
print('total seconds %.1f, starts %d, global best L %.9f, any below V: %s' % (
    tot, starts, summary['global_best_L'], summary['any_below_V']))
