"""NUMERISCH: fremde, global gültige Ladungen auf eigene Profile übertragen.

Schritt 16 ist nur ein optimistischer Suchfilter. Nur stride=1 liefert den
vollständigen Float-Test; auch dieser ersetzt keinen exakten Prüfer.
Alle Ausgaben und Caches liegen im eigenen Arbeitsordner.
"""
import argparse, hashlib, json, math, os, pickle, sys, time
from pathlib import Path
import numpy as np

S = Path(os.environ['S'])
sys.path[:0] = [str(S / 'tools'), str(S / 'code')]
import tbnb, sysbuild

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--state', required=True)
    ap.add_argument('--tag', required=True)
    ap.add_argument('--indices', default='6,32,51,52,53')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--budget', type=float, default=1800)
    ap.add_argument('--census',default='data/focus_open_nodes_census.json')
    args = ap.parse_args()
    start, cpu = time.monotonic(), time.process_time()
    state = Path(args.state)
    st = pickle.loads(state.read_bytes())
    census_path = S / args.census
    census = json.loads(census_path.read_text())
    indices = list(range(len(census))) if args.all else [int(x) for x in args.indices.split(',')]
    # The five pilot profiles are evaluated first in an all-profile run.
    if args.all:
        indices = list(dict.fromkeys([6,32,51,52,53] + indices))
    tbnb.init_worker(str(S / 'data/reuse_sources'))
    system, _, _ = sysbuild.build_system(tbnb.G['S'], list(st['cg_orbits']) + list(st.get('new_points', [])), st.get('rules', []))
    class SW: pass
    sw = SW(); sw.S = system; sw.L = tbnb.LF
    w = np.asarray(st['vertex']['w'], float)
    assert len(w) == system.ncol if hasattr(system, 'ncol') else len(w) == len(system.orbits)
    assert np.min(w) >= -1e-8
    W = {i: float(v) for i,v in enumerate(w) if v > 0}
    budget = float(np.dot(system.cost, np.maximum(w, 0)))
    cache_path = S / ('data/' + args.tag + '_mincache.json')
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    report_path = S / ('data/' + args.tag + '_screen.json')
    report = dict(type='fixed_weight_transfer_numerical_screen_v1', evidence='NUMERISCH', state=str(state), state_sha256=sha(state), census_sha256=sha(census_path), width=st['width'], budget=budget, records=[], complete=False)
    def save():
        report.update(cpu_seconds=time.process_time()-cpu, elapsed_seconds=time.monotonic()-start)
        for path,data in [(report_path,report),(cache_path,cache)]:
            tmp=path.with_name(path.stem+'_writing.json')
            tmp.write_text(json.dumps(data,indent=2));tmp.replace(path)
    def minima(classes, stride):
        keys = [tbnb.ckey(c) + ':' + str(stride) for c in classes]
        missing = list(dict.fromkeys(k for k in keys if k not in cache))
        if missing:
            lookup = {k: c for k,c in zip(keys, classes)}
            fcs = [tbnb.fclass(lookup[k], st['width']) for k in missing]
            values = tbnb.class_mins_tied_grouped(fcs, W, stride, sw=sw)
            for k,v in zip(missing, values):
                cache[k] = float(v)
        return [cache[k] for k in keys]
    for index in indices:
        if time.process_time()-cpu > args.budget:
            report['stop_reason']='cpu_budget'; break
        d = census[index]; classes = d['classes']
        gam16 = minima(classes, 16)
        value16 = sum(c['n'] * g for c,g in zip(classes, gam16)) - budget
        row = dict(index=index, family=d['family'], id=d['id'], sampled_surplus=value16, sampled_gamma=gam16, full_test=False, excluded_numerically=False)
        if value16 > 1e-5:
            gam = minima(classes, 1)
            surplus = sum(c['n'] * g for c,g in zip(classes, gam)) - budget
            row.update(full_test=True, gamma=gam, surplus=float(surplus), excluded_numerically=bool(surplus > 1e-5))
        report['records'].append(row)
        save()
        print(json.dumps(dict(index=index, sampled=value16, surplus=row.get('surplus'), excluded=row['excluded_numerically'], cpu=report['cpu_seconds'])), flush=True)
    else:
        report['complete']=True
    save()

if __name__ == '__main__':
    main()
