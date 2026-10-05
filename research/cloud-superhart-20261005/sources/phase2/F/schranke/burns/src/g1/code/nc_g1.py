"""nc_g1.py CERT.json NODE.json CHAINS_ROOT OUT.jsonl -- negative/positive controls for check_tsb.py on a g1 certificate.
Each tampering must make check_tsb.py exit 1 (positive control: the untouched certificate exits 0)."""
import os, sys, json, copy, subprocess
from fractions import Fraction as F
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHK = os.path.join(G, 'sb3', 'code', 'check_tsb.py')
PY = sys.executable
cfile, nfile, root, outf = sys.argv[1:5]
NCD = os.path.join(os.path.dirname(os.path.abspath(outf)), 'nc_tmp'); os.makedirs(NCD, exist_ok=True)
base = json.load(open(cfile)); node = json.load(open(nfile))['classes']
res = []


def check(cert, nd, tag):
    cf = os.path.join(NCD, tag + '.json'); nf = os.path.join(NCD, tag + '.node.json')
    open(cf, 'w').write(json.dumps(cert)); json.dump(dict(classes=nd), open(nf, 'w'))
    p = subprocess.run([PY, CHK, cf, nf, '--chains-root', root], capture_output=True, text=True, timeout=3000)
    v = {}
    for line in reversed(p.stdout.strip().splitlines()):
        if line.startswith('{'):
            v = json.loads(line); break
    return p.returncode, v


def run(tag, cert, nd, expect):
    rc, v = check(cert, nd, tag)
    ok = (rc == 0) == (expect == 'PASS')
    res.append(dict(test=tag, expect=expect, exit=rc, status=v.get('status'), error=(v.get('error') or '')[:160], ok=ok))
    print(json.dumps(res[-1]), flush=True)


only = sys.argv[5].split(',') if len(sys.argv) > 5 else None
tests = []
tests.append(('P1_positive', lambda: (base, node, 'PASS')))


def t_drop():
    c = copy.deepcopy(base); c['survivors'] = c['survivors'][1:]; return c, node, 'FAIL'


def t_node():
    nd = copy.deepcopy(node); nd[0]['box'][1] = str(F(nd[0]['box'][1]) + F(1, 10 ** 6)); return base, nd, 'FAIL'


def t_nogoods():
    c = copy.deepcopy(base); c['nogoods'] = [g for g in c['nogoods'] if len(g['members']) != 2]; return c, node, 'FAIL'


def t_target():
    c = copy.deepcopy(base); c['target'] = '4675530093604551/1000000000000000'; return c, node, 'FAIL'


def t_image():
    c = copy.deepcopy(base); k = next(k for k, v in c['images'].items() if len(v) >= 2); c['images'][k] = c['images'][k][:-1]
    return c, node, 'FAIL'


def t_untied():
    c = copy.deepcopy(base); u = c['survivors'][0]['untied']; u[0]['box'][0] = str(F(u[0]['box'][0]) - F(1, 10 ** 6))
    return c, node, 'FAIL'


def first_leaf(t):
    while 'kids' in t:
        t = t['kids'][0]
    return t


def t_chain():
    c = copy.deepcopy(base)
    s = next((s for s in c['survivors'] if 'tree' in s), None)
    if s is None:
        return None
    lf = first_leaf(s['tree'])
    if 'chain_sha256' in lf:
        lf['chain_sha256'] = ('0' if lf['chain_sha256'][0] != '0' else '1') + lf['chain_sha256'][1:]
    elif 'semi' in lf:
        lf['semi']['pieces'][0]['g'] = (lf['semi']['pieces'][0]['g'] + 1) % 8
    return c, node, 'FAIL'


def t_split():
    c = copy.deepcopy(base)
    s = next((s for s in c['survivors'] if 'tree' in s and 'split' in s['tree']), None)
    if s is None:
        return None
    sp = s['tree']['split']
    if sp[1] == 't':
        sp[2] = int(sp[2]) + 1
    else:
        sp[2] = str(F(sp[2]) + F(1, 4096))
    return c, node, 'FAIL'


def t_witness():
    c = copy.deepcopy(base)
    s = next((s for s in c['survivors'] if 'semi' in s), None)
    if s is None:
        return None
    s['semi']['pieces'][0]['g'] = (s['semi']['pieces'][0]['g'] + 1) % 8
    return c, node, 'FAIL'


for tag, fn in [('N1_drop_survivor', t_drop), ('N2_node_changed', t_node), ('N3_drop_pair_nogoods', t_nogoods),
                ('N4_target_T', t_target), ('N5_drop_image', t_image), ('N6_stored_untied_changed', t_untied),
                ('N7_chain_or_leaf_tampered', t_chain), ('N8_piece_split_moved', t_split), ('N9_semi_witness_g', t_witness)]:
    tests.append((tag, fn))
for tag, fn in tests:
    if only and tag not in only:
        continue
    r = fn()
    if r is None:
        print(json.dumps(dict(test=tag, skipped=True))); continue
    run(tag, *r)
json.dump(res, open(outf, 'w'), indent=1)
print(json.dumps(dict(n=len(res), ok=sum(r['ok'] for r in res))))
