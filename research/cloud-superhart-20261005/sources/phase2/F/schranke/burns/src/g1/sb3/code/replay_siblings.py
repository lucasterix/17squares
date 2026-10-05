"""Reconstruct the sibling nodes of a d1 family path exactly with tbnb's split_children_tied (copied verbatim from
chainfix v2 tbnb_certify.py): parent classes = the logged family-path node (d1 branch run events.jsonl), children per
split, siblings = children not on the family path.  Cross-check: r.1 reconstruction == d1's sibcls_f11c3r1.json."""
import json, sys, os
from fractions import Fraction as F
T = F(4675530093604551, 10 ** 15)
D1 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/D/d1-tied-g10/e2e/'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'deliver', 'tbnb', 'tbnb_certify.sbx_fix2.py')).read()
a = src.index('def is_sym_square(c):'); b = src.index('def load(rundir):')
exec(src[a:b])          # is_sym_square, split_children_tied (verbatim)


def norm(classes):
    return sorted(json.dumps([[str(F(str(v))) for v in c['box']], int(c['k0']), int(c['k1']), int(c['n'])]) for c in classes)


def nodes(br):
    out = {}
    for l in open(D1 + br + '/events.jsonl'):
        e = json.loads(l)
        if e['kind'] == 'node' and e['node'].get('classes'):
            out[e['node']['id']] = e['node']['classes']
    return out


def siblings(br, fam, case_index):
    """replay the fam JSON splits from the root case node (root.json cases[case_index] of d1's branch run)"""
    root = json.load(open(D1 + br + '/root.json'))
    cur = {fam['splits'][0]['id']: [dict(c) for c in root['cases'][case_index]]}
    out = {}
    for s in fam['splits']:
        par = cur.pop(s['id'])
        kids = split_children_tied([dict(c) for c in par], s['split'])
        assert len(kids) == s['nkids'], (s['id'], len(kids), s['nkids'])
        for k, ch in enumerate(kids):
            cid = '%s.%d' % (s['id'], k)
            ch = [dict(c, box=[str(F(str(v))) for v in c['box']]) for c in ch]
            if k in s['fam_children']:
                cur[cid] = ch
            else:
                out[cid] = ch
    return out, cur


if __name__ == '__main__':
    f1 = json.load(open(os.path.join(ROOT, 'data', 'fam_f11c3r1.json'))); f2 = json.load(open(os.path.join(ROOT, 'data', 'fam_f11c3r2.json')))
    s1, leaf1 = siblings('branch_f11c3_r1', f1, 1)
    ref = json.load(open(os.path.join(ROOT, 'data', 'sibcls_f11c3r1.json')))
    ok = sorted(s1) == sorted(f1['siblings']) and all(norm(s1[k]) == norm(ref[k]) for k in ref)
    ok = ok and all(norm(leaf1[l['id']]) == norm(l['classes']) for l in f1['leaves'])
    print('r.1 reconstruction: siblings', len(s1), 'ids match', sorted(s1) == sorted(f1['siblings']),
          'classes match d1 sibcls', sum(norm(s1[k]) == norm(ref[k]) for k in ref), '/', len(ref))
    s2, leaf2 = siblings('branch_f11c3_r2', f2, 2)
    print('family leaf r.2 matches fam JSON leaf:', [R_ for R_ in leaf2] == [l['id'] for l in f2['leaves']] and all(norm(leaf2[l['id']]) == norm(l['classes']) for l in f2['leaves']))
    print('r.2 siblings', len(s2), 'ids match fam list', sorted(s2) == sorted(f2['siblings']))
    json.dump(s2, open(os.path.join(ROOT, 'data', 'sibcls_f11c3r2.json'), 'w'))
    # relation r.2 <-> r.1: identical up to the hug class (hugL vs hugR = mirror images, same D4 image set)
    rel = dict(identical=0, hug_only=0, other=0)
    for k2, c2 in s2.items():
        c1 = s1['r.1' + k2[3:]]
        d = [(x, y) for x, y in zip(sorted(c2, key=json.dumps), sorted(c1, key=json.dumps))]
        n2 = norm([c for c in c2 if not c['name'].startswith('hug')]); n1 = norm([c for c in c1 if not c['name'].startswith('hug')])
        if norm(c2) == norm(c1):
            rel['identical'] += 1
        elif n2 == n1:
            rel['hug_only'] += 1
        else:
            rel['other'] += 1
    print('r.2 vs r.1 siblings:', rel)
    sys.exit(0 if ok else 1)
