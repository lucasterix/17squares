#!/usr/bin/env python3
"""mutation_wp2.py -- mutation tests for the WP-2 guards of wp_adv_check_v2.py.

Each mutant is a source copy of wp_adv_check_v2.py in a temporary directory with one guard
weakened (exact string replacements, each required to match exactly once).  The complete
FAST suite of test_wp2_resume.py (44 tests, false certificate '1 10 1 0') is run against
every mutant; a mutant is KILLED iff at least one test fails, and the designated killing
test(s) must be among the failures.  For the mutants that remove the WP-2 guards on the
path the forged record takes (MB, MD) the test output must additionally show that the
forged case yields the unconditional VERIFIED line with exit 0 again, i.e. the suite
detects exactly the WP-2 false acceptance.
Usage: python tests_v2/mutation_wp2.py [--only MA,MB]
Writes tests_v2/results/mutation_wp2.json (full runs only).  Exit 0 iff every mutant is
killed as designed and the unmutated v2 passes the same suite.
"""
import argparse
import os
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wp2_common as C          # noqa: E402
import test_wp2_resume as TR    # noqa: E402

G1 = ("    if a.resume:\n        # WP-2 guard 1 (static)", "    if False:\n        # WP-2 guard 1 (static)")
G2 = ("        require_fresh_provenance(fresh, cached, ntask)\n", "        pass\n")
RD = ("    if a.resume:\n        if os.path.exists(a.progress):", "    if a.progress:\n        if os.path.exists(a.progress):")
SIG = "    if canonical(obj['sig']) != canonical(sig):"

MUTANTS = {
    'MA_drop_static_resume_guard': ([G1], ['forged_resume'], None),
    'MB_drop_both_guards': ([G1, G2], ['forged_resume'], 'forged_resume'),
    'MC_fresh_mode_reads_cache': ([RD], ['fresh_ignores_progress'], None),
    'MD_fresh_reads_cache_no_dynamic_guard': ([RD, G2], ['fresh_ignores_progress'], 'fresh_ignores_progress'),
    'ME_no_signature_check': ([(SIG, "    if False:")], ['master_record_resume', 'var_sig_checker_sha_wrong',
                                                          'var_sig_cert_sha_wrong', 'var_sig_grid_2'], None),
    'MF_plain_equality_signature': ([(SIG, "    if obj['sig'] != sig:")], ['var_sig_grid_true'], None),
    'MG_no_vol_top_check': ([("    if vt != task_vol[tid]:", "    if False:")], ['var_vol_top_plus_1'], None),
    'MH_duplicates_overwrite': ([("            if tid in dup_ids:\n", "            if False:\n"),
                                 ("            elif tid in accepted:\n", "            elif False:\n")],
                                ['var_duplicate_valid_record'], None),
    'MI_no_tree_identity': ([("    if leaves < 1 or nodes != 2 * leaves - 1:", "    if False:")], ['var_nodes_2'], None),
    'MJ_fail_status_accepted': ([("    if rec['status'] != 'DONE':\n        raise CacheRecordError('status is not DONE')",
                                  "    if False:\n        raise CacheRecordError('status is not DONE')")],
                                ['var_status_FAIL'], None),
    'MK_no_type_check_on_id': ([("    if type(tid) is not int or tid not in task_vol:", "    if tid not in task_vol:")],
                               ['var_id_float', 'var_id_bool_false'], None),
}


def make_mutant(tmp, name, reps):
    with open(C.V2, 'rb') as f:
        src = f.read().decode('ascii')
    for old, new in reps:
        if src.count(old) != 1:
            raise RuntimeError(f'{name}: pattern occurs {src.count(old)} times: {old!r}')
        src = src.replace(old, new)
    path = os.path.join(tmp, f'{name}.py')
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write(src)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default=None)
    a = ap.parse_args()
    names = list(MUTANTS) if not a.only else a.only.split(',')
    fast = list(TR.FAST)
    report = {'v2_sha256': C.sha256_file(C.V2), 'suite': 'test_wp2_resume FAST', 'suite_size': len(fast)}
    print('unmutated v2:')
    base = TR.run_tests(C.V2, fast, verbose=False)
    base_ok = all(r['pass'] for r in base)
    report['unmutated_v2_all_pass'] = base_ok
    print(f"  {sum(r['pass'] for r in base)}/{len(base)} pass")
    report['mutants'] = {}
    all_ok = base_ok
    with tempfile.TemporaryDirectory(prefix='wp2-mut-') as tmp:
        for name in names:
            reps, killers, must_verify = MUTANTS[name]
            path = make_mutant(tmp, name, reps)
            res = TR.run_tests(path, fast, verbose=False)
            failed = [r['name'] for r in res if not r['pass']]
            killed = bool(failed)
            designated = all(k in failed for k in killers)
            forged_passes = None
            if must_verify:
                rr = [r for r in res if r['name'] == must_verify][0]
                forged_passes = bool(rr.get('observed_forged_unconditional_verified'))
            ok = killed and designated and (forged_passes is not False)
            all_ok = all_ok and ok
            report['mutants'][name] = {
                'replacements': [{'old': o, 'new': n} for o, n in reps],
                'mutant_sha256': C.sha256_file(path), 'killed': killed, 'failing_tests': failed,
                'designated_killers': killers, 'designated_killers_fail': designated,
                'forged_case_yields_unconditional_VERIFIED_exit0': forged_passes,
                'failing_details': {r['name']: {'failed_checks': r['failed_checks'],
                                                'runs': r.get('runs')} for r in res if not r['pass']
                                    and r['name'] in killers},
                'as_designed': ok}
            print(f"  {'OK  ' if ok else 'BAD '} {name}: killed={killed} by {len(failed)} test(s) "
                  f"{failed[:6]}{'...' if len(failed) > 6 else ''}"
                  + (f"; forged case VERIFIED exit 0 on mutant: {forged_passes}" if must_verify else ''),
                  flush=True)
    report['all_as_designed'] = all_ok
    if not a.only:
        C.dump_json(os.path.join(C.HERE, 'results', 'mutation_wp2.json'), report)
    print('MUTATION TESTS:', 'ALL MUTANTS KILLED AS DESIGNED' if all_ok else 'UNEXPECTED')
    return 0 if all_ok else 1


if __name__ == '__main__':
    sys.exit(main())
