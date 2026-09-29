"""Exact certification of FLOAT-excluded single nodes (static crossover), two separate paths:
  A: bnb_certify.py --build/--verify (Python exact rationals, Kleddamag integer sweep with class box)
  B: to_js_untied.py (bnbleaf) + verify_untied.js (independent BigInt replay)
plus negative controls with the SAME integer weights on (NC-E1) the E1 node of the same size and (NC-big) the
node enlarged to (p=0.02, a=0.5): both must FAIL.
Usage: cert_single.py STATIC.jsonl NODE_ID [NODE_ID ...]"""
import os, sys, json, shutil, subprocess, time
B2 = '/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/B/b2-crossover'
sys.path.insert(0, B2 + '/scripts')
import nodes_b2 as nb
PY = os.environ['PY']; CODE = B2 + '/code'


def make_run(rundir, classes, lib_src, lid):
    if os.path.exists(rundir):
        shutil.rmtree(rundir)
    os.makedirs(rundir + '/lib')
    json.dump(dict(classes=classes, res_pos=0.02, res_deg=0.05), open(rundir + '/root.json', 'w'))
    shutil.copy(lib_src, rundir + '/lib/%s.npy' % lid)
    with open(rundir + '/events.jsonl', 'w') as fh:
        fh.write(json.dumps(dict(kind='result', res=dict(id='r', status='excluded_lp', lib=lid))) + '\n')


def run(cmd, log):
    t0 = time.time()
    p = subprocess.run(cmd, cwd=CODE, stdout=open(log, 'w'), stderr=subprocess.STDOUT)
    return p.returncode, time.time() - t0


def path_A(rundir, tag):
    e1, t1 = run([PY, 'bnb_certify.py', rundir, '--build'], rundir + '/build.log')
    e2, t2 = run([PY, 'bnb_certify.py', rundir, '--verify'], rundir + '/verify.log')
    rep = json.load(open(rundir + '/cert/verify_report.json')) if os.path.exists(rundir + '/cert/verify_report.json') else {}
    g = list(rep.get('groups', {}).values())
    return dict(exit_build=e1, exit_verify=e2, secs=t1 + t2, status=rep.get('status'),
                all_pass=g[0]['all_pass'] if g else None, surplus=str(g[0]['min_surplus']) if g else None,
                budget=str(g[0]['budget']) if g else None, cert_sha256=g[0]['sha256'] if g else None)


def path_B(rundir, lid):
    cf = rundir + '/cert/lib_%s.json' % lid; jf = rundir + '/js_in.json'; of = rundir + '/js_out.json'
    e1, t1 = run([PY, 'to_js_untied.py', cf, jf, 'bnbleaf:0'], rundir + '/tojs.log')
    e2, t2 = run(['/opt/homebrew/bin/node', 'verify_untied.js', jf, of], rundir + '/js.log')
    r = json.load(open(of)) if os.path.exists(of) else {}
    return dict(exit_tojs=e1, exit_js=e2, secs=t1 + t2, status=r.get('status'), surplus=r.get('surplus'), budget=r.get('budget_units'))


def main():
    recs = {}
    for line in open(sys.argv[1]):
        r = json.loads(line); recs[r['id']] = r
    out = open(B2 + '/runs/cert_single.jsonl', 'a')
    B = nb.load_basins()
    for nid in sys.argv[2:]:
        r = recs[nid]
        lib = B2 + '/runs/static/lib/%s.npy' % nid
        lid = 'w_' + nid.replace('.', 'p')
        res = dict(id=nid, basin=r['basin'], p=r['p'], a=r['a'], shift=r['shift'])
        rd = B2 + '/runs/cert/%s' % lid
        make_run(rd, r['classes'], lib, lid)
        res['A'] = path_A(rd, 'main'); res['B'] = path_B(rd, lid)
        # negative controls with the same weights
        for tag, cls in (('NC_E1', nb.build_classes(B['E1'], r['p'], r['a'], None, 0)),
                         ('NC_big', nb.build_classes(B[r['basin']], 0.02, 0.5, None, 0))):
            rdn = rd + '_' + tag
            make_run(rdn, cls, lib, lid)
            res[tag] = dict(A=path_A(rdn, tag), B=path_B(rdn, lid))
        out.write(json.dumps(res) + '\n'); out.flush()
        print(json.dumps(res), flush=True)


if __name__ == '__main__':
    main()
