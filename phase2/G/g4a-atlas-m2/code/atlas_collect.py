"""Collect every FLOAT configuration with L <= U + 0.0205 from the read-only data sources, analyse and dedupe.
Output: data/atlas_configs.jsonl (one line per distinct (level, type key)), runs/atlas_collect.log
All numbers FLOAT.
"""
import sys, json, math, time, glob, os
sys.dont_write_bytecode = True
import numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2/code')
from atlaslib import *

WS = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
ME = WS + '/phase2/G/g4a-atlas-m2'
LMAX = U + 0.0205
n = 17


def src_basins():
    for k, b in enumerate(json.load(open(ME + '/data/basins_all.json'))):
        yield 'basins_all', 'BA%03d' % k, b['L'], np.array(b['sq'], float)


def src_catalogue():
    for k, line in enumerate(open(ME + '/data/catalogue_snapshot.jsonl')):
        d = json.loads(line)
        X = np.array(d['X'], float)
        P = np.stack([X[:n], X[n:2 * n], X[2 * n:3 * n]], 1)
        yield 'C_catalogue:' + d.get('source', d.get('worker', '')), 'C%03d' % k, d['L'], P


def src_b4():
    for f in ('local_w0', 'chainbreak_w0', 'push_w0', 'wide_w0'):
        for k, line in enumerate(open(WS + '/phase1/B/b4-forcing/runs/%s.jsonl' % f)):
            d = json.loads(line)
            if 'P' not in d or d.get('L') is None:
                continue
            yield 'B4:' + f, '%s_%d' % (f, k), d['L'], np.array(d['P'], float)


def src_archcheck():
    for w in ('w0', 'w1'):
        for k, line in enumerate(open(WS + '/phase1/B/b2-chain-census/out/archcheck_%s.jsonl' % w)):
            d = json.loads(line)
            if 'sq' not in d or not d.get('kkt'):
                continue
            yield 'B2:archcheck', 'arch%s_%d' % (w, k), d['L'], np.array(d['sq'], float)


def src_extra():
    for k, line in enumerate(open(WS + '/phase1/B/b2-chain-census/out/census_extra.jsonl')):
        d = json.loads(line)
        P = d.get('sq') or d.get('P')
        if P is None:
            continue
        yield 'B2:extra', d.get('id', 'extra%d' % k), d['L'], np.array(P, float)


def main():
    t0 = time.process_time()
    seen = {}
    raw = 0
    kept = []
    for gen in (src_basins, src_catalogue, src_b4, src_archcheck, src_extra):
        try:
            it = list(gen())
        except Exception as ex:
            print('source failed', gen.__name__, ex, flush=True)
            continue
        for (src, cid, L, P) in it:
            raw += 1
            if L is None or L > LMAX:
                continue
            P, Lb, w, h = normalize(P)
            if Lb > LMAX:
                continue
            sep = pair_sep(P)
            np.fill_diagonal(sep, np.inf)
            if sep.min() < -1e-8:
                print('overlap', src, cid, sep.min(), flush=True)
                continue
            tm = tuple(sorted(round(abs(signed_tilt_deg(t)), 1) for t in P[:, 2]))
            ck = ('%.7f' % Lb, tm)
            if ck in seen:
                seen[ck]['srcs'].add(src)
                seen[ck]['count'] += 1
                continue
            rec = dict(src=src, id=cid, L=Lb, P=P, srcs={src}, count=1)
            seen[ck] = rec
            kept.append(rec)
    print('raw', raw, 'pre-dedup kept', len(kept), flush=True)
    out = {}
    for rec in kept:
        P, L = rec['P'], rec['L']
        rows, lam, pos, tol, vv = analyse_stress(P, L)
        if rows is None:
            print('noKKT', rec['src'], rec['id'], '%.9f' % L, flush=True)
            continue
        tk = type_key(P, rows, pos)
        fp, nax, ns = frame_pattern(P, rows, pos, L)
        key = ('%.6f' % L, tk)
        if key in out:
            out[key]['srcs'] |= rec['srcs']; out[key]['count'] += rec['count']
            out[key]['ids'].append(rec['id'])
            continue
        W = WordLP(P, L, rows, pos)
        out[key] = dict(L=L, key=tk, frame=fp, n_axis_stressed=nax, n_stressed=ns, tol=tol, vv_used=bool(vv),
                        groups=[[round(g['t'], 6), g['sq']] for g in W.groups], nlinks=len(W.links),
                        srcs=rec['srcs'], count=rec['count'], ids=[rec['id']], P=P.tolist(),
                        tilts=sorted(round(abs(signed_tilt_deg(t)), 3) for t in P[:, 2]))
    with open(ME + '/data/atlas_configs.jsonl', 'w') as f:
        for key in sorted(out, key=lambda k: (out[k]['L'], k[1])):
            d = dict(out[key]); d['srcs'] = sorted(d['srcs'])
            f.write(json.dumps(d) + '\n')
    print('distinct (level,type):', len(out), 'levels:', len(set(k[0] for k in out)), flush=True)
    print('cpu %.1fs' % (time.process_time() - t0))


if __name__ == '__main__':
    main()
