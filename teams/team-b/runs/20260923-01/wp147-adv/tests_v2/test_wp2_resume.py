#!/usr/bin/env python3
"""test_wp2_resume.py -- regression tests for the WP-2 repair in wp_adv_check_v2.py.

Semantics under test (option (b)): a run with --resume can never print VERIFIED (at best
CONDITIONAL-ON-CACHE, exit 4); a run without --resume never reads the progress file and
prints VERIFIED (exit 0) only if every task record was computed in that invocation.
Every test asserts the exact exit code and the presence/absence of the verdict lines.

FAST tests (44; false certificate '1 10 1 0', WP-2 parameters --grid 1 --tgrid 1 --maxdepth 3):
  forged_resume            exact WP-2 forged record, re-signed for the checker under test
                           -> exit 4 CONDITIONAL-ON-CACHE, never VERIFIED
  forged_fresh             same certificate/parameters without cache -> exit 1
  master_record_resume     the master's literal record (v1 signature) -> rejected, recomputed, exit 1
  fresh_ignores_progress   forged file given via --progress WITHOUT --resume -> not read, exit 1
  resume_negctl_option     forged cache + --max-tasks 0 -> exit 3 (never 0/4)
  resume_requires_progress --resume without --progress -> exit 2
  failrecord_not_resumed   a genuine FAIL record written by a real run is never resumed -> exit 1
  var_*                    one-field corruptions of the forged record (wrong hashes, ids,
                           parameters, counters, volumes, types, syntax, duplicates): each is
                           rejected with its specific reason, the task is recomputed -> exit 1
SLOW tests (true legacy certificate 4.5625, 864 tasks, --procs P):
  genuine_legacy           fresh VERIFIED; real partial run (--max-tasks 300); resume -> exit 4
                           with counts identical to the fresh run; full cache -> exit 4 'to run 0';
                           one tampered genuine record rejected and recomputed; fresh mode with the
                           full cache file -> recomputes everything, VERIFIED exit 0
  resume_missing_file      --resume with a nonexistent progress file -> exit 4 (static rule)
Usage: python tests_v2/test_wp2_resume.py [--checker PATH] [--fast] [--only a,b] [--procs 4]
                                          [--out JSON]
Default checker: ../wp_adv_check_v2.py; default output tests_v2/results/test_wp2_resume.json
(only written for the default checker or with --out).  Exit 0 iff all selected tests pass.
"""
import argparse
import json
import os
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wp2_common as C   # noqa: E402

LEGACY_EXPECTED_FILE = os.path.join(C.TOP, 'runs', 'replay_legacy_4.5625.json')   # pinned v1 fresh run
COUNT_KEYS = ('nodes', 'closed', 'empty', 'irrelevant', 'max_depth_reached',
              'min_excess_over_W0_at_closed_leaf', 'top_tasks', 'tasks_done')


class Ctx:
    def __init__(self, checker, tmp, procs):
        self.checker = checker
        self.tmp = tmp
        self.procs = procs
        self.sha = C.sha256_file(checker)
        self.cert = C.write_bytes(os.path.join(tmp, 'empty.txt'), C.EMPTY_CERT)
        self.n = 0

    def path(self, name):
        self.n += 1
        return os.path.join(self.tmp, f'{self.n:03d}_{name}')

    def tiny(self, *extra):
        return C.TINY + ['--procs', '1'] + list(extra)


def write_lines(path, items):
    with open(path, 'wb') as f:
        for it in items:
            if isinstance(it, bytes):
                b = it
            elif isinstance(it, str):
                b = it.encode('utf-8')
            else:
                b = json.dumps(it).encode('utf-8')
            f.write(b + b'\n')
    return path


def load_json(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def verdict(name, expected, checks, runs, **extra):
    failed = [k for k, v in checks.items() if not v]
    return {'name': name, 'expected': expected, 'pass': not failed, 'failed_checks': failed,
            'runs': {k: C.brief(r) for k, r in runs.items()}, **extra}


# ---------------------------------------------------------------- fast tests
def t_forged_resume(ctx):
    cache = write_lines(ctx.path('forged.jsonl'), [C.forged_wp2_line(ctx.sha)])
    js = ctx.path('forged_resume.json')
    r = C.run(ctx.checker, ctx.cert, ctx.tiny('--progress', cache, '--resume', '--json', js), timeout=120)
    s = load_json(js) or {}
    checks = {'exit_code == 4': r['exit_code'] == 4,
              'no unconditional VERIFIED line': not C.unconditional_verified(r),
              'CONDITIONAL-ON-CACHE line': C.conditional(r),
              'cache record accepted (accepted 1)': 'accepted 1 cached' in r['stdout'],
              'nothing recomputed (to run 0)': 'to run 0' in r['stdout'],
              'json verdict CONDITIONAL': str(s.get('verdict', '')).startswith('CONDITIONAL-ON-CACHE'),
              'json unconditional false': s.get('unconditional') is False,
              'json resumed 1, fresh 0': s.get('resumed') == 1 and s.get('fresh_tasks') == 0}
    return verdict('forged_resume', 'exit 4 CONDITIONAL-ON-CACHE; never VERIFIED', checks, {'resume': r},
                   observed_forged_unconditional_verified=C.unconditional_verified(r) and r['exit_code'] == 0)


def t_forged_fresh(ctx):
    r = C.run(ctx.checker, ctx.cert, ctx.tiny(), timeout=120)
    checks = {'exit_code == 1': r['exit_code'] == 1, 'TASK FAILED': 'TASK FAILED' in r['stdout'],
              'no VERIFIED': not C.unconditional_verified(r), 'no CONDITIONAL': not C.conditional(r)}
    return verdict('forged_fresh', 'exit 1 NOT VERIFIED (task fails geometrically)', checks, {'fresh': r})


def t_master_record_resume(ctx):
    cache = write_lines(ctx.path('master_record.jsonl'), [C.master_record()])
    r = C.run(ctx.checker, ctx.cert, ctx.tiny('--progress', cache, '--resume'), timeout=120)
    checks = {'exit_code == 1': r['exit_code'] == 1, 'accepted 0': 'accepted 0 cached' in r['stdout'],
              'reason signature mismatch': 'signature mismatch' in r['stdout'],
              'task recomputed (to run 1)': 'to run 1' in r['stdout'],
              'no VERIFIED': not C.unconditional_verified(r), 'no CONDITIONAL': not C.conditional(r)}
    return verdict('master_record_resume', 'v1-signed master record rejected; recomputed; exit 1',
                   checks, {'resume': r})


def t_fresh_ignores_progress(ctx):
    line = json.dumps(C.forged_wp2_line(ctx.sha))
    cache = write_lines(ctx.path('forged_fresh_progress.jsonl'), [line])
    r = C.run(ctx.checker, ctx.cert, ctx.tiny('--progress', cache), timeout=120)
    with open(cache, encoding='utf-8') as f:
        after = f.read().splitlines()
    checks = {'exit_code == 1': r['exit_code'] == 1, 'no VERIFIED': not C.unconditional_verified(r),
              'no CONDITIONAL': not C.conditional(r), 'file not read (no resume-mode line)':
              'resume mode' not in r['stdout'] and 'resumed' not in r['stdout'],
              'task computed (to run 1)': 'to run 1' in r['stdout'],
              'progress appended, original line kept': len(after) == 2 and after[0] == line}
    return verdict('fresh_ignores_progress', 'fresh mode never reads --progress; exit 1', checks, {'fresh': r},
                   observed_forged_unconditional_verified=C.unconditional_verified(r) and r['exit_code'] == 0)


def t_resume_negctl_option(ctx):
    cache = write_lines(ctx.path('forged_negctl.jsonl'), [C.forged_wp2_line(ctx.sha)])
    r = C.run(ctx.checker, ctx.cert, ctx.tiny('--progress', cache, '--resume', '--max-tasks', '0'), timeout=120)
    checks = {'exit_code == 3': r['exit_code'] == 3, 'no VERIFIED': not C.unconditional_verified(r),
              'no CONDITIONAL': not C.conditional(r)}
    return verdict('resume_negctl_option', 'exit 3 (negative-control option)', checks, {'resume': r})


def t_resume_requires_progress(ctx):
    r = C.run(ctx.checker, ctx.cert, ctx.tiny('--resume'), timeout=120)
    checks = {'exit_code == 2': r['exit_code'] == 2,
              'argparse message': '--resume requires --progress' in r['stderr'],
              'no VERIFIED': not C.unconditional_verified(r)}
    return verdict('resume_requires_progress', 'exit 2', checks, {'run': r})


def t_failrecord_not_resumed(ctx):
    q = ctx.path('genuine_fail.jsonl')
    r1 = C.run(ctx.checker, ctx.cert, ctx.tiny('--progress', q), timeout=120)
    with open(q, encoding='utf-8') as f:
        recs = [json.loads(ln) for ln in f if ln.strip()]
    r2 = C.run(ctx.checker, ctx.cert, ctx.tiny('--progress', q, '--resume'), timeout=120)
    checks = {'fresh exit 1': r1['exit_code'] == 1,
              'one genuine FAIL record written': len(recs) == 1 and recs[0]['rec']['status'] == 'FAIL',
              'resume exit 1': r2['exit_code'] == 1, 'accepted 0': 'accepted 0 cached' in r2['stdout'],
              'recomputed (to run 1)': 'to run 1' in r2['stdout'],
              'no VERIFIED/CONDITIONAL': not C.unconditional_verified(r2) and not C.conditional(r2)}
    return verdict('failrecord_not_resumed', 'genuine FAIL record never resumed; exit 1', checks,
                   {'fresh_with_progress': r1, 'resume': r2})


def _mut(fn):
    """Variant builder: deep-copy the forged line and apply fn(obj) -> obj."""
    def build(ctx):
        obj = json.loads(json.dumps(C.forged_wp2_line(ctx.sha)))
        out = fn(obj)
        return [out] if not isinstance(out, list) else out
    return build


def _set(path, value):
    def fn(o):
        d = o
        for k in path[:-1]:
            d = d[k]
        d[path[-1]] = value
        return o
    return fn


def _del(path):
    def fn(o):
        d = o
        for k in path[:-1]:
            d = d[k]
        del d[path[-1]]
        return o
    return fn


def _flip_hex(h):
    return h[:-1] + ('0' if h[-1] != '0' else '1')


VOL = C.empty_cert_task_volume()
SIGMM = 'signature mismatch'
VARIANTS = [
    ('var_sig_cert_sha_wrong', _mut(lambda o: _set(('sig', 'cert_sha256'), _flip_hex(o['sig']['cert_sha256']))(o)), SIGMM),
    ('var_sig_checker_sha_wrong', _mut(lambda o: _set(('sig', 'checker_sha256'), _flip_hex(o['sig']['checker_sha256']))(o)), SIGMM),
    ('var_sig_checker_sha_is_v1', _mut(_set(('sig', 'checker_sha256'), C.V1_SHA256)), SIGMM),
    ('var_sig_format_missing', _mut(_del(('sig', 'format'))), SIGMM),
    ('var_sig_grid_2', _mut(_set(('sig', 'grid'), 2)), SIGMM),
    ('var_sig_tgrid_2', _mut(_set(('sig', 'tgrid'), 2)), SIGMM),
    ('var_sig_maxdepth_4', _mut(_set(('sig', 'maxdepth'), 4)), SIGMM),
    ('var_sig_grid_true', _mut(_set(('sig', 'grid'), True)), SIGMM),
    ('var_sig_extra_key', _mut(_set(('sig', 'note'), 'x')), SIGMM),
    ('var_id_out_of_range', _mut(_set(('rec', 'id'), 1)), 'rec.id is not an integer task id'),
    ('var_id_negative', _mut(_set(('rec', 'id'), -1)), 'rec.id is not an integer task id'),
    ('var_id_string', _mut(_set(('rec', 'id'), '0')), 'rec.id is not an integer task id'),
    ('var_id_bool', _mut(_set(('rec', 'id'), True)), 'rec.id is not an integer task id'),
    ('var_id_bool_false', _mut(_set(('rec', 'id'), False)), 'rec.id is not an integer task id'),
    ('var_id_float', _mut(_set(('rec', 'id'), 0.0)), 'rec.id is not an integer task id'),
    ('var_status_FAIL', _mut(_set(('rec', 'status'), 'FAIL')), 'status is not DONE'),
    ('var_rec_extra_key', _mut(_set(('rec', 'fail'), ['x'])), 'exactly the keys of a DONE record'),
    ('var_rec_missing_key', _mut(_del(('rec', 'min_excess'))), 'exactly the keys of a DONE record'),
    ('var_vol_top_plus_1', _mut(lambda o: _set(('rec', 'vol_closed'), str(VOL + 1))(
        _set(('rec', 'vol_top'), str(VOL + 1))(o))), 'vol_top differs'),
    ('var_vol_balance_broken', _mut(_set(('rec', 'vol_closed'), str(VOL - 1))), 'volume balance fails'),
    ('var_vol_int_not_string', _mut(_set(('rec', 'vol_top'), VOL)), 'canonical nonnegative decimal string'),
    ('var_vol_leading_zero', _mut(_set(('rec', 'vol_top'), '0' + str(VOL))), 'canonical nonnegative decimal string'),
    ('var_vol_huge', _mut(_set(('rec', 'vol_top'), '9' * 5000)), 'canonical nonnegative decimal string'),
    ('var_balanced_false', _mut(_set(('rec', 'balanced'), False)), 'rec.balanced is not true'),
    ('var_balanced_int_1', _mut(_set(('rec', 'balanced'), 1)), 'rec.balanced is not true'),
    ('var_nodes_2', _mut(_set(('rec', 'nodes'), 2)), 'full binary tree'),
    ('var_nodes_bool', _mut(_set(('rec', 'nodes'), True)), 'rec.nodes is not a nonnegative integer'),
    ('var_leafclass_volume', _mut(lambda o: _set(('rec', 'empty'), 1)(_set(('rec', 'closed'), 0)(o))),
     'positive volume in a leaf class with zero leaves'),
    ('var_maxdepth_4', _mut(_set(('rec', 'maxdepth'), 4)), 'rec.maxdepth exceeds --maxdepth'),
    ('var_min_excess_negative', _mut(_set(('rec', 'min_excess'), -1)), 'min_excess is not a nonnegative integer'),
    ('var_min_excess_null', _mut(_set(('rec', 'min_excess'), None)), 'min_excess is not a nonnegative integer'),
    ('var_line_truncated', lambda ctx: [json.dumps(C.forged_wp2_line(ctx.sha))[:-5]], 'unparseable JSON'),
    ('var_line_not_utf8', lambda ctx: [b'\xff\xfe' + json.dumps(C.forged_wp2_line(ctx.sha)).encode()], 'not UTF-8'),
    ('var_line_json_array', lambda ctx: ['[' + json.dumps(C.forged_wp2_line(ctx.sha)) + ']'],
     'exactly the keys sig, rec'),
    ('var_line_extra_top_key', _mut(_set(('extra',), 1)), 'exactly the keys sig, rec'),
    ('var_line_deep_nesting', lambda ctx: ['[' * 200000 + ']' * 200000], 'unparseable JSON'),
    ('var_duplicate_valid_record', lambda ctx: [C.forged_wp2_line(ctx.sha), C.forged_wp2_line(ctx.sha)],
     'duplicate task id'),
]
VARIANT_BUILDERS = {name: (b, reason) for (name, b, reason) in VARIANTS}


def t_variant(ctx, name):
    build, reason = VARIANT_BUILDERS[name]
    cache = write_lines(ctx.path(name + '.jsonl'), build(ctx))
    r = C.run(ctx.checker, ctx.cert, ctx.tiny('--progress', cache, '--resume'), timeout=120)
    checks = {'exit_code == 1': r['exit_code'] == 1, 'accepted 0': 'accepted 0 cached' in r['stdout'],
              f'reason "{reason}"': reason in r['stdout'],
              'recomputed (to run 1) and failed': 'to run 1' in r['stdout'] and 'TASK FAILED' in r['stdout'],
              'no VERIFIED': not C.unconditional_verified(r), 'no CONDITIONAL': not C.conditional(r)}
    return verdict(name, f'record rejected ({reason}); recomputed; exit 1', checks, {'resume': r})


# ---------------------------------------------------------------- slow tests (true legacy cert)
def _counts(s):
    return {k: (s or {}).get(k) for k in COUNT_KEYS}


def t_genuine_legacy(ctx):
    exp = _counts(load_json(LEGACY_EXPECTED_FILE))
    P = ['--procs', str(ctx.procs)]
    cert = C.CERT_LEGACY
    runs, checks, info = {}, {}, {}
    checks['legacy certificate sha256'] = C.sha256_file(cert) == C.CERT_LEGACY_SHA256
    ja = ctx.path('a_fresh.json')
    ra = C.run(ctx.checker, cert, P + ['--json', ja]); sa = load_json(ja); runs['a_fresh'] = ra
    checks['a fresh: exit 0 VERIFIED'] = ra['exit_code'] == 0 and C.unconditional_verified(ra)
    checks['a fresh: json unconditional true'] = (sa or {}).get('unconditional') is True
    checks['a fresh: counts == pinned v1 fresh run'] = _counts(sa) == exp
    prog = ctx.path('genuine_progress.jsonl')
    rb = C.run(ctx.checker, cert, P + ['--progress', prog, '--max-tasks', '300']); runs['b_partial'] = rb
    with open(prog, encoding='utf-8') as f:
        lines_b = [json.loads(ln) for ln in f if ln.strip()]
    checks['b partial: exit 3'] = rb['exit_code'] == 3 and not C.unconditional_verified(rb)
    checks['b partial: 300 genuine DONE records'] = (len(lines_b) == 300 and
                                                     all(o['rec']['status'] == 'DONE' for o in lines_b))
    jc = ctx.path('c_resume.json')
    rc = C.run(ctx.checker, cert, P + ['--progress', prog, '--resume', '--json', jc]); sc = load_json(jc)
    runs['c_resume_partial'] = rc
    checks['c resume: exit 4 CONDITIONAL, no VERIFIED'] = (rc['exit_code'] == 4 and C.conditional(rc)
                                                           and not C.unconditional_verified(rc))
    checks['c resume: accepted 300, to run 564'] = ('accepted 300 cached' in rc['stdout']
                                                    and 'to run 564' in rc['stdout'])
    checks['c resume: counts == fresh'] = _counts(sc) == exp
    checks['c resume: json resumed 300 fresh 564, unconditional false'] = (
        (sc or {}).get('resumed') == 300 and (sc or {}).get('fresh_tasks') == 564
        and (sc or {}).get('unconditional') is False)
    jd = ctx.path('d_resume_full.json')
    rd = C.run(ctx.checker, cert, P + ['--progress', prog, '--resume', '--json', jd]); sd = load_json(jd)
    runs['d_resume_full'] = rd
    checks['d full cache: exit 4, accepted 864, to run 0'] = (rd['exit_code'] == 4 and C.conditional(rd)
                                                              and not C.unconditional_verified(rd)
                                                              and 'accepted 864 cached' in rd['stdout']
                                                              and 'to run 0' in rd['stdout'])
    checks['d full cache: counts == fresh'] = _counts(sd) == exp
    # f: one genuine record tampered (closed + 1) -> rejected and recomputed
    tam = ctx.path('tampered_progress.jsonl')
    with open(prog, encoding='utf-8') as f:
        objs = [json.loads(ln) for ln in f if ln.strip()]
    hit = [o for o in objs if o['rec']['id'] == 5]
    checks['f: exactly one genuine record for id 5'] = len(hit) == 1
    hit[0]['rec']['closed'] += 1
    write_lines(tam, objs)
    jf = ctx.path('f_tampered.json')
    rf = C.run(ctx.checker, cert, P + ['--progress', tam, '--resume', '--json', jf]); sf = load_json(jf)
    runs['f_resume_tampered'] = rf
    checks['f tampered: exit 4, accepted 863, rejected 1 (tree), to run 1'] = (
        rf['exit_code'] == 4 and 'accepted 863 cached' in rf['stdout'] and 'rejected 1 line' in rf['stdout']
        and 'full binary tree' in rf['stdout'] and 'to run 1' in rf['stdout']
        and not C.unconditional_verified(rf))
    checks['f tampered: counts == fresh'] = _counts(sf) == exp
    # e: fresh mode with the full genuine cache file -> recomputes all, VERIFIED
    je = ctx.path('e_fresh_with_progress.json')
    re_ = C.run(ctx.checker, cert, P + ['--progress', prog, '--json', je]); se = load_json(je)
    runs['e_fresh_with_full_progress_file'] = re_
    checks['e fresh with progress file: exit 0 VERIFIED, to run 864'] = (
        re_['exit_code'] == 0 and C.unconditional_verified(re_) and 'to run 864' in re_['stdout']
        and 'resume mode' not in re_['stdout'])
    checks['e: counts == fresh, resumed 0'] = _counts(se) == exp and (se or {}).get('resumed') == 0
    info['expected_counts_from'] = os.path.relpath(LEGACY_EXPECTED_FILE, C.TOP)
    info['expected_counts'] = exp
    return verdict('genuine_legacy', 'genuine partial cache -> CONDITIONAL with identical counts; fresh -> VERIFIED',
                   checks, runs, **info)


def t_resume_missing_file(ctx):
    exp = _counts(load_json(LEGACY_EXPECTED_FILE))
    missing = ctx.path('does_not_exist.jsonl')
    js = ctx.path('missing.json')
    r = C.run(ctx.checker, C.CERT_LEGACY, ['--procs', str(ctx.procs), '--progress', missing, '--resume',
                                           '--json', js])
    s = load_json(js)
    checks = {'exit 4 CONDITIONAL (static rule), no VERIFIED': r['exit_code'] == 4 and C.conditional(r)
              and not C.unconditional_verified(r),
              'accepted 0, to run 864': 'accepted 0 cached' in r['stdout'] and 'to run 864' in r['stdout'],
              'counts == fresh': _counts(s) == exp}
    return verdict('resume_missing_file', 'resume mode with 0 cached records still exit 4', checks, {'resume': r})


FAST = {'forged_resume': t_forged_resume, 'forged_fresh': t_forged_fresh,
        'master_record_resume': t_master_record_resume, 'fresh_ignores_progress': t_fresh_ignores_progress,
        'resume_negctl_option': t_resume_negctl_option, 'resume_requires_progress': t_resume_requires_progress,
        'failrecord_not_resumed': t_failrecord_not_resumed}
for _name in VARIANT_BUILDERS:
    FAST[_name] = (lambda nm: (lambda ctx: t_variant(ctx, nm)))(_name)
SLOW = {'genuine_legacy': t_genuine_legacy, 'resume_missing_file': t_resume_missing_file}
ALL = {**FAST, **SLOW}


def run_tests(checker, names, procs=4, verbose=True):
    out = []
    with tempfile.TemporaryDirectory(prefix='wp2-tests-') as tmp:
        ctx = Ctx(checker, tmp, procs)
        for nm in names:
            try:
                res = ALL[nm](ctx)
            except Exception as e:           # a crashing test is a failing test
                res = {'name': nm, 'pass': False, 'failed_checks': [f'test raised {type(e).__name__}: {e}']}
            for rr in res.get('runs', {}).values():
                rr['key_lines'] = [ln.replace(tmp, '<tmp>') for ln in rr['key_lines']]
                rr['last_line'] = rr['last_line'].replace(tmp, '<tmp>')
            out.append(res)
            if verbose:
                print(f"  {'PASS' if res['pass'] else 'FAIL'}  {nm}" +
                      ('' if res['pass'] else f"   failed: {res['failed_checks']}"), flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--checker', default=C.V2)
    ap.add_argument('--fast', action='store_true', help='fast tests only')
    ap.add_argument('--only', default=None)
    ap.add_argument('--procs', type=int, default=4)
    ap.add_argument('--out', default=None)
    a = ap.parse_args()
    if not 1 <= a.procs <= 4:
        raise SystemExit('--procs must be in [1, 4]')
    names = list(FAST) + ([] if a.fast else list(SLOW))
    if a.only:
        names = [n for n in a.only.split(',')]
        unknown = [n for n in names if n not in ALL]
        if unknown:
            raise SystemExit(f'unknown tests {unknown}')
    checker = os.path.abspath(a.checker)
    print(f'checker {checker}\nsha256 {C.sha256_file(checker)}\n{len(names)} tests')
    res = run_tests(checker, names, a.procs)
    npass = sum(1 for r in res if r['pass'])
    summary = {'checker': os.path.relpath(checker, C.TOP).replace(os.sep, '/'),
               'checker_sha256': C.sha256_file(checker), 'python': sys.version.split()[0],
               'tests': len(res), 'passed': npass, 'all_pass': npass == len(res), 'results': res}
    out = a.out or (os.path.join(C.HERE, 'results', 'test_wp2_resume.json')
                    if checker == os.path.abspath(C.V2) and not a.only and not a.fast else None)
    if out:
        C.dump_json(out, summary)
    print(f'WP-2 RESUME TESTS: {npass}/{len(res)} passed' + (f'  -> {out}' if out else ''))
    return 0 if npass == len(res) else 1


if __name__ == '__main__':
    sys.exit(main())
