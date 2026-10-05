"""Pick the 6 pilot siblings from sb3's triage2 (smallest log-volume sibling per category, so that complete closure
has a chance; the bias is declared in RESULT.md).  vol = sum_k n_k * (log10 w_x + log10 w_y + log10 (dk/2486))."""
import json, math, sys
from fractions import Fraction as F
S = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb3-handover'
OUT = sys.argv[1]
def vol(cl):
    v = 0
    for c in cl:
        b = [F(x) for x in c['box']]; w = float(b[1] - b[0]); h = float(b[3] - b[2]); a = c['k1'] - c['k0']
        v += c['n'] * (math.log10(max(w, 1e-4)) + math.log10(max(h, 1e-4)) + math.log10(max(a, 1) / 2486))
    return v
def cat(r):
    lm = r.get('L_minus_T'); M = r.get('M') or {}
    xs = [x for x in (r.get('XS') or []) if isinstance(x, list) and len(x) > 3 and x[3]]
    if lm is not None and lm < 0.0025 and xs: return 'NEAR'
    if lm is not None and 0.005 <= lm < 0.03 and M.get('in_chart'): return 'MID'
    if lm is not None and lm < 0.03 and M.get('in_chart') is False: return 'OUT'
    if lm is None or lm >= 0.03: return 'FAR'
    return 'oth'
blocked = [l.strip() for l in open(S + '/runs/blocked_ids.txt') if l.strip()]
sel = {}
for br, want in [('f10c4', ['NEAR', 'MID', 'FAR']), ('f11c3r1', ['NEAR', 'FAR'])]:
    T = {}
    for l in open(S + '/runs/triage2_%s.jsonl' % br):
        r = json.loads(l); T[r['sib']] = r
    C = json.load(open(S + '/data/sibcls_%s.json' % br))
    for cname in want:
        cand = sorted((vol(C[k]), k) for k, r in T.items() if cat(r) == cname and k not in blocked)
        v, k = cand[0]
        sel['%s_%s' % (cname, br)] = dict(id=k, branch=br, category=cname, vol=round(v, 2), L_minus_T=T[k].get('L_minus_T'),
                                          M=T[k].get('M'), ncls=len(C[k]), classes=C[k], XS=T[k].get('XS'), UN=T[k].get('UN'))
# BLOCKED: deepest of e3's six blocked f11_c3 r.1 siblings
T = {json.loads(l)['sib']: json.loads(l) for l in open(S + '/runs/triage2_f11c3r1.jsonl')}
C = json.load(open(S + '/data/sibcls_f11c3r1.json'))
k = max(blocked, key=len)
sel['BLOCKED_f11c3r1'] = dict(id=k, branch='f11c3r1', category='BLOCKED', vol=round(vol(C[k]), 2), L_minus_T=T[k].get('L_minus_T'),
                              M=T[k].get('M'), ncls=len(C[k]), classes=C[k], XS=T[k].get('XS'), UN=T[k].get('UN'))
json.dump(sel, open(OUT, 'w'), indent=1)
for t, s in sel.items():
    print(t, s['id'][-24:], 'len', s['id'].count('.'), 'vol', s['vol'], 'L-T', s['L_minus_T'], 'ncls', s['ncls'], 'nbig', sum(c['n'] > 1 for c in s['classes']))
