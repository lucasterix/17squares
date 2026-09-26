import json, glob, os
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tot = {}
for f in glob.glob(os.path.join(G, 'results', 'instr_n*.json')):
    tot['instr'] = tot.get('instr', 0) + json.load(open(f))['cpu_s']
for f in glob.glob(os.path.join(G, 'results', 'real_*_n*.json')):
    r = json.load(open(f))
    tot['real'] = tot.get('real', 0) + r['cpu_s'] + r.get('negative_control', {}).get('cpu_s', 0)
for f in glob.glob(os.path.join(G, 'results', 'est17_*.json')):
    r = json.load(open(f))
    tot['est17'] = tot.get('est17', 0) + sum(x['cpu_s'] for x in r['repeats'])
for f in glob.glob(os.path.join(G, 'results', 'ctrl_extra_*.json')):
    tot['ctrl_extra'] = tot.get('ctrl_extra', 0) + sum(d['cpu'] for d in json.load(open(f))['runs'])
for f in glob.glob(os.path.join(G, 'tables', '*.npz')):
    import numpy as np
    tot['tables'] = tot.get('tables', 0) + json.loads(str(np.load(f)['meta']))['cpu_s']
tot['smoke_tests_checkers_estimate'] = 900.0   # interactive smoke tests, unit tests, check_f/check_pcs (upper estimate)
s = sum(tot.values())
print({k: round(v / 3600, 3) for k, v in tot.items()}, 'total CPU-h %.2f' % (s / 3600))
json.dump(dict(parts_s=tot, total_cpu_h=s / 3600), open(os.path.join(G, 'results', 'cpu_account.json'), 'w'), indent=1)
