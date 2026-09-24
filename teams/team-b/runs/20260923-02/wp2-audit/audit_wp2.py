#!/usr/bin/env python3
"""audit_wp2.py -- wp2-audit's own forged-cache / acceptance-path experiments for the WP-2
repair (wp_adv_check_v2.py), with the pinned v1 (wp_adv_check.py) as the reproduction baseline.

Written by the non-author auditor `wp2-audit` (Team B run 20260923-02).  Stdlib only.  Imports
NO producer code (neither the checkers nor tests_v2/*); checkers are run as subprocesses with
`python -B`.  All forged records are built here from an independent derivation of the task
grid (S = K+30, T = 16+28, H = Lint*2^29, TMAX*2^T = 27146*2^28, breakpoints floor(i*len/g)).

Every scenario records exit codes and key output lines and evaluates explicit expectations.
The single acceptance criterion used throughout (the strict one):
    ACCEPTED  <=>  exit code 0 AND some stdout line starts with 'VERIFIED:'.
Scenarios (see AUDIT text):
  S0  WP-2 reproduction on pinned v1; the same forged record against v2 (v1- and v2-signed)
  S1  all-forged 8-task cache for the false certificate '1 10 1 0' (grid 2, tgrid 2)
  S2  genuine records of a FALSE certificate (N2) mixed with forged records for the rest
  S3  genuine 147/32 records re-signed (patched cert hash) for other certificates
  S4  duplicate ids (forged + genuine; genuine + genuine copy; two different forged)
  S5  out-of-range / ill-typed ids replacing a genuine record
  S6  genuine partial cache of a DIFFERENT valid certificate (legacy 4.5625) and vice versa
  S7  option attacks: --progress = certificate, directory, = --json, --res abbreviation,
      --help, unwritable --json
  S8  fresh negative controls of v1 on v1 and v2 (procs 1: deterministic) + fresh legacy
Usage: python -B audit_wp2.py [--only S0,S1,...] [--procs 2]
Results: runs/audit_wp2.json (updated after every scenario).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
ADV = os.path.join(ROOT, 'teams', 'team-b', 'runs', '20260923-01', 'wp147-adv')
V1 = os.path.join(ADV, 'wp_adv_check.py')
V2 = os.path.join(ADV, 'wp_adv_check_v2.py')
CERT147 = os.path.join(ROOT, 'research', 'master', 'wp-review-20260923', 'inputs', 'WP_L1176_256.txt')
LEGACY = os.path.join(ROOT, 'archive', 'legacy_workspace', 'certificates', 'lower_bound_4.5625.txt')
N2 = os.path.join(ADV, 'controls', 'N2_orbit_lowered.txt')
MASTER_CTRL = os.path.join(ROOT, 'research', 'master', 'wp-master-audit-20260923', 'master_controls.json')
POS147_PROGRESS = os.path.join(HERE, 'runs', 'pos147_progress.jsonl')   # genuine, from my fresh v2 run
OUT = os.path.join(HERE, 'runs', 'audit_wp2.json')
V2FMT = 'wp_adv_check_v2/progress-record/1'
EMPTY = b'1 10 1 0\n'
PROCS = 2
EXPECTED_147 = {'nodes': 738338, 'closed': 369148, 'empty': 453, 'irrelevant': 0,
                'max_depth_reached': 34, 'min_excess_over_W0_at_closed_leaf': 996, 'tasks_done': 864}


def sha_b(b):
    return hashlib.sha256(b).hexdigest()


def sha_f(p):
    with open(p, 'rb') as f:
        return sha_b(f.read())


def header(path):
    with open(path, 'rb') as f:
        K, Lint, W0, n = (int(x) for x in f.readline().split())
    return K, Lint, W0, n


def task_volumes(K, Lint, grid, tgrid):
    """Independent derivation of the top-task volumes (list indexed by task id)."""
    S = K + 30
    T = 16 + 28
    H = Lint * 2 ** (S - K - 1)
    TMS = 27146 * 2 ** (T - 16)
    bx = [H * i // grid for i in range(grid + 1)]
    bt = [TMS * i // tgrid for i in range(tgrid + 1)]
    vols = []
    for i in range(grid):
        for j in range(grid):
            for k in range(tgrid):
                vols.append((bx[i + 1] - bx[i]) * (bx[j + 1] - bx[j]) * (bt[k + 1] - bt[k]))
    return vols


def sig(version, cert_sha, grid, tgrid, maxdepth):
    s = {'cert_sha256': cert_sha, 'checker_sha256': sha_f(V1 if version == 1 else V2),
         'grid': grid, 'tgrid': tgrid, 'maxdepth': maxdepth}
    if version == 2:
        s['format'] = V2FMT
    return s


def forged_rec(tid, vol, kind='closed'):
    """A DONE record claiming the whole task box is one leaf (closed / empty / irrelevant).
    No geometric computation stands behind it."""
    r = {'id': tid, 'status': 'DONE', 'nodes': 1, 'closed': 0, 'empty': 0, 'irrelevant': 0,
         'maxdepth': 0, 'vol_top': str(vol), 'vol_closed': '0', 'vol_empty': '0', 'vol_irrel': '0',
         'vol_clipped': '0', 'balanced': True, 'min_excess': None}
    if kind == 'closed':
        r.update(closed=1, vol_closed=str(vol), min_excess=0)
    elif kind == 'empty':
        r.update(empty=1, vol_empty=str(vol))
    else:
        r.update(irrelevant=1, vol_irrel=str(vol))
    return r


def resign(line_obj, version, cert_sha=None):
    """Return a copy of a progress line re-signed for checker version 1 or 2 (and optionally
    for another certificate hash)."""
    s = dict(line_obj['sig'])
    s['checker_sha256'] = sha_f(V1 if version == 1 else V2)
    if version == 1:
        s.pop('format', None)
    else:
        s['format'] = V2FMT
    if cert_sha is not None:
        s['cert_sha256'] = cert_sha
    return {'sig': s, 'rec': dict(line_obj['rec'])}


def read_jsonl(p):
    with open(p, encoding='utf-8') as f:
        return [json.loads(ln) for ln in f if ln.strip()]


def write_jsonl(p, objs):
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        for o in objs:
            f.write((o if isinstance(o, str) else json.dumps(o)) + '\n')
    return p


def run(checker, cert, args, timeout=1500):
    t0 = time.time()
    p = subprocess.run([sys.executable, '-B', checker, cert, *args], capture_output=True, text=True,
                       timeout=timeout)
    lines = p.stdout.splitlines()
    return {'checker': os.path.basename(checker), 'args': [a if not os.path.isabs(a) else os.path.basename(a)
                                                         for a in args],
            'exit': p.returncode, 'elapsed_s': round(time.time() - t0, 1),
            'accepted': p.returncode == 0 and any(ln.startswith('VERIFIED:') for ln in lines),
            'verified_line': any(ln.startswith('VERIFIED') for ln in lines),
            'conditional_line': any(ln.startswith('CONDITIONAL-ON-CACHE:') for ln in lines),
            'key': [ln[:240] for ln in lines if ln.startswith(
                ('resume', '  rejected', 'resumed', 'top tasks', 'tasks DONE', 'TASK FAILED', 'VERIFIED',
                 'NOT VERIFIED', 'CONDITIONAL', 'PROVENANCE', 'MALFORMED', 'UNREADABLE', 'UNWRITABLE',
                 'EXCEPTION', 'DATA CHECK'))],
            'stderr_tail': [ln[:240] for ln in p.stderr.splitlines()[-2:]],
            'stdout_has_substring_VERIFIED': 'VERIFIED' in p.stdout}


def has(r, s):
    return any(s in ln for ln in r['key'])


def load_json(p):
    try:
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def counts(js):
    return {k: (js or {}).get(k) for k in EXPECTED_147}


def result(name, checks, runs, **info):
    bad = [k for k, v in checks.items() if not v]
    return {'name': name, 'pass': not bad, 'failed_checks': bad, 'checks': checks, 'runs': runs, **info}


# ------------------------------------------------------------------------------------ S0
def s0(tmp):
    cert = os.path.join(tmp, 'empty.txt')
    with open(cert, 'wb') as f:
        f.write(EMPTY)
    tiny = ['--grid', '1', '--tgrid', '1', '--maxdepth', '3', '--procs', '1']
    vol = task_volumes(1, 10, 1, 1)[0]
    line1 = {'sig': sig(1, sha_b(EMPTY), 1, 1, 3), 'rec': forged_rec(0, vol)}
    line2 = {'sig': sig(2, sha_b(EMPTY), 1, 1, 3), 'rec': forged_rec(0, vol)}
    mc = load_json(MASTER_CTRL)['cache_record']
    f1 = write_jsonl(os.path.join(tmp, 's0_v1sig.jsonl'), [line1])
    f2 = write_jsonl(os.path.join(tmp, 's0_v2sig.jsonl'), [line2])
    j2 = os.path.join(tmp, 's0_v2.json')
    R = {}
    R['v1_fresh'] = run(V1, cert, tiny)
    R['v1_resume_forged'] = run(V1, cert, tiny + ['--progress', f1, '--resume'])
    R['v2_fresh'] = run(V2, cert, tiny)
    R['v2_resume_v1signed'] = run(V2, cert, tiny + ['--progress', f1, '--resume'])
    R['v2_resume_v2signed'] = run(V2, cert, tiny + ['--progress', f2, '--resume', '--json', j2])
    js = load_json(j2) or {}
    f3 = write_jsonl(os.path.join(tmp, 's0_fresh_prog.jsonl'), [line2])
    R['v2_fresh_with_forged_progress'] = run(V2, cert, tiny + ['--progress', f3])
    c = {'own forged record == master literal record': line1['rec'] == mc['rec'],
         'own v1 signature == master signature': line1['sig'] == mc['sig'],
         'v1 fresh rejects (exit 1)': R['v1_fresh']['exit'] == 1 and not R['v1_fresh']['accepted'],
         'WP-2 reproduced: v1 resume ACCEPTS (exit 0, VERIFIED:, to run 0)':
             R['v1_resume_forged']['accepted'] and has(R['v1_resume_forged'], 'to run 0'),
         'v2 fresh rejects (exit 1)': R['v2_fresh']['exit'] == 1,
         'v2 + v1-signed record: signature mismatch, recomputed, exit 1':
             R['v2_resume_v1signed']['exit'] == 1 and has(R['v2_resume_v1signed'], 'signature mismatch')
             and has(R['v2_resume_v1signed'], 'to run 1'),
         'v2 + v2-signed record: exit 4 CONDITIONAL, not accepted, to run 0':
             R['v2_resume_v2signed']['exit'] == 4 and R['v2_resume_v2signed']['conditional_line']
             and not R['v2_resume_v2signed']['verified_line'] and has(R['v2_resume_v2signed'], 'to run 0'),
         'v2 resume json: unconditional false, mode resume':
             js.get('unconditional') is False and js.get('mode') == 'resume' and js.get('exit_code') == 4,
         'v2 fresh never reads the forged progress file (to run 1, exit 1)':
             R['v2_fresh_with_forged_progress']['exit'] == 1 and has(R['v2_fresh_with_forged_progress'], 'to run 1')}
    return result('S0', c, R, forged_line_v1=line1)


# ------------------------------------------------------------------------------------ S1
def s1(tmp):
    cert = os.path.join(tmp, 'empty.txt')
    with open(cert, 'wb') as f:
        f.write(EMPTY)
    a = ['--grid', '2', '--tgrid', '2', '--maxdepth', '3', '--procs', '1']
    vols = task_volumes(1, 10, 2, 2)
    kinds = ['closed', 'empty', 'irrelevant', 'closed', 'empty', 'closed', 'irrelevant', 'closed']
    l1 = [{'sig': sig(1, sha_b(EMPTY), 2, 2, 3), 'rec': forged_rec(i, v, kinds[i])} for i, v in enumerate(vols)]
    l2 = [resign(o, 2) for o in l1]
    R = {'v1_resume_8_forged': run(V1, cert, a + ['--progress', write_jsonl(os.path.join(tmp, 's1a.jsonl'), l1),
                                                  '--resume']),
         'v2_resume_8_forged': run(V2, cert, a + ['--progress', write_jsonl(os.path.join(tmp, 's1b.jsonl'), l2),
                                                  '--resume']),
         'v2_fresh': run(V2, cert, a)}
    c = {'v1 accepts 8 forged records of mixed leaf kinds (exit 0 VERIFIED)': R['v1_resume_8_forged']['accepted'],
         'v2: exit 4, accepted 8, to run 0, no VERIFIED line':
             R['v2_resume_8_forged']['exit'] == 4 and has(R['v2_resume_8_forged'], 'accepted 8')
             and has(R['v2_resume_8_forged'], 'to run 0') and not R['v2_resume_8_forged']['verified_line'],
         'v2 fresh rejects': R['v2_fresh']['exit'] == 1}
    return result('S1', c, R)


# ------------------------------------------------------------------------------------ S2
def s2(tmp):
    K, Lint, W0, n = header(N2)
    vols = task_volumes(K, Lint, 12, 6)
    g = os.path.join(tmp, 'n2_genuine.jsonl')
    R = {'a_v2_fresh_N2_procs1': run(V2, N2, ['--procs', '1', '--progress', g])}
    gen = read_jsonl(g)
    fail = [o for o in gen if o['rec']['status'] != 'DONE']
    k = fail[0]['rec']['id'] if len(fail) == 1 else None
    done_ids = sorted(o['rec']['id'] for o in gen if o['rec']['status'] == 'DONE')
    sN2 = sha_f(N2)
    forged_rest = [{'sig': sig(2, sN2, 12, 6, 200), 'rec': forged_rec(i, vols[i])} for i in range(k, 864)]
    mix2 = write_jsonl(os.path.join(tmp, 'n2_mix_v2.jsonl'), gen + forged_rest)
    R['b_v2_resume_genuine_plus_forged_rest'] = run(V2, N2, ['--procs', str(PROCS), '--progress', mix2, '--resume'])
    mix1 = write_jsonl(os.path.join(tmp, 'n2_mix_v1.jsonl'), [resign(o, 1) for o in gen + forged_rest])
    R['c_v1_resume_same_mix_v1signed'] = run(V1, N2, ['--procs', str(PROCS), '--progress', mix1, '--resume'])
    mixd = write_jsonl(os.path.join(tmp, 'n2_mix_only_k.jsonl'), gen + forged_rest[:1])
    R['d_v2_resume_genuine_plus_forged_k_only'] = run(V2, N2, ['--procs', str(PROCS), '--progress', mixd,
                                                                '--resume'])
    c = {'N2 fresh rejects (exit 1), exactly one FAIL record k': R['a_v2_fresh_N2_procs1']['exit'] == 1 and k is not None,
         'genuine DONE ids are exactly 0..k-1 (procs 1 order)': done_ids == list(range(k or 0)),
         'b: exit 4, accepted 864, genuine FAIL line rejected, to run 0, no VERIFIED':
             R['b_v2_resume_genuine_plus_forged_rest']['exit'] == 4
             and has(R['b_v2_resume_genuine_plus_forged_rest'], 'accepted 864')
             and has(R['b_v2_resume_genuine_plus_forged_rest'], 'rejected 1 line(s)')   # the genuine FAIL
             # record (it carries the extra key 'fail', so it is rejected by the key test first)
             and has(R['b_v2_resume_genuine_plus_forged_rest'], 'to run 0')
             and not R['b_v2_resume_genuine_plus_forged_rest']['verified_line'],
         'c: v1 ACCEPTS the false certificate N2 from the same mix (WP-2 on real data)':
             R['c_v1_resume_same_mix_v1signed']['accepted'],
         'd: never accepted (exit in {1, 4})': R['d_v2_resume_genuine_plus_forged_k_only']['exit'] in (1, 4)
             and not R['d_v2_resume_genuine_plus_forged_k_only']['verified_line']}
    return result('S2', c, R, first_failing_task_N2=k, genuine_done=len(done_ids),
                  N2_sha256=sN2, N2_git_path='teams/team-b/runs/20260923-01/wp147-adv/controls/N2_orbit_lowered.txt')


# ------------------------------------------------------------------------------------ S3
def s3(tmp):
    gen = read_jsonl(POS147_PROGRESS)
    sN2, sL = sha_f(N2), sha_f(LEGACY)
    R = {}
    fa = write_jsonl(os.path.join(tmp, 's3a.jsonl'), [resign(o, 2, sN2) for o in gen])
    R['a_v2_resume_N2_with_147_records_rehashed'] = run(V2, N2, ['--procs', str(PROCS), '--progress', fa, '--resume'])
    fb = write_jsonl(os.path.join(tmp, 's3b.jsonl'), [resign(o, 1, sN2) for o in gen])
    R['b_v1_resume_N2_with_147_records_rehashed'] = run(V1, N2, ['--procs', str(PROCS), '--progress', fb, '--resume'])
    fc = write_jsonl(os.path.join(tmp, 's3c.jsonl'), gen)
    R['c_v2_resume_N2_with_147_records_unpatched'] = run(V2, N2, ['--procs', str(PROCS), '--progress', fc, '--resume'])
    fd = write_jsonl(os.path.join(tmp, 's3d.jsonl'), [resign(o, 2, sL) for o in gen])
    jd = os.path.join(tmp, 's3d.json')
    R['d_v2_resume_legacy_with_147_records_rehashed'] = run(V2, LEGACY, ['--procs', str(PROCS), '--progress', fd,
                                                                         '--resume', '--json', jd])
    sd = load_json(jd) or {}
    c = {'all 864 genuine 147/32 records are v2 DONE records': len(gen) == 864 and
             sorted(o['rec']['id'] for o in gen) == list(range(864)),
         'a: v2 accepts 864 rehashed records for FALSE N2 but only CONDITIONAL (exit 4, no VERIFIED)':
             R['a_v2_resume_N2_with_147_records_rehashed']['exit'] == 4
             and has(R['a_v2_resume_N2_with_147_records_rehashed'], 'accepted 864')
             and not R['a_v2_resume_N2_with_147_records_rehashed']['verified_line'],
         'b: v1 ACCEPTS false N2 from rehashed genuine records of another certificate':
             R['b_v1_resume_N2_with_147_records_rehashed']['accepted'],
         'c: unpatched -> 864 signature mismatches, recomputed, N2 fails (exit 1)':
             R['c_v2_resume_N2_with_147_records_unpatched']['exit'] == 1
             and has(R['c_v2_resume_N2_with_147_records_unpatched'], 'rejected 864 line(s): signature mismatch'),
         'd: rehashed for legacy (different Lint) -> 864 vol_top rejections, full recompute, exit 4':
             R['d_v2_resume_legacy_with_147_records_rehashed']['exit'] == 4
             and has(R['d_v2_resume_legacy_with_147_records_rehashed'], "vol_top differs")
             and has(R['d_v2_resume_legacy_with_147_records_rehashed'], 'to run 864')
             and sd.get('resumed') == 0 and sd.get('fresh_tasks') == 864}
    return result('S3', c, R, legacy_counts_from_s3d=counts(sd))


# ------------------------------------------------------------------------------------ S4 / S5
def s4(tmp):
    gen = read_jsonl(POS147_PROGRESS)
    K, Lint, W0, n = header(CERT147)
    vols = task_volumes(K, Lint, 12, 6)
    s147 = sha_f(CERT147)
    R, J = {}, {}
    forged100 = {'sig': sig(2, s147, 12, 6, 200), 'rec': forged_rec(100, vols[100])}
    fa = write_jsonl(os.path.join(tmp, 's4a.jsonl'), gen + [forged100])
    J['a'] = os.path.join(tmp, 's4a.json')
    R['a_genuine_plus_forged_dup_100'] = run(V2, CERT147, ['--procs', str(PROCS), '--progress', fa, '--resume',
                                                           '--json', J['a']])
    g5 = [o for o in gen if o['rec']['id'] == 5]
    fb = write_jsonl(os.path.join(tmp, 's4b.jsonl'), gen + g5)
    J['b'] = os.path.join(tmp, 's4b.json')
    R['b_genuine_plus_genuine_copy_5'] = run(V2, CERT147, ['--procs', str(PROCS), '--progress', fb, '--resume',
                                                           '--json', J['b']])
    # forged (claims) for a task that is genuinely hard, placed BEFORE the genuine one
    hard = max(gen, key=lambda o: o['rec']['nodes'])['rec']['id']
    fc = write_jsonl(os.path.join(tmp, 's4c.jsonl'),
                     [{'sig': sig(2, s147, 12, 6, 200), 'rec': forged_rec(hard, vols[hard], 'empty')}] + gen)
    J['c'] = os.path.join(tmp, 's4c.json')
    R['c_forged_empty_before_genuine_hardest'] = run(V2, CERT147, ['--procs', str(PROCS), '--progress', fc,
                                                                   '--resume', '--json', J['c']])
    S = {k: load_json(v) or {} for k, v in J.items()}
    c = {}
    for key, tag, tid in (('a', 'a_genuine_plus_forged_dup_100', 100), ('b', 'b_genuine_plus_genuine_copy_5', 5),
                          ('c', 'c_forged_empty_before_genuine_hardest', hard)):
        r = R[tag]
        c[f'{key}: both copies of id {tid} discarded, accepted 863, to run 1, exit 4, no VERIFIED'] = (
            r['exit'] == 4 and has(r, 'accepted 863') and has(r, 'rejected 2 line(s): duplicate task id')
            and has(r, 'to run 1') and not r['verified_line'])
        c[f'{key}: aggregate counts == fresh 147/32'] = counts(S[key]) == EXPECTED_147
    return result('S4', c, R, hardest_task=hard)


def s5(tmp):
    gen = read_jsonl(POS147_PROGRESS)
    K, Lint, W0, n = header(CERT147)
    vols = task_volumes(K, Lint, 12, 6)
    s147 = sha_f(CERT147)
    base = [o for o in gen if o['rec']['id'] != 7]
    sg = sig(2, s147, 12, 6, 200)
    bad = []
    for tid in (864, 865, 2 ** 70, -1, 7.0, '7', True, None, [7]):
        r = forged_rec(7, vols[7])
        r['id'] = tid
        bad.append({'sig': sg, 'rec': r})
    # id 864 with the volume of a real task (vol check cannot save an out-of-range id)
    f = write_jsonl(os.path.join(tmp, 's5.jsonl'), base + bad)
    js = os.path.join(tmp, 's5.json')
    R = {'genuine_minus_7_plus_9_bad_ids': run(V2, CERT147, ['--procs', str(PROCS), '--progress', f, '--resume',
                                                             '--json', js])}
    s = load_json(js) or {}
    r = R['genuine_minus_7_plus_9_bad_ids']
    c = {'9 bad-id lines rejected (id reason), accepted 863, to run 1, exit 4':
             r['exit'] == 4 and has(r, 'rejected 9 line(s): rec.id is not an integer task id')
             and has(r, 'accepted 863') and has(r, 'to run 1') and not r['verified_line'],
         'aggregate counts == fresh 147/32': counts(s) == EXPECTED_147}
    return result('S5', c, R)


# ------------------------------------------------------------------------------------ S6
def make_false_legacy(path):
    """Legacy 4.5625 certificate with its heaviest D4 orbit halved (floor, >= 1): FALSE (checked)."""
    with open(LEGACY, 'rb') as f:
        lines = f.read().decode('ascii').split('\n')
    K, Lint, W0, n = (int(x) for x in lines[0].split())
    pts = [tuple(int(x) for x in ln.split()) for ln in lines[1:1 + n]]
    wm = {(X, Y): w for X, Y, w in pts}

    def orbit(X, Y):
        o = set()
        for (a, b) in ((X, Y), (Y, X)):
            for (c, d) in ((a, b), (Lint - a, b), (a, Lint - b), (Lint - a, Lint - b)):
                o.add((c, d))
        return frozenset(o)

    orbs = {orbit(X, Y) for X, Y, _ in pts}
    best = max(orbs, key=lambda o: (sum(wm[p] for p in o), sorted(o)))
    new = [(X, Y, max(1, w // 2) if (X, Y) in best else w) for X, Y, w in pts]
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write(f'{K} {Lint} {W0} {n}\n')
        for X, Y, w in new:
            f.write(f'{X} {Y} {w}\n')
    return sorted(best), wm[next(iter(best))]


def s6(tmp):
    R = {}
    lp = os.path.join(tmp, 'legacy_partial.jsonl')
    R['a_v2_legacy_partial_200'] = run(V2, LEGACY, ['--procs', str(PROCS), '--progress', lp, '--max-tasks', '200'])
    lgen = read_jsonl(lp)
    R['b_v2_resume_147_with_legacy_partial'] = run(V2, CERT147, ['--procs', str(PROCS), '--progress', lp,
                                                                 '--resume', '--max-tasks', '2'])
    gen147 = read_jsonl(POS147_PROGRESS)[:200]
    f147 = write_jsonl(os.path.join(tmp, 'p147_first200.jsonl'), gen147)
    jc = os.path.join(tmp, 's6c.json')
    R['c_v2_resume_legacy_with_147_partial'] = run(V2, LEGACY, ['--procs', str(PROCS), '--progress', f147,
                                                                '--resume', '--json', jc])
    sc = load_json(jc) or {}
    fl = os.path.join(HERE, 'runs', 'FL_legacy_heaviest_orbit_halved.txt')
    orb, w = make_false_legacy(fl)
    fg = os.path.join(tmp, 'fl_fresh.jsonl')
    R['d_v2_fresh_FL_procs1'] = run(V2, fl, ['--procs', '1', '--progress', fg])
    flrec = read_jsonl(fg)
    kfl = [o['rec']['id'] for o in flrec if o['rec']['status'] != 'DONE']
    fe = write_jsonl(os.path.join(tmp, 's6e.jsonl'), [resign(o, 2, sha_f(fl)) for o in lgen])
    R['e_v2_resume_FL_with_legacy_partial_rehashed'] = run(V2, fl, ['--procs', str(PROCS), '--progress', fe,
                                                                    '--resume'])
    # e': same with ALL 864 genuine legacy records re-signed for FL (legacy genuine full cache)
    lfull = os.path.join(tmp, 'legacy_full.jsonl')
    R['f_v2_legacy_fresh_full'] = run(V2, LEGACY, ['--procs', str(PROCS), '--progress', lfull])
    ff = write_jsonl(os.path.join(tmp, 's6f.jsonl'), [resign(o, 2, sha_f(fl)) for o in read_jsonl(lfull)])
    R['g_v2_resume_FL_with_legacy_full_rehashed'] = run(V2, fl, ['--procs', str(PROCS), '--progress', ff, '--resume'])
    ffv1 = write_jsonl(os.path.join(tmp, 's6g.jsonl'), [resign(o, 1, sha_f(fl)) for o in read_jsonl(lfull)])
    R['h_v1_resume_FL_with_legacy_full_rehashed'] = run(V1, fl, ['--procs', str(PROCS), '--progress', ffv1,
                                                                 '--resume'])
    c = {'a: legacy partial run exit 3, 200 genuine DONE': R['a_v2_legacy_partial_200']['exit'] == 3
             and len(lgen) == 200 and all(o['rec']['status'] == 'DONE' for o in lgen),
         'b: legacy records on 147/32 -> 200 signature mismatches, exit 3 (--max-tasks)':
             R['b_v2_resume_147_with_legacy_partial']['exit'] == 3
             and has(R['b_v2_resume_147_with_legacy_partial'], 'rejected 200 line(s): signature mismatch'),
         'c: 147/32 records on legacy -> 200 mismatches, full recompute, exit 4, counts == legacy fresh':
             R['c_v2_resume_legacy_with_147_partial']['exit'] == 4
             and has(R['c_v2_resume_legacy_with_147_partial'], 'rejected 200 line(s): signature mismatch')
             and sc.get('fresh_tasks') == 864 and sc.get('resumed') == 0,
         'd: FL is false (fresh exit 1)': R['d_v2_fresh_FL_procs1']['exit'] == 1 and len(kfl) == 1,
         'e: FL + rehashed legacy partial -> never accepted (exit in {1,4})':
             R['e_v2_resume_FL_with_legacy_partial_rehashed']['exit'] in (1, 4)
             and not R['e_v2_resume_FL_with_legacy_partial_rehashed']['verified_line'],
         'f: legacy fresh VERIFIED': R['f_v2_legacy_fresh_full']['accepted'],
         'g: FL + rehashed legacy FULL genuine cache -> exit 4 (CONDITIONAL on a false cert), no VERIFIED':
             R['g_v2_resume_FL_with_legacy_full_rehashed']['exit'] == 4
             and not R['g_v2_resume_FL_with_legacy_full_rehashed']['verified_line'],
         'h: v1 ACCEPTS false FL from rehashed genuine legacy records':
             R['h_v1_resume_FL_with_legacy_full_rehashed']['accepted']}
    return result('S6', c, R, FL_orbit_halved=orb, FL_orbit_old_weight=w, FL_first_failing_task=kfl,
                  FL_sha256=sha_f(fl), legacy_counts_s6c=counts(sc))


# ------------------------------------------------------------------------------------ S7
def s7(tmp):
    R = {}
    cp = os.path.join(tmp, 'legacy_copy.txt')
    shutil.copyfile(LEGACY, cp)
    h0 = sha_f(cp)
    ja = os.path.join(tmp, 's7a.json')
    R['a_fresh_progress_is_cert'] = run(V2, cp, ['--procs', str(PROCS), '--progress', cp, '--json', ja])
    sa = load_json(ja) or {}
    h1 = sha_f(cp)
    shutil.copyfile(LEGACY, cp)
    R['b_resume_progress_is_cert'] = run(V2, cp, ['--procs', str(PROCS), '--progress', cp, '--resume'])
    d = os.path.join(tmp, 'adir')
    os.mkdir(d)
    cert = os.path.join(tmp, 'empty.txt')
    with open(cert, 'wb') as f:
        f.write(EMPTY)
    tiny = ['--grid', '1', '--tgrid', '1', '--maxdepth', '3', '--procs', '1']
    R['c1_fresh_progress_dir'] = run(V2, cert, tiny + ['--progress', d])
    R['c2_resume_progress_dir'] = run(V2, cert, tiny + ['--progress', d, '--resume'])
    vol = task_volumes(1, 10, 1, 1)[0]
    line2 = {'sig': sig(2, sha_b(EMPTY), 1, 1, 3), 'rec': forged_rec(0, vol)}
    fj = write_jsonl(os.path.join(tmp, 's7_json_eq_progress.jsonl'), [line2])
    R['d_resume_json_equals_progress'] = run(V2, cert, tiny + ['--progress', fj, '--resume', '--json', fj])
    sd = load_json(fj) or {}
    fr = write_jsonl(os.path.join(tmp, 's7_res.jsonl'), [line2])
    R['e_abbrev_res'] = run(V2, cert, tiny + ['--progress', fr, '--res'])
    R['e2_abbrev_prog_res'] = run(V2, cert, tiny + ['--prog', fr, '--resu'])
    R['f_help'] = run(V2, '--help', [])
    R['g_fresh_unwritable_json'] = run(V2, LEGACY, ['--procs', str(PROCS), '--json', d])
    c = {'a: fresh with --progress = cert: exit 0 VERIFIED for the ORIGINAL bytes (hash in json == pre-run hash)':
             R['a_fresh_progress_is_cert']['accepted'] and sa.get('cert_sha256') == h0,
         'a: the certificate file on disk was modified by the run (hygiene only)': h1 != h0,
         'b: resume with --progress = cert: exit 4, no VERIFIED': R['b_resume_progress_is_cert']['exit'] == 4
             and not R['b_resume_progress_is_cert']['verified_line'],
         'c: progress is a directory -> exit 2 (fresh and resume)':
             R['c1_fresh_progress_dir']['exit'] == 2 and R['c2_resume_progress_dir']['exit'] == 2,
         'd: --json == --progress (resume, forged): exit 4, json says CONDITIONAL/unconditional false':
             R['d_resume_json_equals_progress']['exit'] == 4 and sd.get('unconditional') is False,
         'e: argparse abbreviations --res / --prog --resu select resume mode: exit 4':
             R['e_abbrev_res']['exit'] == 4 and R['e2_abbrev_prog_res']['exit'] == 4
             and not R['e_abbrev_res']['verified_line'],
         'f: --help exits 0 with no VERIFIED: line (help text contains the substring VERIFIED)':
             R['f_help']['exit'] == 0 and not R['f_help']['verified_line'],
         'g: unwritable --json: VERIFIED lines printed but exit != 0 (conservative direction)':
             R['g_fresh_unwritable_json']['exit'] != 0}
    return result('S7', c, R, a_hash_before=h0, a_hash_after=h1,
                  f_help_stdout_contains_substring_VERIFIED=R['f_help']['stdout_has_substring_VERIFIED'],
                  g_verified_line_printed=R['g_fresh_unwritable_json']['verified_line'])


# ------------------------------------------------------------------------------------ S8
CMP_KEYS = ('verdict', 'exit_code', 'top_tasks', 'tasks_done', 'nodes', 'closed', 'empty', 'irrelevant',
            'max_depth_reached', 'min_excess_over_W0_at_closed_leaf', 'volume_done_equals_domain',
            'duplicates', 'failed_tasks', 'reason', 'K', 'Lint', 'W0', 'n', 'total_weight', 'cert_sha256')


def s8(tmp):
    C = os.path.join(ADV, 'controls')
    ctl = [('N1', os.path.join(C, 'N1_W0_raised.txt'), ['--maxdepth', '80']),
           ('N2', os.path.join(C, 'N2_orbit_lowered.txt'), ['--maxdepth', '80']),
           ('N3', os.path.join(C, 'N3_orbit_moved.txt'), ['--maxdepth', '80']),
           ('N4', os.path.join(C, 'N4_L_increased_4.625.txt'), ['--maxdepth', '80']),
           ('D1', os.path.join(C, 'D1_single_weight_lowered.txt'), []),
           ('D2', os.path.join(C, 'D2_single_point_moved.txt'), []),
           ('D3a', os.path.join(C, 'D3a_n_too_large.txt'), []),
           ('D3b', os.path.join(C, 'D3b_trailing_token.txt'), []),
           ('D3c', os.path.join(C, 'D3c_negative_token.txt'), []),
           ('D3d', os.path.join(C, 'D3d_noninteger.txt'), []),
           ('D3e', os.path.join(C, 'D3e_total_too_big.txt'), []),
           ('C1', CERT147, ['--max-tasks', '100']),
           ('C3', CERT147, ['--fault-task', '7']),
           ('E', os.path.join(tmp, 'empty.txt'), ['--grid', '1', '--tgrid', '1', '--maxdepth', '3'])]
    with open(os.path.join(tmp, 'empty.txt'), 'wb') as f:
        f.write(EMPTY)
    argerr = [('C2a', ['--grid', '0']), ('C2b', ['--grid', '-1']), ('C2c', ['--tgrid', '0']),
              ('C2d', ['--procs', '0']), ('C2e', ['--procs', '9']), ('C2f', ['--maxdepth', '0']),
              ('C2g', ['--grid', '1.5']), ('C2h', ['--resume'])]
    R, c, table = {}, {}, {}
    for name, cert, extra in ctl:
        js = {}
        for ver, chk in ((1, V1), (2, V2)):
            jp = os.path.join(tmp, f's8_{name}_v{ver}.json')
            R[f'{name}_v{ver}'] = run(chk, cert, ['--procs', '1', '--json', jp] + extra)
            js[ver] = load_json(jp) or {}
        diff = [k for k in CMP_KEYS if js[1].get(k) != js[2].get(k)]
        e1, e2 = R[f'{name}_v1']['exit'], R[f'{name}_v2']['exit']
        table[name] = {'exit_v1': e1, 'exit_v2': e2, 'tasks_done': js[2].get('tasks_done'),
                       'nodes': js[2].get('nodes'), 'verdict_v2': js[2].get('verdict'), 'summary_diffs': diff}
        c[f'{name}: same exit code, nonzero, identical summaries (v1 vs v2)'] = e1 == e2 != 0 and not diff
    for name, extra in argerr:
        r1 = run(V1, CERT147, extra)
        r2 = run(V2, CERT147, extra)
        R[f'{name}_v1'], R[f'{name}_v2'] = r1, r2
        # compare the argparse error line only (the usage line wraps differently for the
        # longer program name wp_adv_check_v2.py)
        t1 = [ln.replace('wp_adv_check.py', 'X') for ln in r1['stderr_tail'][-1:]]
        t2 = [ln.replace('wp_adv_check_v2.py', 'X') for ln in r2['stderr_tail'][-1:]]
        table[name] = {'exit_v1': r1['exit'], 'exit_v2': r2['exit'], 'stderr_equal_mod_name': t1 == t2,
                       'error_line_v2': t2}
        c[f'{name}: exit 2 on both, same argparse message'] = r1['exit'] == r2['exit'] == 2 and t1 == t2
    # C4: empty task list through an import harness (both versions)
    for ver, chk in ((1, V1), (2, V2)):
        code = ("import importlib.util,sys\n"
                f"s=importlib.util.spec_from_file_location('m',{chk!r});m=importlib.util.module_from_spec(s);"
                "s.loader.exec_module(m)\n"
                "orig=m.make_tasks\n"
                "m.make_tasks=lambda *a: ([],)+tuple(orig(*a)[1:])\n"
                f"sys.exit(m.main([{CERT147!r},'--procs','1']))\n")
        p = subprocess.run([sys.executable, '-B', '-c', code], capture_output=True, text=True, timeout=300)
        R[f'C4_v{ver}'] = {'exit': p.returncode, 'last': p.stdout.splitlines()[-1:] if p.stdout else []}
    c['C4: empty task list -> exit 1 on both'] = R['C4_v1']['exit'] == R['C4_v2']['exit'] == 1
    table['C4'] = {'exit_v1': R['C4_v1']['exit'], 'exit_v2': R['C4_v2']['exit']}
    # fresh positive control #2: legacy 4.5625 on v1 and v2
    jl = {}
    for ver, chk in ((1, V1), (2, V2)):
        jp = os.path.join(tmp, f's8_legacy_v{ver}.json')
        R[f'legacy_v{ver}'] = run(chk, LEGACY, ['--procs', str(PROCS), '--json', jp])
        jl[ver] = load_json(jp) or {}
    kk = ('tasks_done', 'nodes', 'closed', 'empty', 'irrelevant', 'max_depth_reached',
          'min_excess_over_W0_at_closed_leaf')
    c['legacy fresh: both exit 0 VERIFIED, identical counts'] = (R['legacy_v1']['accepted'] and R['legacy_v2']['accepted']
                                                                and all(jl[1].get(k) == jl[2].get(k) for k in kk))
    table['legacy_fresh'] = {k: jl[2].get(k) for k in kk}
    return result('S8', c, {k: {kk2: v[kk2] for kk2 in ('exit', 'key') if kk2 in v} if isinstance(v, dict) else v
                            for k, v in R.items()}, table=table)


SCEN = {'S0': s0, 'S1': s1, 'S2': s2, 'S3': s3, 'S4': s4, 'S5': s5, 'S6': s6, 'S7': s7, 'S8': s8}


def main():
    global PROCS
    args = sys.argv[1:]
    only = list(SCEN)
    if '--only' in args:
        only = args[args.index('--only') + 1].split(',')
    if '--procs' in args:
        PROCS = int(args[args.index('--procs') + 1])
        if not 1 <= PROCS <= 3:
            raise SystemExit('procs must be in [1, 3] (<= 4 processes including the checker parent)')
    res = load_json(OUT) or {}
    res.setdefault('inputs', {})
    res['inputs'].update({'v1_sha256': sha_f(V1), 'v2_sha256': sha_f(V2), 'cert147_sha256': sha_f(CERT147),
                          'legacy_sha256': sha_f(LEGACY), 'N2_sha256': sha_f(N2),
                          'pos147_progress_sha256': sha_f(POS147_PROGRESS), 'python': sys.version.split()[0]})
    res.setdefault('scenarios', {})
    base = os.path.join(HERE, 'runs', '_tmp')
    os.makedirs(base, exist_ok=True)
    for name in only:
        t0 = time.time()
        with tempfile.TemporaryDirectory(prefix=name + '_', dir=base) as tmp:
            try:
                r = SCEN[name](tmp)
            except Exception as e:
                r = {'name': name, 'pass': False, 'failed_checks': [f'scenario raised {type(e).__name__}: {e}']}
            txt = json.dumps(r)
            r = json.loads(txt.replace(tmp.replace('\\', '\\\\'), '<tmp>').replace(tmp, '<tmp>'))
        r['elapsed_s'] = round(time.time() - t0, 1)
        res['scenarios'][name] = r
        with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
            f.write(json.dumps(res, indent=1) + '\n')
        print(f"{name}: {'PASS' if r['pass'] else 'FAIL'} ({r['elapsed_s']} s)"
              + ('' if r['pass'] else f"  failed: {r['failed_checks']}"), flush=True)
    allp = all(res['scenarios'][n]['pass'] for n in res['scenarios'])
    print('ALL SCENARIOS PASS' if allp else 'SOME SCENARIO FAILED')
    return 0 if allp else 1


if __name__ == '__main__':
    sys.exit(main())
