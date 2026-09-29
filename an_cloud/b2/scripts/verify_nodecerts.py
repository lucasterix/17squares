"""For every OK g10 node certificate from runs/g10_nodetest.jsonl: (1) independent chain checker check_chain.py (exit 0),
(2) exact two-path containment of the bnb2 node in the certificate box (g10_contain_exact.py, exit 0),
(3) negative controls: containment with L_min = 4.6198 (older accepted bound) and with the node enlarged to p+0.02 must FAIL
(exit 1); and the chain checker on the certificate with target T+1/100 must FAIL.  Writes runs/nodecert_verify.jsonl."""
import os, sys, json, subprocess
B2 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover'
sys.path.insert(0, B2 + '/scripts')
import nodes_b2 as nb
PYV = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python'
CHK = B2 + '/g10work/check2/check_chain.py'; CON = B2 + '/scripts/g10_contain_exact.py'
B = nb.load_basins()
os.makedirs(B2 + '/runs/g10nodes', exist_ok=True)
out = open(B2 + '/runs/nodecert_verify.jsonl', 'w')
T = nb.T


def run(cmd):
    p = subprocess.run(['nice', '-n', '15'] + cmd, capture_output=True, text=True, cwd=B2 + '/g10work/check2')
    return p.returncode, p.stdout.strip()[-300:]


def nodes_of(spec):
    parts = spec.split(':')
    if parts[0] == 'run':
        rd, nid = parts[1], parts[2]
        root = json.load(open(rd + '/root.json'))
        nodes = {'r': dict(classes=root['classes'])}
        for line in open(rd + '/events.jsonl'):
            e = json.loads(line)
            if e['kind'] == 'node':
                nodes[e['node']['id']] = e['node']
        if nid == 'deepest':
            res = [json.loads(l)['res']['id'] for l in open(rd + '/events.jsonl') if json.loads(l)['kind'] == 'result']
            nid = max(res, key=lambda n: n.count('.'))
        return nodes[nid]['classes'], None
    bn, p, a, sh = parts[1], float(parts[2]), float(parts[3]), parts[4]
    return nb.build_classes(B[bn], p, a, None if sh == 'c' else 'half', 1), nb.build_classes(B[bn], p + 0.02, a, None if sh == 'c' else 'half', 1)


seen = set()
for line in open(B2 + '/runs/g10_nodetest.jsonl'):
    r = json.loads(line)
    if not r['ok'] or r['tag'] in seen:
        continue
    seen.add(r['tag'])
    cls, big = nodes_of(r['spec'])
    nf = B2 + '/runs/g10nodes/%s.json' % r['tag']; json.dump(dict(classes=cls), open(nf, 'w'))
    rec = dict(tag=r['tag'], cert=r['cert'])
    rec['check_chain'] = run([PYV, CHK, r['cert']])[0]
    rec['check_chain_NC_target_T+0.01'] = run([PYV, CHK, r['cert'], str(T + nb.F(1, 100))])[0]
    rec['contain'] = run([PYV, CON, nf, r['cert']])
    rec['contain_NC_Lmin_4.6198'] = run([PYV, CON, nf, r['cert'], '46198/10000'])[0]
    if big is not None:
        bf = B2 + '/runs/g10nodes/%s_big.json' % r['tag']; json.dump(dict(classes=big), open(bf, 'w'))
        rec['contain_NC_big'] = run([PYV, CON, bf, r['cert']])[0]
    out.write(json.dumps(rec) + '\n'); out.flush()
    print(rec['tag'], rec['check_chain'], rec['check_chain_NC_target_T+0.01'], rec['contain'][0], rec['contain_NC_Lmin_4.6198'], rec.get('contain_NC_big'), flush=True)
