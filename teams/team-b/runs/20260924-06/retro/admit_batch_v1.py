"""retro exact admission batch, version admit_batch_v1 (implements prereg.json 'exact_admission' for one instance).

usage (from retro/): python admit_batch_v1.py n28 [--cpu-limit-s S]
Collects (1) every retained record runs/<inst>/<family>/retained/{FROZEN,NEAR}/*.json and (2) the best record per family
and overall from runs/<inst>/<family>/starts.jsonl (copied verbatim, as one JSON object, to exact/<inst>/inputs/), sorts
them by increasing float side, and decides each with exact_admit_n_v2.decide (own exact check + versioned verifier)
against the preregistered reference, with the REDISCOVERY float flag. Stops admitting when the elapsed wall time of
this call (an upper bound of its CPU, single process plus sequential verifier subprocesses) reaches --cpu-limit-s;
undecided records are listed. Output: exact/<inst>/*_decision.json and exact/<inst>/INDEX.json.
"""
import glob, hashlib, importlib.util, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('ea2', os.path.join(HERE, 'exact_admit_n_v2.py'))
ea = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ea)


def main():
    inst = sys.argv[1]
    lim = float(sys.argv[sys.argv.index('--cpu-limit-s') + 1]) if '--cpu-limit-s' in sys.argv else 1e9
    pre = json.load(open(os.path.join(HERE, 'prereg.json'), encoding='utf-8'))
    I = pre['instances'][inst]
    n = I['n']
    if inst == 'n28':
        ref, redisc = 'q2:3,2', 5.82444461667405 + 1e-6
    else:
        ref, redisc = 'rat:593434180499654/100000000000000', 5.93383346267692 + 1e-6
    base = os.path.join(HERE, 'runs', inst)
    out = os.path.join(HERE, 'exact', inst)
    inp = os.path.join(out, 'inputs')
    os.makedirs(inp, exist_ok=True)
    items = []
    for f in sorted(glob.glob(os.path.join(base, '*', 'retained', '*', '*.json'))):
        d = json.load(open(f))
        items.append((d['L_float'], f, 'retained:' + d['retention_class']))
    side = lambda r: r['L_slp'] if r.get('L_slp') is not None else r['L_repaired']
    allbest = None
    for fam in I['families']:
        recs = [json.loads(l) for l in open(os.path.join(base, fam['family'], 'starts.jsonl'), encoding='utf-8')]
        recs = [r for r in recs if r['ok']]
        b = min(recs, key=side)
        p = os.path.join(inp, f"best_{fam['family']}_s{b['seed']}_k{b['start']}.json")
        with open(p, 'w', encoding='utf-8', newline='\n') as fh:
            json.dump(b, fh, indent=1)
        items.append((side(b), p, 'best_' + fam['family']))
        if allbest is None or side(b) < allbest[0]:
            allbest = (side(b), p)
    items.sort(key=lambda t: t[0])
    t0 = time.time()
    decided, undecided = [], []
    for L, f, why in items:
        if time.time() - t0 >= lim:
            undecided.append({'file': os.path.relpath(f, HERE).replace(os.sep, '/'), 'float_L': L, 'why': why})
            continue
        r = ea.decide(f, out, n, ref, 'auto', redisc)
        decided.append({'file': r['source'], 'why': why, 'stage': r['stage'], 'float_L': r['float_L'], 'raw_feasible': r['raw']['own_feasible'], 'raw_cmp': r['raw']['own_cmp'],
                        'raw_verifier': r['raw']['verifier']['geometry'], 'dilated_feasible': r.get('dilated', {}).get('own_feasible'),
                        'dilated_cmp': r.get('dilated', {}).get('own_cmp'), 'dilated_verifier': r.get('dilated', {}).get('verifier', {}).get('geometry'),
                        'exact_feasible_L': r['exact_feasible_L'], 'exact_feasible_L_float': r['exact_feasible_L_float'],
                        'HIT': r['HIT'], 'REDISCOVERY': bool(r['HIT'] and r.get('rediscovery_float_flag')), 'rediscovery_float_flag': r.get('rediscovery_float_flag'),
                        'own_and_verifier_agree': r['own_and_verifier_agree']})
    idx = {'tool': 'admit_batch_v1.py', 'instance': inst, 'reference': ref, 'rediscovery_threshold_float': redisc, 'n_items': len(items), 'n_decided': len(decided),
           'n_undecided': len(undecided), 'n_HIT': sum(d['HIT'] for d in decided), 'n_REDISCOVERY': sum(d['REDISCOVERY'] for d in decided),
           'all_agree': all(d['own_and_verifier_agree'] for d in decided), 'best_overall_input': os.path.relpath(allbest[1], HERE).replace(os.sep, '/'),
           'wall_seconds': time.time() - t0, 'decided': decided, 'undecided': undecided}
    with open(os.path.join(out, 'INDEX.json'), 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(idx, fh, indent=1)
    print(json.dumps({k: idx[k] for k in ('n_items', 'n_decided', 'n_undecided', 'n_HIT', 'n_REDISCOVERY', 'all_agree', 'wall_seconds')}))


if __name__ == '__main__':
    main()
