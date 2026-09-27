"""Negative controls with a PERTURBED relaxation (strut bounds P3, P8, P0 all shifted by PZ < 0, which enlarges the
pocket).  Required behaviour:
 (a) FLOAT: the perturbed relaxation has feasible poses (margin > 0) in the window (otherwise the control is void);
 (b) check_window.py --perturb PZ REJECTS the unperturbed window tree (exit 1), in particular the leaves containing
     the feasible poses;
 (c) the checker's claims (every obstacle for the slack pieces containing the feasible slacks, and W) are all FALSE
     on tiny boxes around each feasible configuration: a truly feasible configuration is never certified;
 (d) gen_window.py with PERTURB=PZ cannot close a small box around a feasible pose (exit 2).
Usage: python nc_perturb.py PZ OUTDIR TREE.json theta1 [theta2 ...]"""
import sys, os, json, subprocess, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'float'))
import model_float as mf
import search_window as sw
PY = sys.executable

def main():
    pz = float(sys.argv[1]); outdir = sys.argv[2]; tree = sys.argv[3]; ths = [float(x) for x in sys.argv[4:]]
    os.makedirs(outdir, exist_ok=True)
    mf.PZ = pz
    report = dict(pz=pz, feasible=[], checks={})
    ok_all = True
    # (a) FLOAT feasible poses of the perturbed relaxation
    for th in ths:
        r = sw.run(th, NS=300_000, K=12)
        report['feasible'].append(r)
        print(f"(a) th={th}: perturbed max margin {r['max_margin']:+.5f} pose {np.round(r['pose'], 5)} slacks {np.round(r['slacks'], 5)}",
              flush=True)
    feas = [r for r in report['feasible'] if r['max_margin'] > 1e-4]
    if not feas:
        print("(a) NO feasible pose found: control void"); ok_all = False
    # (b) checker with the perturbation on the unperturbed tree must fail
    r = subprocess.run([PY, os.path.join(HERE, 'check_window.py'), tree, '--theta', '0.45', '0.65', '--perturb', str(pz),
                        '--maxdepth', '6'], capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if 'leaves verified' in l or 'VERIF' in l]
    print("(b) checker --perturb on the original tree: exit", r.returncode, lines)
    report['checks']['b_checker_perturbed_tree'] = dict(exit=r.returncode, lines=lines, as_required=(r.returncode == 1))
    ok_all &= (r.returncode == 1)
    # (c) the checker never certifies tiny boxes around the feasible configurations
    import check_window as cw
    cw.PZ[0] = pz
    eps = 1e-9
    nclaims = 0; ncert = 0
    for fr in feas:
        th = fr['th']; phi, cx, cy = fr['pose']; a, b, d = fr['slacks']
        B = np.array([[[th, th + eps], [phi, phi + eps], [cx, cx + eps], [cy, cy + eps]]])
        T = cw.theta_data(B[:, 0, 0], B[:, 0, 1]); Pp = cw.pose_rel(B, T)
        A_ = (np.array([a]), np.array([a + eps])); B_ = (np.array([b]), np.array([b + eps])); D_ = (np.array([d]), np.array([d + eps]))
        dd = cw.ddict(T, np.array([0]), a=A_, b=B_, dsl=D_)
        claims = {'C': bool(cw.v2.container_out(B, dd, (Pp['cp'], Pp['sp'], Pp['cx'], Pp['cy']))[0])}
        for nm, sl in (('O1', None), ('O15', A_), ('O10', D_), ('H3', A_), ('H8', B_), ('H0', D_), ('BL', A_), ('BH', D_)):
            claims[nm] = bool(cw.claim_ok(nm, Pp, dd, sl)[0])
        claims['W'] = bool(cw.w_rel(Pp, dd, B_)[0])
        nclaims += len(claims); ncert += sum(claims.values())
        print(f"(c) feasible configuration at th={th}: claims certified {[k for k, v in claims.items() if v]} (must be none)")
    report['checks']['c_claims_on_feasible'] = dict(claims=nclaims, certified=ncert, as_required=(ncert == 0))
    ok_all &= (ncert == 0)
    # (d) generator with the perturbation cannot close a small box around a feasible pose
    for fr in feas[:2]:
        th = fr['th']; phi, cx, cy = fr['pose']
        out = os.path.join(outdir, f"gen_perturbed_th{th:.3f}.json")
        env = dict(os.environ, PERTURB=str(pz))
        args = [PY, os.path.join(HERE, 'gen_window.py'), out, str(max(0.45, th - 0.002)), str(min(0.65, th + 0.002)), '200000',
                str(phi - 0.02), str(phi + 0.02), str(cx - 0.02), str(cx + 0.02), str(cy - 0.02), str(cy + 0.02)]
        r = subprocess.run(args, capture_output=True, text=True, env=env)
        tail = r.stdout.strip().splitlines()[-2:]
        print(f"(d) generator PERTURB={pz} around th={th}: exit {r.returncode} {tail}")
        report['checks'][f'd_generator_th{th:.3f}'] = dict(exit=r.returncode, tail=tail, as_required=(r.returncode == 2))
        ok_all &= (r.returncode == 2)
    report['ok'] = bool(ok_all)
    json.dump(report, open(os.path.join(outdir, f'nc_perturb_{pz}.json'), 'w'), indent=1)
    print("NEGATIVE CONTROLS (perturbation) AS REQUIRED" if ok_all else "NEGATIVE CONTROL FAILURE")
    sys.exit(0 if ok_all else 1)

main()
