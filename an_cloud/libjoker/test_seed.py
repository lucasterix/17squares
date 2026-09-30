"""Tests of the seed library patch (SEED_LIBS) in tbnb.py (libjoker sandbox).

  python3 test_seed.py unit            # seed_libs: copy, ids, provenance, immutability, bad vectors (no LP, < 1 s)
  python3 test_seed.py mini WORKDIR    # builds WORKDIR/{root.json, seeds/} for the mini tree (then run tbnb.py + tbnb_certify.py)
  python3 test_seed.py check WORKDIR   # checks the finished mini tree: seed leaf present, lib file = seed file
"""
import os, sys, json, shutil, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def unit(work):
    import tbnb
    run = os.path.join(work, 'unit_run'); sd = os.path.join(work, 'unit_seeds')
    for d in (run, sd):
        if os.path.exists(d):
            shutil.rmtree(d)
    os.makedirs(os.path.join(run, 'lib')); os.makedirs(sd)
    w = np.zeros(3509); w[5] = 1.5; np.save(os.path.join(sd, 'a.npy'), w)
    w2 = np.zeros(3509); w2[7] = 0.25; np.save(os.path.join(sd, 'b.npy'), w2)
    os.environ['SEED_LIBS'] = sd
    ids = tbnb.seed_libs(run)
    assert ids == ['S.a', 'S.b'], ids
    assert np.array_equal(np.load(os.path.join(run, 'lib', 'S.a.npy')), w)
    prov = json.load(open(os.path.join(run, 'seeds.json')))
    assert set(prov) == {'S.a', 'S.b'} and all(len(v['sha256']) == 64 for v in prov.values())
    print('PASS copy + ids + provenance')
    assert tbnb.seed_libs(run) == ids
    print('PASS idempotent restart')
    w3 = w.copy(); w3[5] = 1.6; np.save(os.path.join(sd, 'a.npy'), w3)
    try:
        tbnb.seed_libs(run); raise SystemExit('FAIL changed seed accepted')
    except AssertionError as e:
        print('PASS changed seed rejected:', str(e)[:80])
    np.save(os.path.join(sd, 'a.npy'), w)
    np.save(os.path.join(sd, 'neg.npy'), -w)
    try:
        tbnb.seed_libs(run); raise SystemExit('FAIL negative seed accepted')
    except AssertionError as e:
        print('PASS negative weights rejected:', str(e)[:60])
    os.remove(os.path.join(sd, 'neg.npy'))
    np.save(os.path.join(sd, 'x' * 130 + '.npy'), w)
    try:
        tbnb.seed_libs(run); raise SystemExit('FAIL long seed name accepted')
    except AssertionError as e:
        print('PASS long name rejected:', str(e)[:60])
    os.remove(os.path.join(sd, 'x' * 130 + '.npy'))
    # node ids never collide with seed ids
    assert not any(i.startswith('r') for i in ids) and tbnb.SEED_PREFIX == 'S.'
    print('PASS seed ids disjoint from node ids')
    del os.environ['SEED_LIBS']
    # evaluate: order fixed + libs + seeds, SEED_MAXDEPTH gate (source check of the patched loop)
    src = open(os.path.join(HERE, 'tbnb.py')).read()
    assert "fixed + list(task.get('libs', [])) + [s for s in seeds" in src and 'SEED_MAXDEPTH' in src
    print('ALL UNIT PASS')


def mini(work):
    """mini tree: f6_c0 root case r.8 (int 11, hugL 1, hugR 3, mid 2), ring/core child with ring 10 / core 1;
    tbnb reduces the core by 'q' and a seed vector (f6_c0 leaf vectors, copied from the finished run) closes the child."""
    from tbnb_certify import split_children_tied
    from fractions import Fraction as F
    base = os.path.join(HERE, '..', 'runs')
    root = json.load(open(os.path.join(base, 'f6_c0_check', 'root.json')))
    case = root['cases'][8]
    assert [(c['name'], c['n']) for c in case] == [('int', 11), ('hugL', 1), ('hugR', 3), ('mid', 2)], case
    ch = split_children_tied(case, (0, 'a', '3/2'))[10]
    for c in ch:
        c['box'] = [str(F(v)) for v in c['box']]
        if c['name'] == 'int':
            c['name'] = 'int.ring' if c['box'][3] == '3/2' else 'int.core'
    assert sum(c['n'] for c in ch) == 17
    os.makedirs(work, exist_ok=True)
    json.dump(dict(description='seed mini test: f6_c0 case r.8, ring 10 / core 1', classes=ch, res_pos=0.05, res_deg=2.0),
              open(os.path.join(work, 'root.json'), 'w'), indent=1)
    sd = os.path.join(work, 'seeds'); os.makedirs(sd, exist_ok=True)
    for fn in sorted(os.listdir(os.path.join(base, 'snap', 'f6_c0_lib'))):
        if fn.startswith('r.'):
            shutil.copy(os.path.join(base, 'snap', 'f6_c0_lib', fn), os.path.join(sd, 'f6c0_' + fn))
    print('mini tree prepared in', work, [(c['name'], c['n']) for c in ch], len(os.listdir(sd)), 'seeds')


def check(work):
    ev = [json.loads(l) for l in open(os.path.join(work, 'events.jsonl'))]
    res = {e['res']['id']: e['res'] for e in ev if e['kind'] == 'result'}
    seedleaves = [r for r in res.values() if r['status'] == 'excluded_lib' and r['lib'].startswith('S.')]
    assert seedleaves, 'no seed leaf'
    for r in seedleaves:
        a = np.load(os.path.join(work, 'lib', r['lib'] + '.npy'))
        b = np.load(os.path.join(work, 'seeds', r['lib'][2:] + '.npy'))
        assert np.array_equal(a, b)
        print('seed leaf', r['id'], r['lib'], 'surplus %.3e' % r['surplus'], 'secs %.1f' % r['secs'])
    rep = json.load(open(os.path.join(work, 'cert', 'report.json')))
    print('certify report status', rep['status'], [(e['id'], e['lib'], e.get('exact'), e.get('surplus')) for e in rep['excluded']])
    assert rep['status'] == 'PASS'
    print('MINI PASS')


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'unit':
        unit(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', 'runs', 'test_seed'))
    elif mode == 'mini':
        mini(sys.argv[2])
    else:
        check(sys.argv[2])
