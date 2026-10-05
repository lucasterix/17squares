"""Negative / positive controls for the untied witness checkers (path A verify_witness, path B sbh_check).
Base: F2 node (+-0.01, +-12 cells) and the f10c4 exact shadow node; tampered witnesses must be rejected by BOTH paths."""
import os, sys, json, copy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.argv = sys.argv[:1] + ['x']
import sbh_core as A, sbh_check as B, test_untied as tu
from fractions import Fraction as Q
fam = json.load(open(os.path.join(tu.SB1, 'family.json')))
res = []


def both(name, cls, w, expect):
    ra = A.verify_witness(cls, w)
    try:
        B.check(copy.deepcopy(w), cls); rb = True
    except B.Bad as e:
        rb = False
    ok = (ra == expect) and (rb == expect)
    res.append(dict(name=name, expect=expect, A=ra, B=rb, ok=ok))


for base in (fam[0], fam[1]):
    cls = tu.node_from_conf(base['P'], base['L'])
    w = A.search(cls, max_split=2); w['binding_sha256'] = A.binding_sha256(cls)
    nm = base['name']
    both(nm + ':positive', cls, w, True)
    t = copy.deepcopy(w); t['pieces'][0]['g'] = (t['pieces'][0]['g'] + 1) % 8; both(nm + ':g+1', cls, t, False)
    t = copy.deepcopy(w); pi = t['pieces'][0]['pi']; pi['14'], pi['11'] = pi['11'], pi['14']; both(nm + ':swap14_11', cls, t, False)
    t = copy.deepcopy(w); pi = t['pieces'][0]['pi']; pi['3'] = pi['13']; both(nm + ':pi_not_injective', cls, t, False)
    t = copy.deepcopy(w); t['pieces'][0]['layer'] = 'Z'; both(nm + ':layer_unknown', cls, t, False)
    import math
    Prot = [list(p_) for p_ in base['P']]
    for q_ in range(17):
        if str(q_) in ():
            pass
    blk = [int(w['pieces'][0]['pi'][str(q_)]) for q_ in (14, 11, 10, 4)]
    for j_ in blk:
        Prot[j_][2] += math.radians(1.5)
    c5 = tu.node_from_conf(Prot, base['L']); t = copy.deepcopy(w); t['binding_sha256'] = A.binding_sha256(c5)
    both(nm + ':rebound_block_+1.5deg', c5, t, False)
    both(nm + ':search_block_+1.5deg', c5, A.search(c5, max_split=2) or dict(format='none', pieces=[]), False)
    t = copy.deepcopy(w); t['pieces'][0]['tau'] = '3'; both(nm + ':tau_out', cls, t, False)
    t = copy.deepcopy(w); t['pieces'][-1]['L'][1] = str(A.T - Q(1, 10 ** 6)); both(nm + ':L_short', cls, t, False)
    t = copy.deepcopy(w); t['pieces'][0]['L'][0] = str(A.LMIN + Q(1, 10 ** 6)); both(nm + ':L_start_late', cls, t, False)
    t = copy.deepcopy(w); t['nsq'] = 16; both(nm + ':nsq', cls, t, False)
    c2 = copy.deepcopy(cls); c2[3]['box'][1] = str(Q(c2[3]['box'][1]) + Q(1, 10 ** 9)); both(nm + ':binding_box', c2, w, False)
    c3 = copy.deepcopy(cls); c3[3]['box'][1] = str(Q(c3[3]['box'][1]) + Q(1, 10)); t = copy.deepcopy(w)
    t['binding_sha256'] = A.binding_sha256(c3); both(nm + ':rebound_wide_box', c3, t, False)
    j14 = int(w['pieces'][0]['pi']['14'])
    c4 = copy.deepcopy(cls); c4[j14]['k1'] = min(2486, c4[j14]['k1'] + 200); t = copy.deepcopy(w)
    t['binding_sha256'] = A.binding_sha256(c4); both(nm + ':rebound_wide_angle14', c4, t, False)
    # split the L range into 2 pieces with the same witness data: must still pass (positive)
    t = copy.deepcopy(w); p = t['pieces'][0]; mid = str((A.LMIN + A.T) / 2)
    t['pieces'] = [dict(p, L=[p['L'][0], mid]), dict(p, L=[mid, p['L'][1]])] if len(t['pieces']) == 1 else t['pieces']
    both(nm + ':Lsplit_positive', cls, t, True)
    t = copy.deepcopy(w); t['pieces'] = t['pieces'] + [copy.deepcopy(t['pieces'][0])]; both(nm + ':L_overlap', cls, t, False)
bad = [r for r in res if not r['ok']]
print(json.dumps(dict(n=len(res), as_expected=len(res) - len(bad), bad=bad)))
json.dump(res, open(os.path.join(os.path.dirname(HERE), 'runs', 'nc_untied.json'), 'w'), indent=1)
sys.exit(1 if bad else 0)
