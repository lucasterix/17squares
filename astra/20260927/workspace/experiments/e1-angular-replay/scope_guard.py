"""Read-only structural audit of the frozen le5a production and completed checker replay.
This verifies statement scope/coverage metadata; it does not repeat certificate arithmetic.
All outputs go beside this script. Baseline and source files are read only.
"""
import ast
import copy
import hashlib
import importlib.util
import json
import math
import re
import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / 'baseline-solo'
TASK = BASE / 'phase2/E/le5a-e1-angular'
spec = importlib.util.spec_from_file_location('isolated_le5a_checker', HERE / 'check_loc.py')
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def literal_assignment(path, name):
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise AssertionError(name)

raw = [json.loads(l) for l in (TASK / 'cert/tiles_w025.jsonl').open()]
records = [json.loads(l) for l in (HERE / 'tiles_full_check.jsonl').open()]
test_header = json.loads((TASK / 'data/test_check.jsonl').read_text().splitlines()[0])
exact = json.loads((HERE / 'e1_exact.json').read_text())
assert sha(HERE / 'e1_exact.json') == sha(BASE / 'phase1/shared/e1_exact.json')
expected_ref = []
for q in checker.SQUARES:
    s = next(s for s in exact['squares'] if s['i'] == q)
    expected_ref.extend([F(round(x * 2**30), 2**30) for x in s['float'][:2]])
expected_ref.append(F(round(4.675530093604550951634 * 2**30), 2**30))
for (q, c), offset in {(2, 'x'): F(1, 2), (4, 'x'): F(3, 16), (4, 'y'): F(15, 64), (13, 'x'): F(-1, 16), (13, 'y'): F(-1, 16)}.items():
    expected_ref[checker.vx(q, c)] += offset
ULOC = F(4675530093604551, 10**15) + F(1, 1600)
expected_grid = {(F(i, 4), F(j, 4), F(1, 8)) for i in range(-4, 5) for j in range(-6, 7)}


def validate(rs):
    hdr, tiles = rs[0], rs[1:]
    assert hdr == test_header, 'header differs from frozen test header'
    assert F(hdr['uloc']) == ULOC, 'wrong Uloc'
    assert list(map(F, hdr['ref'])) == expected_ref, 'reference differs from production refvec'
    assert hdr.get('mode', 'loc') == 'loc', 'wrong checker mode'
    assert len(tiles) == len(raw) == 117, 'incomplete record list'
    keys = [tuple(map(F, r['tile'])) for r in tiles]
    assert len(set(keys)) == 117 and set(keys) == expected_grid, 'grid incomplete or duplicated'
    ctr_th, ctr_p = set(), set()
    for source, r in zip(raw, tiles):
        stripped = dict(r); stripped.pop('claim', None)
        assert stripped == source, 'raw record changed'
        expected_claim = bool(source['empty'] or source['core'] is not None and F(source['core']) < F(3, 100)-F(1, 10**6))
        assert r['claim'] is expected_claim, 'claim promoted/demoted'
        assert F(r['w']) == F(1, 4), 'wrong stiff window'
        assert set(r['lo']) == set(checker.PARAMS) == set(r['hi']), 'wrong parameters'
        for k in checker.PARAMS:
            assert F(r['lo'][k]) <= F(r['hi'][k]), 'inverted box'
            if k not in ('th', 'p7'):
                assert F(r['lo'][k]) == -F(1, 4) and F(r['hi'][k]) == F(1, 4), 'wrong stiff box'
        dt, dp, a = map(F, r['tile'])
        assert F(r['hi']['th']) - F(r['lo']['th']) == 2*a
        assert F(r['hi']['p7']) - F(r['lo']['p7']) == 2*a
        ctr_th.add((F(r['hi']['th'])+F(r['lo']['th']))/2-dt)
        ctr_p.add((F(r['hi']['p7'])+F(r['lo']['p7']))/2-dp)
    assert len(ctr_th) == len(ctr_p) == 1
    return next(iter(ctr_th)), next(iter(ctr_p))

ct, cp = validate(records)
links = literal_assignment(TASK / 'code/word.py', 'LINKS')
assert {nm: tuple(rest) for nm, *rest in checker.LK} == links, 'checker/word link discrepancy'
assert len(links) == 19
assert checker.TREE_ANG == literal_assignment(TASK / 'code/word.py', 'TREE')
assert checker.SQUARES == literal_assignment(TASK / 'code/word.py', 'SQUARES')
assert checker.CORE == (0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16)

pos, th0, p70, Uenc = checker.load_e1()
assert Uenc.upper_frac() < ULOC
UHI = F(4675530093604551, 10**15)
assert Uenc.upper_frac() <= UHI
# Outer envelope of 28 locally certified tiles: theta centres -1/4,0,1/4,1/2;
# pocket centres -3/4,-1/2,-1/4,0,1/4,1/2,3/4. Closed adjacent tiles have no gaps.
local_rect_keys = {(F(i,4), F(j,4), F(1,8)) for i in range(-1,3) for j in range(-3,4)}
bykey = {tuple(map(F,r['tile'])):r for r in records[1:]}
assert all(bykey[k]['claim'] and not bykey[k]['empty'] for k in local_rect_keys)
# The entire true-angle +-1/8 degree rectangle is strictly within this larger union,
# so dyadic rounding of the grid centre does not leave an uncovered boundary sliver.
eps = F(1,8)
assert ct-F(3,8) <= th0.lower_frac()-eps
assert ct+F(5,8) >= th0.upper_frac()+eps
assert cp-F(7,8) <= p70.lower_frac()-eps
assert cp+F(7,8) >= p70.upper_frac()+eps
assert 2*eps <= F(1,4)  # relative block-angle bound from absolute deviations

logs = (HERE / 'full_replay.log').read_text()
parsed=[]
for line in logs.splitlines():
    m=re.fullmatch(r'tile (\[.*?\]) (claim|noclaim) (OK|FAIL) (.*)',line)
    if m: parsed.append((tuple(map(F,ast.literal_eval(m[1]))),m[2],m[3],m[4]))
assert len(parsed)==117 and len({x[0] for x in parsed})==117
assert 'SUMMARY tiles 117 verified 74 (localised 30, empty 44)' in logs
assert all((status=='OK')==bykey[k]['claim'] for k, claim,status,msg in parsed)
assert sum(status=='OK' and msg.startswith('EMPTY') for k,claim,status,msg in parsed)==44
assert sum(status=='OK' and msg.startswith('LOCALISED') for k,claim,status,msg in parsed)==30

nc=[]
for label, mutate in [
    ('Uloc', lambda r:r[0].update(uloc='4')),
    ('reference', lambda r:r[0]['ref'].__setitem__(0,'0')),
    ('missing tile', lambda r:r.pop()),
    ('claim promotion', lambda r:next(x for x in r[1:] if not x['claim']).update(claim=True)),
    ('inverted box',lambda r:r[1]['lo'].update(th='99')),
]:
    altered=copy.deepcopy(records);mutate(altered)
    try:validate(altered)
    except AssertionError:nc.append({'control':label,'rejected':True})
    else:raise AssertionError('guard failed to reject '+label)

out={
 'status':'PASS', 'scope':'structural and statement-interface guard, no repeated certificate arithmetic',
 'counts':{'all_tiles':117,'verified_claims':74,'empty':44,'localised':30,'unclaimed':43},
 'uloc':str(ULOC),'reference_matches_primary_formula':True,'header_matches_frozen_test':True,
 'nineteen_links_and_tree_match_primary':True,'grid_theta_center':str(ct),'grid_phi7_center':str(cp),
 'theta0_deg_interval':[str(th0.lower_frac()),str(th0.upper_frac())],
 'phi7_deg_interval':[str(p70.lower_frac()),str(p70.upper_frac())],
 'local_rectangle_offsets_deg':{'theta':['-3/8','5/8'],'phi7':['-7/8','7/8']},
 'absolute_angle_corollary_eps_deg':'1/8','absolute_corollary_requires':'all nineteen strict forcing cells and a fixed injective labelling/frame',
 'semi_radius_used':'3/100','semi_radius_not_promoted':'17/500',
 'negative_controls':nc,
 'hashes':{str(p.relative_to(ROOT)):sha(p) for p in [HERE/'tiles_full_check.jsonl',HERE/'full_replay.log',HERE/'check_loc.py',HERE/'e1_exact.json',TASK/'cert/tiles_w025.jsonl']}}
(HERE/'scope_guard.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':out['status'],'counts':out['counts'],'controls':len(nc),'absolute_eps_deg':'1/8'},ensure_ascii=False))
