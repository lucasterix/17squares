"""Stage 1(a): standard tbnb leaf certificates (verify_classprofile.py format) for a theorem-closable
node, with the MT23 / TT14 weight vectors.

Two build paths, both producing the certificate that tbnb_certify.py would verify:
  direct : integer weights copied verbatim from the theorem certificate (cert_maxtilt23.json,
           cert_twotilt14.json); budget copied; classes = tbnb_certify.leaf_spec(node) with the fine
           chain FULL[k0:k1] (width 1/6000) -> exact entries via exact_class_verify.native_interval.
  lib    : the theorem weights written as a tbnb library vector lib/<name>.npy (float orbit weights,
           orbit order = kopt.orbits_from_cert = point orbits then threshold orbits), then exported by
           the UNCHANGED tbnb_certify path (run_classprofile.export(spec, w, WIDTH, 10**9)).
           Converter stores (W + 1/2) * 1e-9 so that floor(w * 1e9) == W exactly; the round trip is
           checked (integer weights and budget identical to the theorem certificate).
Usage (cwd = fp/, KLEDDAMAG_SRC set, no -O):
  python ../src/thm_leaf_cert.py EVENTS NODEID THMCERT OUTSTEM [lib]
"""
if not __debug__:
    raise SystemExit('Run without -O')
import os, sys, json, hashlib
from fractions import Fraction as F
import numpy as np
FP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fp')
sys.path.insert(0, FP)
import tbnb_certify as tc
import run_classprofile as rc
import exact_class_verify as ev
from interval_lp import make_intervals

T = tc.T; WIDTH = tc.WIDTH; LNAT = tc.LNAT; A = LNAT / T


def load_node(events, nid):
    nd = None
    for line in open(events):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e['kind'] == 'node' and e['node']['id'] == nid:
            nd = e['node']
    assert nd is not None, 'node not found'
    return nd


def direct_cert(spec, thm, out):
    classes = []
    for c in spec['classes']:
        entries = []
        for iv in make_intervals(F(c['t0']), F(c['t1']), WIDTH):
            t, B, H = ev.native_interval(iv['a'], iv['b'], A)
            entries.append([str(iv['a']), str(iv['b']), str(t), str(B)])
        classes.append(dict(name=c['name'], box=c['box'], chain_start=c['t0'], chain_end=c['t1'], entries=entries,
                            coverage=c['coverage']))
    cert = dict(description='tbnb theorem leaf %s with weights of %s' % (spec['name'], thm['_name']), target=str(T), A=str(A),
                r_denominator=10**10, weight_scale=10**9, base_certificate_sha256=tc_base_sha(),
                coordinate_denominator=thm['coordinate_denominator'], L=thm['L'],
                point_orbits=thm['point_orbits'], threshold_orbits=thm['threshold_orbits'], budget_units=thm['budget_units'],
                classes=classes, profile=[c['n'] for c in spec['classes']])
    json.dump(cert, open(out, 'w'))
    return cert


def tc_base_sha():
    return '280af3d46150ca990917d714d83ee73baf4e6c45a0563090bf35588fb22de6e5'


def thm_to_lib(thm, path):
    w = np.array([(p[2] + 0.5) * 1e-9 for p in thm['point_orbits']] +
                 [(e['weight'] + 0.5) * 1e-9 for e in thm['threshold_orbits']], dtype=np.float64)
    np.save(path, w)
    return w


def main():
    events, nid, thmp, stem = sys.argv[1:5]
    mode_lib = len(sys.argv) > 5 and sys.argv[5] == 'lib'
    thm = json.load(open(thmp)); thm['_name'] = os.path.basename(thmp)
    nd = load_node(events, nid)
    cl = nd['classes']
    assert sum(c['n'] for c in cl) == 17
    chain = tc.full_chain()
    spec = tc.leaf_spec(nid, cl, chain)
    d = direct_cert(spec, thm, stem + '_direct_cert.json')
    print('direct cert written', stem + '_direct_cert.json', 'classes', len(d['classes']), 'intervals',
          sum(len(c['entries']) for c in d['classes']), flush=True)
    if mode_lib:
        w = thm_to_lib(thm, stem + '_lib.npy')
        w2 = np.load(stem + '_lib.npy')

        class LPW:
            pass
        lpw = LPW(); lpw.w = w2
        out = stem + '_lib_cert.json'
        rc.export(spec, lpw, WIDTH, 10**9, out)       # the unchanged tbnb_certify export call
        c2 = json.load(open(out))
        same_p = all(p[2] == q[2] for p, q in zip(c2['point_orbits'], thm['point_orbits']))
        same_t = all(p['weight'] == q['weight'] for p, q in zip(c2['threshold_orbits'], thm['threshold_orbits']))
        same_classes = c2['classes'] == d['classes'] and c2['profile'] == d['profile']
        print('lib round trip: point weights equal', same_p, 'threshold weights equal', same_t,
              'budget', c2['budget_units'], 'thm budget', thm['budget_units'], 'classes identical to direct', same_classes, flush=True)
        assert same_p and same_t and c2['budget_units'] == thm['budget_units'] and same_classes


if __name__ == '__main__':
    main()
