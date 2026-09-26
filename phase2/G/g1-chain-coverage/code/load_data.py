"""data loaders (read-only sources copied/converted into data/)."""
import json, math
import numpy as np
import mpmath as mp

ROOT = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
U = 4.675530093604550951634


def e1_float(dps=40):
    mp.mp.dps = dps
    d = json.load(open(ROOT + '/phase1/shared/e1_exact.json'))
    t0 = mp.mpf(d['t0_float'])
    def ev(coefs):
        return mp.fsum(mp.mpf(mp.fraction(*map(int, c.split('/'))) if '/' in c else int(c)) * t0 ** k for k, c in enumerate(coefs))
    rows = []
    for s in d['squares']:
        x, y, c, si = ev(s['x']), ev(s['y']), ev(s['cos']), ev(s['sin'])
        rows.append((x, y, mp.atan2(si, c)))
    return rows


def basins():
    d = json.load(open(ROOT + '/work/probe-structure/basins_all.json'))
    out = []
    for k, e in enumerate(d):
        out.append(dict(idx=k, L=e['L'], sq=np.array(e['sq'], float), groups=e.get('angle_group_vals'), n_axis=e.get('n_axis')))
    return out


def catalogue():
    out = []
    for k, line in enumerate(open(ROOT + '/phase1/C/catalogue.jsonl')):
        e = json.loads(line)
        X = np.array(e['X'], float); n = 17
        P = np.stack([X[:n], X[n:2 * n], X[2 * n:3 * n]], 1)
        out.append(dict(idx=k, L=e['L'], sq=P, basin=e.get('basin'), graph=e.get('graph'), tilts=e.get('tilt_multiset'),
                        ncontact=e.get('ncontact'), nwall=e.get('nwall')))
    return out
