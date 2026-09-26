"""loaders: E1 (float from exact json), Burns (F2 exact), basins, catalogue, path records."""
import json, math
import numpy as np
from fractions import Fraction as F
BASE = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo'
U = 4.675530093604550951634

def load_e1():
    d = json.load(open(BASE + '/phase1/shared/e1_exact.json'))
    P = np.array([[s['float'][0], s['float'][1], math.atan2(s['float'][3], s['float'][2])] for s in d['squares']])
    return P, U

def load_burns():
    d = json.load(open(BASE + '/work/probe-local-e1/burns_F2_exact.json'))
    P = []
    for s in d['squares']:
        x = float(F(s['x'])); y = float(F(s['y'])); c = float(F(s['cos'])); sn = float(F(s['sin']))
        P.append([x, y, math.atan2(sn, c)])
    return np.array(P), float(F(d['L']))

def load_basins():
    d = json.load(open(BASE + '/work/probe-structure/basins_all.json'))
    return [(np.array(b['sq'], float), float(b['L'])) for b in d]

def X_to_P(X, n=17):
    X = np.asarray(X, float)
    return np.stack([X[:n], X[n:2 * n], X[2 * n:3 * n]], axis=1)

def load_catalogue():
    out = []
    for line in open(BASE + '/phase1/C/catalogue.jsonl'):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        out.append((X_to_P(r['X']), float(r['L']), r))
    return out
