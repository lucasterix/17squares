"""SN-REDOCK part-1 UNIT TESTS, version unit_tests_v1 (labelled unit tests of this worker's own functions only).

NOT Stage 0, NOT smoke, NOT Stage P: no integration control is executed here and no result of these tests is a
control result.  Budget: the whole part-1 unit testing is capped at 2 CPU-min; this runner measures its own CPU and the
CPU of every subprocess it starts (Windows job accounting) and writes unit_tests/UNIT_TESTS_v1.json.
All scratch output goes to unit_tests/tmp/ (git-ignored).  Refuses to run once prereg.json exists (the result file is
pinned there).
usage: python unit_tests_v1.py
"""
import json, math, os, subprocess, sys, time, traceback
sys.dont_write_bytecode = True
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sn_classify_v1 as C  # noqa: E402
import sn_exact_expand_v1 as X  # noqa: E402
import winjob_v1 as W  # noqa: E402
import pilot_controller_v1 as P  # noqa: E402

TMP = os.path.join(HERE, 'unit_tests', 'tmp')
JOB = W.Job(active_limit=2)
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')


def run(args):
    p = JOB.spawn(args, cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=ENV)
    o, e = p.communicate()
    if p.returncode != 0:
        raise RuntimeError(e.decode()[-1500:])
    return o.decode()


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=1)


def e1v():
    return C.exact_rows(json.load(open(os.path.join(HERE, 'inputs', 'e1_rational_at_V.json'))))


def u1_classify():
    ok = C.tilt_exceeds_exact(F(3, 5), F(4, 5)) is True and C.tilt_exceeds_exact(F(1), F(0)) is False
    for t, want in ((F(1, 127), True), (F(1, 129), False)):   # sin(2 atan t) = 2t/(1+t^2) ~ 2t vs 1/64
        c, s = X.rational_rotation(t)
        ok = ok and C.tilt_exceeds_exact(c, s) is want
    L, rows = e1v()
    cl = C.classify_exact(rows)
    return ok and cl['k'] == 7 and cl['components'] == [[0, 3, 4, 5, 7, 8, 13], [1], [2, 6, 9, 15], [10], [11, 12, 16], [14]], {'k_E1V': cl['k']}


def u2_duplicates():
    L, rows = e1v()
    Lf = float(L)
    A = [(float(x), float(y), math.atan2(float(s), float(c))) for (x, y, c, s) in rows]
    B = [(Lf - x, y, -t) for (x, y, t) in A][::-1]          # container mirror + label reversal
    Cc = list(A)
    Cc[5] = (A[5][0] + 0.01, A[5][1], A[5][2])
    D = [(x, y, t + math.pi / 2) for (x, y, t) in A]
    r1 = C.same_packing(B, Lf, A, Lf)
    r2 = C.same_packing(Cc, Lf, A, Lf)
    r3 = C.same_packing(D, Lf, A, Lf)
    ok = r1[0] == 'same' and r2[0] == 'different' and r3[0] == 'same' and C.same_start(A, D) and not C.same_start(A, Cc)
    return ok, {'mirror': r1, 'shifted': r2, 'quarter_turn_frames': r3}


def u3_exact_expand():
    n, groups = X.load_pieces_exact(os.path.join(HERE, 'pieces_E1V_v1.json'))
    L, rows = e1v()
    ident = X.expand(n, groups, [(g['gx'], g['gy'], F(1), F(0), 0) for g in groups])
    ok = all(tuple(ident[i]) == tuple(rows[i]) for i in range(n))
    for d in range(8):
        a = X.d4_apply(F(3), F(7), d)
        ok = ok and a[0] ** 2 + a[1] ** 2 == 58
    ok = ok and X.d4_apply(*X.d4_apply(F(3), F(7), 4), 4) == (3, 7)
    return ok, {'identity_reproduces_E1V_exactly': ok}


def u4_engine():
    n, groups = X.load_pieces_exact(os.path.join(HERE, 'pieces_E1V_v1.json'))
    t = F(1, 3)
    c, s = X.rational_rotation(t)
    prm = [(F(float(g['gx']) + 0.01 * q), F(float(g['gy'])), c, s, 5 if q % 2 else 0) for q, g in enumerate(groups)]
    spec = {'pieces': 'pieces_E1V_v1.json', 'L': '4.675599',
            'cases': [{'p': sum([[repr(float(X_)), repr(float(Y_)), repr(2 * math.atan(float(t)))] for (X_, Y_, _, _, _) in prm], []),
                       'd': [d for (*_, d) in prm]}]}
    sp, op = os.path.join(TMP, 'u4_in.json'), os.path.join(TMP, 'u4_out.json')
    dump(sp, spec)
    run(['node', 'sn_redock_v1.js', 'expand', sp, op])
    r = json.load(open(op))['results'][0]
    ex = X.expand(n, groups, prm)
    err = max(max(abs(float(r['expanded'][i][0]) - float(ex[i][0])), abs(float(r['expanded'][i][1]) - float(ex[i][1]))) for i in range(n))
    bits = r['E_engine_grad_hex'] == r['E_engine_nograd_hex']
    # gradient vs central differences at this overlapping pose (engine functions, float)
    js = ("const m=require('./sn_redock_v1.js');const P=m.loadPieces('pieces_E1V_v1.json');const R=m.makeRigid(P,4.675599);"
          "const p=Float64Array.from(%s.map(parseFloat));const d=Int32Array.from(%s);const g=new Float64Array(18);R.energy(p,d,g);"
          "let worst=0;for(let k=0;k<18;k++){const h=1e-7;const a=Float64Array.from(p),b=Float64Array.from(p);a[k]+=h;b[k]-=h;"
          "const fd=(R.energy(a,d,null)-R.energy(b,d,null))/(2*h);worst=Math.max(worst,Math.abs(fd-g[k])/(1e-6+Math.abs(g[k])+Math.abs(fd)));}"
          "console.log(JSON.stringify({worst_rel:worst}));") % (json.dumps(spec['cases'][0]['p']), json.dumps(spec['cases'][0]['d']))
    g = json.loads(run(['node', '-e', js]))
    ok = err <= 1e-12 and bits and g['worst_rel'] < 1e-3
    return ok, {'max_pos_err': err, 'energy_bits_grad_vs_nograd_equal': bits, 'E': r['E_engine'], 'gradient_worst_rel_err': g['worst_rel']}


def u5_ledger():
    path = os.path.join(TMP, 'u5_ledger.jsonl')
    if os.path.exists(path):
        os.remove(path)
    lg = P.Ledger(path)
    for k in range(3):
        lg.append({'event': 'test', 'k': k})
    lg.f.close()
    with open(path, 'ab') as f:
        f.write(b'{"event":"partial')           # simulated torn write
    lg2 = P.Ledger(path)
    lg2.append({'event': 'after'})
    lg2.f.close()
    ev, prob, _, torn = P.read_ledger(path)
    ok1 = not prob and torn is None and [e['event'] for e in ev] == ['test', 'test', 'test', 'torn_tail_recorded', 'after']
    raw = open(path, 'rb').read()
    last = raw.rstrip(b'\n').split(b'\n')[-1]
    with open(path, 'wb') as f:                  # complete line without its newline
        f.write(raw[:-1])
    ev2, prob2, _, torn2 = P.read_ledger(path)
    ok2 = not prob2 and torn2 is not None and torn2[0] == 'complete_without_newline' and len(ev2) == 5
    return ok1 and ok2, {'events': [e['event'] for e in ev], 'problems': prob + prob2}


def u6_job():
    j = W.Job(active_limit=2)
    burn = "import time\nt=time.process_time()\nwhile time.process_time()-t<0.2: pass\n"
    parent = "import subprocess,sys\nsubprocess.run([sys.executable,'-c',%r])\n" % burn
    p = j.spawn([sys.executable, '-c', parent], env=ENV)
    p.wait()
    acc = j.accounting()
    two = ("import subprocess,sys\nr=[]\nps=[]\nfor k in range(2):\n  try:\n    ps.append(subprocess.Popen([sys.executable,'-c','import time;time.sleep(0.5)']));r.append('ok')\n"
           "  except OSError as e:\n    r.append(e.winerror)\nfor q in ps: q.wait()\nprint(r)\n")
    j2 = W.Job(active_limit=2)
    p2 = j2.spawn([sys.executable, '-c', two], stdout=subprocess.PIPE, env=ENV)
    o, _ = p2.communicate()
    acc2 = j2.accounting()
    j.close()
    j2.close()
    return acc['cpu_s'] >= 0.15 and o.decode().strip() == "['ok', 1816]", {'grandchild_job_cpu_s': acc['cpu_s'], 'spawn_two': o.decode().strip(),
                                                                           'cpu_s': acc['cpu_s'] + acc2['cpu_s']}


def u7_admission():
    job = {'id': 'UT7', 'stage': 'unit_test', 'arm': 'P1', 'index': 0, 'seedA': 9002, 'seedB': 0, 'seed_source': 'unit test',
           'pieces': 'pieces_E1V_v1.json', 'L': '4.675599', 'caps': {'max_evals': 20000, 'max_steps': 20, 'max_local_iter': 500}}
    jp, rp = os.path.join(TMP, 'u7_job.json'), os.path.join(TMP, 'u7_rec.json')
    dump(jp, job)
    if os.path.exists(rp):
        os.remove(rp)
    run(['node', 'sn_redock_v1.js', 'start', jp, rp])
    out = run([sys.executable, 'sn_admit_v1.py', rp, os.path.join(TMP, 'u7_adm')])
    d = json.loads(out.strip().splitlines()[-1])
    return d['decision'] == 'SUCCESS' and d['k_exact'] is not None, d


def u8_formula():
    rule = {'n_starts': 200, 'max_evals_ceiling': 200000, 'max_steps_ceiling': 200, 'max_local_iter': 1000, 'admission_factor': 2.0,
            'use_fraction': 0.9, 'elapsed_fraction': 0.9, 'min_evals_to_run': 1000}
    a = P.compute_final_limits(rule, 5e-6, 0.1, 1.0, 100.0, 200.0)
    b = P.compute_final_limits(rule, 1e-3, 0.1, 1.0, 100.0, 200.0)
    c = P.compute_final_limits(rule, 5e-6, 0.1, 10.0, 100.0, 200.0)
    ok = (a['max_evals'] == 200000 and a['max_steps'] == 200 and b['max_evals'] < 200000 and b['max_steps'] < 200 and b['stageP_run']
          and c['max_evals'] == 0 and not c['stageP_run'])
    return ok, {'a': a, 'b': b, 'c': c}


def u9_counts():
    starts = [{'id': 'P1-000', 'arm': 'P1'}, {'id': 'P2-000', 'arm': 'P2'}, {'id': 'P1-001', 'arm': 'P1'}, {'id': 'P2-001', 'arm': 'P2'}]
    ev = [{'stage': 's', 'event': 'start_begin', 'id': 'P1-000'}, {'stage': 's', 'event': 'start_end', 'id': 'P1-000', 'outcome': 'SUCCESS'},
          {'stage': 's', 'event': 'start_begin', 'id': 'P2-000'}, {'stage': 's', 'event': 'start_end', 'id': 'P2-000', 'outcome': 'FAILURE'},
          {'stage': 's', 'event': 'start_begin', 'id': 'P1-001'}, {'stage': 's', 'event': 'start_end', 'id': 'P1-001', 'outcome': 'SUCCESS',
                                                                     'duplicate_of': {'of': 'P1-000'}}]
    c = P.stratum_counts(ev, 's', starts, [{'id': 'P2-001'}])
    g = P.gate(c, {'P1': 2, 'P2': 1})
    ok = (c['P1']['success'] == 2 and c['P1']['success_distinct'] == 1 and c['P1']['success_packing_duplicate'] == 1 and
          c['P2']['failure'] == 1 and c['P2']['unrun'] == 1 and g == {'P1': 'PASS', 'P2': 'INCOMPLETE'})
    return ok, {'counts': c, 'gate': g}


def main():
    if os.path.exists(os.path.join(HERE, 'prereg.json')):
        raise SystemExit('prereg.json exists: UNIT_TESTS_v1.json is pinned; do not rerun')
    os.makedirs(TMP, exist_ok=True)
    t0 = time.process_time()
    w0 = time.monotonic()
    res = []
    for fn in (u1_classify, u2_duplicates, u3_exact_expand, u4_engine, u5_ledger, u6_job, u7_admission, u8_formula, u9_counts):
        try:
            ok, info = fn()
        except Exception:
            ok, info = False, {'error': traceback.format_exc()[-2000:]}
        res.append({'test': fn.__name__, 'PASS': bool(ok), 'info': info})
        print(fn.__name__, 'PASS' if ok else 'FAIL')
    u6 = next(r for r in res if r['test'] == 'u6_job')['info'].get('cpu_s', 0.0)
    cpu = time.process_time() + JOB.cpu_seconds() + u6
    out = {'label': 'UNIT TESTS of snredock part-1 functions (not Stage 0, not smoke, not Stage P; no control result)',
           'tool': 'unit_tests_v1.py', 'tests': res, 'ALL_PASS': all(r['PASS'] for r in res),
           'cpu_s_this_run_including_subprocesses': cpu, 'wall_s': time.monotonic() - w0,
           'note': 'earlier ad-hoc part-1 unit checks (before this runner existed) are listed in checkpoint.json unit_test_log'}
    p = os.path.join(HERE, 'unit_tests', 'UNIT_TESTS_v1.json')
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(json.dumps({'ALL_PASS': out['ALL_PASS'], 'cpu_s': cpu}))
    return 0 if out['ALL_PASS'] else 1


if __name__ == '__main__':
    sys.exit(main())
