"""cf_ledger.py -- recompute per-stratum bookkeeping from raw starts.jsonl and compare with ledger_v1.json;
check that each stratum's best record has an exact decision (INDEX_novel_best) and that the exact L of that
decision matches the float best.  usage: python cf_ledger.py > logs/ledger_compare.json
"""
import glob, json, os, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.normpath(os.path.join(HERE, '..', 'cons-frame'))
UF = 4.675530093604551
src = {'CAL1/S_E1': ['calibration/S_E1_p1', 'calibration/S_E1_p2'], 'CAL1/S_L2': ['calibration/S_L2_p2', 'calibration/S_L2_p3']}
for k in range(1, 8):
    src['CENSUS1/K%d' % k] = ['census1/K%d' % k]
led = {s['id']: s for s in json.load(open(os.path.join(OBJ, 'ledger_v1.json')))['strata']}
decs = []
for f in glob.glob(os.path.join(OBJ, 'exact', '*', '*_decision.json')):
    D = json.load(open(f)); D['_file'] = os.path.relpath(f, OBJ).replace(os.sep, '/'); decs.append(D)
out = {}
for sid, dirs in src.items():
    recs = []
    for d in dirs:
        recs += [json.loads(l) for l in open(os.path.join(OBJ, d, 'starts.jsonl')) if l.strip()]
    side = lambda r: (r['L_slp'] if r.get('L_slp') is not None else r.get('L_repaired')) if r.get('ok') else None
    sides = [(side(r), r['start']) for r in recs if side(r) is not None]
    best = min(sides)
    mine = {'n': len(recs), 'ok': sum(1 for r in recs if r.get('ok')), 'evals': sum(r['evals'] for r in recs),
            'fe_overhead': sum(r.get('fe_overhead', 0) for r in recs), 'slp_calls': sum(r.get('slp_calls', 0) for r in recs),
            'cpu_ms': sum(r['ms'] for r in recs), 'below_4p70': sum(1 for s, _ in sides if s < 4.70),
            'below_U_float': sum(1 for s, _ in sides if s < UF), 'best_L': best[0],
            'best_starts': sorted(k for s, k in sides if s == best[0])}
    L = led.get(sid, {})
    cmpk = {k: (mine[k] == L.get(k)) for k in ('n', 'ok', 'evals', 'fe_overhead', 'slp_calls', 'cpu_ms', 'below_4p70', 'below_U_float')}
    cmpk['best_L'] = L.get('best', {}).get('L') == best[0]
    cmpk['best_start_in_ties'] = L.get('best', {}).get('start') in mine['best_starts']
    # exact decision for the best value
    seed = recs[0]['seed']
    stratum_tag = recs[0]['stratum'].replace(',', '').replace('/', '')
    hits = [D for D in decs if D.get('float_L') == best[0] and ('_%s_' % stratum_tag) in D['source'] and ('_%d_' % seed) in D['source']]
    mine['exact_decisions_for_best'] = [{'decision': D['_file'], 'raw_L': D['raw']['L'] if D.get('raw') else None,
                                         'dil_L': D['dilated']['L'] if D.get('dilated') else None,
                                         'exact_improvement': D.get('exact_improvement')} for D in hits][:3]
    cmpk['best_admitted'] = bool(hits)
    out[sid] = {'mine': mine, 'match': cmpk}
json.dump(out, sys.stdout, indent=1); sys.stdout.write('\n')
