"""Tests of the untied handover (path A search sbh_core + path B checker sbh_check): nodes are FLOAT configurations
(sb1 family.json 304, atlas_all.json 235) boxed at side T in stretched coordinates; exact verdicts.
usage: test_untied.py OUT.jsonl [w_pos] [w_k]"""
import os, sys, json, math, random, time, resource
from fractions import Fraction as Q
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sbh_core as A
import sbh_check as B

SB1 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart/data'
T = A.T; TF = float(T)


def node_from_conf(P, L, wpos=0.01, wk=12, rng=None, g=0, shuffle=False):
    cls = []
    for (x, y, th) in P:
        xi, eta = x * TF / L, y * TF / L
        th = th - (math.pi / 2) * round(th / (math.pi / 2))
        t = math.tan(th / 2); k = abs(t) * 6000
        k0 = max(0, math.floor(k) - wk); k1 = min(A.NFULL, math.ceil(k) + wk)
        if k0 == 0:
            signs = [-1, 1]
        else:
            signs = [1] if t > 0 else [-1]
        r = lambda v: Q(round(v * 10 ** 6), 10 ** 6)
        box = [max(Q(0), r(xi - wpos)), min(T, r(xi + wpos)), max(Q(0), r(eta - wpos)), min(T, r(eta + wpos))]
        cls.append(dict(name='s', n=1, box=box, k0=k0, k1=k1, signs=signs))
    if g:
        out = []
        for c in cls:
            b = A.d4_box(g, tuple(c['box']))
            s = c['signs'] if g < 4 else sorted(-v for v in c['signs'])
            out.append(dict(c, box=list(b), signs=s))
        cls = out
    if shuffle:
        rng.shuffle(cls)
    return [dict(c, box=[str(v) for v in c['box']]) for c in cls]


def run_one(name, cls, expect, fo):
    t0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime
    w = A.search(cls, max_split=2)
    ta = resource.getrusage(resource.RUSAGE_SELF).ru_utime - t0
    va = 'PASS' if w else 'FAIL'; vb = None
    if w:
        w['binding_sha256'] = A.binding_sha256(cls); w['classes'] = A.canon_untied(cls)
        try:
            B.check(json.loads(json.dumps(w)), cls); vb = 'PASS'
        except B.Bad as e:
            vb = 'FAIL:' + str(e)
    rec = dict(name=name, expect=expect, A=va, B=vb, npieces=len(w['pieces']) if w else 0,
               layers=sorted(set(p['layer'] for p in w['pieces'])) if w else [], cpuA=round(ta, 3))
    fo.write(json.dumps(rec) + '\n'); fo.flush()
    return rec


def main():
    out = sys.argv[1]; wpos = float(sys.argv[2]) if len(sys.argv) > 2 else 0.01
    wk = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    fam = json.load(open(os.path.join(SB1, 'family.json'))); atl = json.load(open(os.path.join(SB1, 'atlas_all.json')))
    rng = random.Random(20260930)
    fo = open(out, 'w'); stats = {}
    for c in fam:
        dl = c['L'] - TF
        tag = 'fam<0.01' if dl < 0.01 else ('fam<0.03' if dl < 0.03 else 'fam>=0.03')
        r = run_one(c['name'], node_from_conf(c['P'], c['L'], wpos, wk), 'info', fo)
        stats.setdefault(tag, [0, 0, 0]); stats[tag][0] += 1; stats[tag][1] += r['A'] == 'PASS'; stats[tag][2] += r['B'] == 'PASS'
    # D4 / relabelling invariance on 40 family members
    for i, c in enumerate(fam[:40]):
        base = run_one(c['name'] + '#id', node_from_conf(c['P'], c['L'], wpos, wk), 'info', fo)
        g = 1 + i % 7
        r = run_one(c['name'] + '#g%d' % g, node_from_conf(c['P'], c['L'], wpos, wk, rng, g, True), base['A'], fo)
        stats.setdefault('d4inv', [0, 0]); stats['d4inv'][0] += 1; stats['d4inv'][1] += r['A'] == base['A']
    # atlas: E1 / L3 must FAIL; count others
    for c in atl:
        Lc = c['L']; nm = c['name']
        exp = 'FAIL' if (abs(Lc - 4.675530093604551) < 1e-9 or abs(Lc - 4.678575) < 2e-6) else 'info'
        r = run_one(nm, node_from_conf(c['P'], Lc, wpos, wk), exp, fo)
        key = 'atlas_E1L3' if exp == 'FAIL' else 'atlas_other'
        stats.setdefault(key, [0, 0, 0]); stats[key][0] += 1; stats[key][1] += r['A'] == 'PASS'; stats[key][2] += r['B'] == 'PASS'
    # structural NCs on F2
    f2 = fam[0]; assert f2['name'] == 'burns_F2'
    P = [list(p) for p in f2['P']]
    P14 = [list(p) for p in P]; P14[14][0] += 0.2
    run_one('NC_F2_sq14_x+0.2', node_from_conf(P14, f2['L'], wpos, wk), 'FAIL', fo)
    Prot = [list(p) for p in P]
    for q in (14, 11, 10, 4):
        Prot[q][2] += math.radians(3.0)
    run_one('NC_F2_block_+3deg', node_from_conf(Prot, f2['L'], wpos, wk), 'FAIL', fo)
    Pwide = node_from_conf(P, f2['L'], 0.08, wk)
    run_one('NC_F2_wpos0.08', Pwide, 'FAIL', fo)
    run_one('POS_F2', node_from_conf(P, f2['L'], wpos, wk), 'PASS', fo)
    fo.close()
    recs = [json.loads(l) for l in open(out)]
    bad = [r for r in recs if r['expect'] in ('PASS', 'FAIL') and r['A'] != r['expect']]
    ab = [r for r in recs if r['A'] == 'PASS' and r['B'] != 'PASS']
    print(json.dumps(dict(stats=stats, n=len(recs), expect_mismatch=[(r['name'], r['expect'], r['A']) for r in bad],
                          A_pass_B_fail=[(r['name'], r['B']) for r in ab],
                          cpuA=round(sum(r['cpuA'] for r in recs), 1))))
    sys.exit(1 if (bad or ab) else 0)


if __name__ == '__main__':
    main()
