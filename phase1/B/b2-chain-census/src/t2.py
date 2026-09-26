import json, time, sys
from run_census import *
items = load_items(4.75)
ids = sys.argv[1:]
for it in items:
    if it['id'] not in ids: continue
    r = process(it)
    tr = r['stress']['trans']; fu = r['stress']['full']
    print('=====', r['id'], '%.9f'%r['L'], 'types', r['types'], 'rows', r['n_rows'], 'vv', r['n_vv_rows'], 'minsep %.2e'%r['min_sep'], 'time %.1f'%r['time'])
    print(' straight: slack %.3e phi %.4f seq %s'%(r['straight']['slack'], r['straight']['phi'], ' '.join(r['straight']['seq'])))
    print(' trans npos', tr.get('n_pos'), 'stressed', len(tr.get('stressed',[])), 'enum', tr.get('enum_status'), 'nmin', len(tr.get('minimal',[])))
    for m in tr.get('minimal', [])[:10]:
        print('    T', m['size'], m['kind'], m['S'], 'dirs', m['dirs'], 'turn', m['turning'])
    print(' full stressed', len(fu.get('stressed',[])), 'enum', fu.get('enum_status'), [ (m['size']) for m in fu.get('minimal', [])])
    for pd in r.get('pocket_decomp', []):
        print(' POCKET C', pd['C'], pd['C_kind'], 'alpha %.4f'%pd.get('alpha',-1), 'pocket_only', pd.get('pocket_only'), 'Renum', pd.get('R_enum'))
        for m in pd.get('R_minimal', [])[:6]:
            print('      R', m['size'], m['kind'], m['S'], 'dirs', m['dirs'], 'turn', m['turning'])
