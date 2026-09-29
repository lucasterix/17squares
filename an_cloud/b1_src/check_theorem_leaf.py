"""Independent exact checker for THEOREM LEAVES of a tied class B&B (tbnb.py) run.

Separate code path from theorem_leaves.py: the half-angle chain is taken from the frame programme's
own exact chain (tbnb_certify.full_chain(): interval_lp.make_intervals + exact native cores), the
node is re-derived by tree replay from the root (tbnb_certify.split_children_tied along the path,
root cases by the corner-zone rule), and the thresholds are read from the theorem certificates
(whose SHA-256 are pinned; the certificates themselves are verified by verify_maxtilt_cert.py /
verify_profile_cert.py).

Leaf rules (node claim: 17 distinct squares, n_k of them in class k, sum n_k = 17):
  MT23: every class with n_k > 0 has chain end t1 = chain[k1-1].b < tmax(MT23)      -> no square
        has tilt > 2 atan(tmax): contradicts Theorem MT23.
  TT14: sum of n_k over classes with t1 > tlo(TT14) is <= 1                           -> at most one
        square has tilt > 2 atan(tlo): contradicts Theorem TT14.
Usage: python check_theorem_leaf.py RUNDIR EVENTSFILE LEAFLIST.json   (LEAFLIST: [[id, "MT23"|"TT14"], ...])
Exit 0 iff all listed leaves verify.
"""
if not __debug__:
    raise SystemExit('Run without -O')
import os, sys, json, hashlib
from fractions import Fraction as F
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(W, 'fp'))
import tbnb_certify as tc

PINNED = {'MT23': ('cert_maxtilt23.json', '671604ae'), 'TT14': ('cert_twotilt14.json', 'e6ba0e99')}


def thresholds():
    out = {}
    for name, (fn, pre) in PINNED.items():
        raw = open(os.path.join(W, 'certs', fn), 'rb').read()
        h = hashlib.sha256(raw).hexdigest()
        assert h.startswith(pre), 'theorem certificate hash ' + name
        c = json.loads(raw)
        assert F(c['target']) == tc.T
        out[name] = F(c['tmax']) if name == 'MT23' else F(c['tlo'])
        # the verification protocol of that certificate must be PASS
        v = json.load(open(os.path.join(W, 'logs', 'reverify_%s.json' % fn.replace('cert_', '').replace('.json', ''))))
        assert v['status'] == 'PASS' and v['certificate_sha256'] == h
    return out


def path_classes(root, nodes, results, nid):
    """re-derive the classes of nid from the root by replaying every split on the path."""
    parts = nid.split('.')
    assert parts[0] == 'r'
    if 'cases' in root:
        exp = tc.corner_zone_cases(root['case_rule'])
        assert sorted(tc.norm(c) for c in exp) == sorted(tc.norm(c) for c in root['cases'])
        cur = root['cases'][int(parts[1])]; start = 2; pid = 'r.' + parts[1]
    else:
        cur = root['classes']; start = 1; pid = 'r'
    assert tc.norm(nodes[pid]['classes']) == tc.norm(cur)
    for p in parts[start:]:
        r = results[pid]
        assert r['status'] == 'split', 'ancestor %s not split' % pid
        kids = tc.split_children_tied(nodes[pid]['classes'], tuple(r['split']))
        cur = kids[int(p)]
        pid = pid + '.' + p
        assert tc.norm(nodes[pid]['classes']) == tc.norm(cur), 'replay mismatch at ' + pid
    return cur


def check(classes, thm, th, chain):
    assert sum(c['n'] for c in classes) == 17 and all(type(c['n']) is int and c['n'] >= 0 for c in classes)
    top = lambda c: chain[c['k1'] - 1][1]
    for c in classes:
        assert 0 <= c['k0'] < c['k1'] <= len(chain)
    if thm == 'MT23':
        return all(top(c) < th['MT23'] for c in classes if c['n'] > 0)
    if thm == 'TT14':
        return sum(c['n'] for c in classes if top(c) > th['TT14']) <= 1
    raise ValueError(thm)


def main(rundir, evname, leaflist):
    root = json.load(open(os.path.join(rundir, 'root.json')))
    nodes = {}; results = {}
    for line in open(os.path.join(rundir, evname)):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e['kind'] == 'node':
            nodes[e['node']['id']] = e['node']
        else:
            results[e['res']['id']] = e['res']
    th = thresholds(); chain = tc.full_chain()
    ok = 0; bad = []
    for nid, thm in json.load(open(leaflist)):
        cl = path_classes(root, nodes, results, nid)
        if check(cl, thm, th, chain):
            ok += 1
        else:
            bad.append([nid, thm])
    print(json.dumps(dict(checked=ok + len(bad), passed=ok, failed=len(bad), failed_ids=bad[:5])))
    return not bad


if __name__ == '__main__':
    sys.exit(0 if main(*sys.argv[1:4]) else 1)
