"""Retained numeric originals vs the configurations fed to the exact reconstructions. Run: python cfg_check.py"""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
OBJ = (HERE / '..' / '..' / '20260923-01' / 'cons-class').resolve()
idx = json.loads((OBJ / 'exact/retained/INDEX.json').read_text(encoding='utf-8'))
rows = []
for e in idx['entries']:
    ret = json.loads((OBJ / e['retained_file']).read_text(encoding='utf-8'))
    cand = OBJ / e['exact_candidate']
    meta = json.loads(cand.with_name(cand.name[:-5] + '.meta.json').read_text(encoding='utf-8'))
    cfg = json.loads((OBJ / meta['source']).read_text(encoding='utf-8'))
    if 'retro' in e['retained_file']:
        orig = ret['numeric_original'].get('config_slp') or ret['numeric_original'].get('config')
    else:
        orig = ret['config']
    c2 = cfg.get('config_slp') or cfg.get('config') or cfg
    same = (orig['L'] == c2['L'] and [ (s['x'], s['y'], s['theta']) for s in orig['squares']] ==
            [(s['x'], s['y'], s['theta']) for s in c2['squares']])
    rows.append({'retained': e['retained_file'], 'cfg': meta['source'], 'same_config': same,
                 'meta_L_decimal_input': meta['L_decimal_input'], 'orig_L': orig['L']})
print(len(rows), 'all same', all(r['same_config'] for r in rows))
for r in rows:
    if not r['same_config']: print(r)
with open(HERE / 'logs' / 'cfg_check.json', 'w', encoding='utf-8', newline='\n') as f:
    json.dump(rows, f, indent=1)
