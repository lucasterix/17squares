#!/usr/bin/env python3
"""aud_closure.py -- c14r2-coverage-audit: OWN closure recomputation for the C14 round-2 merge.
Does NOT import r2_closure.py, make_open_set.py, open_signs.py or any kernel module.  Cells come from
aud_structs.py (auditor's own derivation; checked equal to kernel B's reported cells by aud_cells_compare.py).
Run from the worktree root:
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-06/c14r2-coverage-audit/aud_closure.py
Inputs (read-only): c14r2-merge/certs/*_summary.json, MERGED_R2_CERT_MANIFEST.json, kA_out/*.jsonl,
kc/kc_out/merged/coupled.jsonl, kB_out/*.json; base c14-merge/certs/{*_summary.json, verify.json}
(their sha256 checked against the cbdaffe manifest copy given as argv[1] if present); OPEN_SET_R2.json and
open_signs.json for comparison.  Output: aud_closure.json (small) + stdout summary.

Job key (order-free): (si, multiset of (cell, sign)).  A configuration of the three T squares with cells
c1,c2,c3 and signs s1,s2,s3 is EXCLUDED iff some nonempty I subset {1,2,3} has a counted job keyed by
(si, {(c_i,s_i): i in I}).  A multiset M is excluded iff all 8 sign vectors are excluded ('refined');
'std' = some sub-multiset closed for all its sign vectors (C14X s4).  Criteria for 'counted':
AND (complete in kernel A AND kernel B), A only, B only.  Modes: D (no coupled levels), C (all levels)."""
import glob, hashlib, itertools, json, os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import aud_structs as ST

M = 'teams/team-a/runs/20260923-03/c14r2-merge'
BM = 'teams/team-a/runs/20260923-01/c14-merge'
LEVELS = ['singles', 'pairs', 'triples', 'cpairs', 'ctriples', 'msingles', 'mpairs', 'mtriples', 'mcpairs', 'mctriples']
COUPLED = {'cpairs', 'ctriples', 'mcpairs', 'mctriples'}


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            h.update(b)
    return h.hexdigest()


def norm(r):
    r = tuple(r)
    return (r[0], '*', r[1], '*') if len(r) == 2 else r


def cstr(c):
    return ''.join(map(str, c))


DUPS = []


def jl(p):
    """last record wins (append-only resume logs); every superseded differing record is logged in DUPS and
    must be a seeded INCOMPLETE record superseded by a later fresh record (checked in main)."""
    out = {}
    for line in open(p):
        r = json.loads(line)
        if r['job'] in out and out[r['job']] != r:
            DUPS.append((os.path.basename(p), r['job'], out[r['job']].get('verdict'), out[r['job']].get('seed_from'),
                         r.get('verdict'), r.get('seed_from')))
        out[r['job']] = r
    return out


def main():
    log = {}
    problems = []
    # ---------------- manifests
    man = json.load(open(os.path.join(M, 'MERGED_R2_CERT_MANIFEST.json')))['certs']['files']
    cbm = None
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        cbm = json.load(open(sys.argv[1]))['dirs']['certs']['files']
        for f in [lv + '_summary.json' for lv in LEVELS] + ['verify.json']:
            p = os.path.join(BM, 'certs', f)
            if os.path.exists(p) or f in cbm:
                if f not in cbm or sha_file(p) != cbm[f]['sha256']:
                    problems.append(('base file differs from cbdaffe manifest', f))
        log['base_files_checked_against_cbdaffe_manifest'] = True
    # ---------------- job universe
    jobs = {}
    for lv in LEVELS:
        p = os.path.join(M, 'certs', lv + '_summary.json')
        if not os.path.exists(p):
            continue
        base_p = os.path.join(BM, 'certs', lv + '_summary.json')
        base = {r['job']: r for r in json.load(open(base_p))} if os.path.exists(base_p) else {}
        for r in json.load(open(p)):
            j = r['job']
            assert j not in jobs, ('duplicate job', j)
            # name consistency
            parts = j.split('_')
            assert parts[0] == lv and int(parts[1]) == r['si'], ('name/level/si', j)
            regs = [norm(x) for x in r['regions']]
            sg = ''.join('p' if x == 1 else 'm' for x in r['signs'])
            assert parts[-1] == sg, ('name/signs', j)
            nm_cells = '_'.join(parts[2:-1]).split('-')
            assert [c.replace('*', '') for c in nm_cells] == [cstr(c).replace('*', '') for c in regs], ('name/regions', j)
            assert len(regs) == len(r['signs']) == (1 if lv.endswith('singles') else 2 if lv.endswith('pairs') else 3)
            fn = j + '.jsonl.gz'
            f_new = man.get(fn, {}).get('sha256')
            if cbm is not None:
                f_old = cbm.get(fn, {}).get('sha256')
                unchanged = (j in base and base[j] == r and f_new == f_old)
            else:
                unchanged = (j in base and base[j] == r)
            jobs[j] = dict(level=lv, si=r['si'], regs=regs, signs=list(r['signs']), rec=r, unchanged=unchanged,
                           open=bool(r.get('open')), file_sha=f_new, lb=man.get(fn, {}).get('load_bearing'))
    log['n_jobs'] = len(jobs)
    log['n_changed_or_new'] = sum(1 for v in jobs.values() if not v['unchanged'])
    log['jobs_by_level'] = dict(collections.Counter(v['level'] for v in jobs.values()))
    # ---------------- kernel A verdicts
    kA = {}
    for lv in ('singles', 'msingles', 'pairs', 'mpairs'):
        kA.update(jl(os.path.join(M, 'kA_out', lv + '.jsonl')))
    kc = jl(os.path.join(M, 'kc', 'kc_out', 'merged', 'coupled.jsonl'))
    log['superseded_records'] = DUPS
    for dd in DUPS:
        if not (dd[2] == 'INCOMPLETE' and dd[3] is not None and dd[5] is None):
            problems.append(('superseded record not seeded-INCOMPLETE -> fresh', dd))
    A = {}
    a_missing, a_fail, a_mismatch, kc_hash_bad = [], [], [], []
    for j, v in jobs.items():
        lv = v['level']
        if lv in ('singles', 'msingles', 'pairs', 'mpairs'):
            r = kA.get(j)
            if r is None:
                a_missing.append(j); A[j] = False; continue
            if 'FAIL' in r:
                a_fail.append(j)
            ok = bool(r.get('checked')) and bool(r.get('complete')) and 'FAIL' not in r
            if r.get('checked') and 'FAIL' not in r:
                if lv.endswith('singles'):
                    if (norm(r['region']), r['sign']) != (v['regs'][0], v['signs'][0]): a_mismatch.append(j)
                    if lv.endswith('singles') and bool(r['complete']) != (not v['open']): a_mismatch.append(j)
                else:
                    if ([norm(x) for x in r['regions']], r['signs']) != (v['regs'], v['signs']): a_mismatch.append(j)
            if ok and v['open']:
                a_mismatch.append(j)
            A[j] = ok
        else:
            r = kc.get(j)
            if r is None:
                a_missing.append(j); A[j] = False; continue
            if r['verdict'] in ('FAIL', 'UNSUPPORTED'):
                a_fail.append(j)
            ok = r['verdict'] == 'PASS'
            if ok:
                if r.get('cert_sha256') != v['file_sha']:
                    kc_hash_bad.append((j, 'cert')); ok = False
                if r.get('summary_entry_sha256') != hashlib.sha256(json.dumps(v['rec'], sort_keys=True).encode()).hexdigest():
                    kc_hash_bad.append((j, 'summary')); ok = False
                if ([norm(x) for x in r['regions']], r['signs']) != (v['regs'], v['signs']):
                    a_mismatch.append(j); ok = False
            A[j] = ok
    # singles must be checked (their certified leaves are used by every pair/triple), no FAIL
    a_single_unchecked = [j for j, v in jobs.items() if v['level'].endswith('singles') and not (kA.get(j, {}).get('checked') and 'FAIL' not in kA.get(j, {}))]
    log.update(A_missing=len(a_missing), A_missing_sample=a_missing[:8], A_fail=a_fail[:8], A_regions_mismatch=a_mismatch[:8],
               kc_hash_mismatch=kc_hash_bad[:8], n_kc_hash_mismatch=len(kc_hash_bad), A_singles_unchecked=a_single_unchecked[:8])
    # ---------------- kernel B verdicts
    vb = json.load(open(os.path.join(BM, 'certs', 'verify.json')))
    assert not vb['fail']
    newB, b_conflict, b_viewfail = {}, [], []
    for p in sorted(glob.glob(os.path.join(M, 'kB_out', '*.json'))):
        rep = json.load(open(p))
        if rep['fail']:
            b_viewfail.append((os.path.basename(p), len(rep['fail'])))
        for j, r in rep['jobs'].items():
            if j in newB and newB[j] != r:
                b_conflict.append(j)
            newB[j] = r
    B, b_missing, b_mismatch, b_unchanged_vs_view = {}, [], [], []
    for j, v in jobs.items():
        if v['unchanged']:
            r = vb['jobs'].get(j)
            if j in newB and r is not None and newB[j] != r:
                b_unchanged_vs_view.append(j)
        else:
            r = newB.get(j)
        if r is None:
            b_missing.append(j); B[j] = False; continue
        ok = bool(r['checked']) and bool(r['complete'])
        if r['checked'] and ([norm(x) for x in r['regions']], r['signs']) != (v['regs'], v['signs']):
            b_mismatch.append(j); ok = False
        if v['level'].endswith('singles') and r['checked'] and bool(r['complete']) != (not v['open']):
            b_mismatch.append(j)
        B[j] = ok
    b_single_unchecked = [j for j, v in jobs.items() if v['level'].endswith('singles') and
                          not ((vb['jobs'].get(j) if v['unchanged'] else newB.get(j)) or {}).get('checked')]
    log.update(B_missing=len(b_missing), B_missing_sample=b_missing[:8], B_view_fail=b_viewfail, B_conflicting_view_records=b_conflict[:8],
               B_regions_mismatch=b_mismatch[:8], B_unchanged_view_record_differs=b_unchanged_vs_view[:8],
               n_B_unchanged_view_record_differs=len(b_unchanged_vs_view), B_singles_unchecked=b_single_unchecked[:8],
               n_B_records_from_views_for_changed=sum(1 for j, v in jobs.items() if not v['unchanged']))
    # ---------------- job-level comparison
    one_kernel = [(j, jobs[j]['level'], A[j], B[j]) for j in jobs if A[j] != B[j]]
    log['job_level_one_kernel_only'] = one_kernel[:20]
    log['n_job_level_one_kernel_only'] = len(one_kernel)
    log['n_complete_AND'] = sum(1 for j in jobs if A[j] and B[j])
    with open(os.path.join(HERE, 'aud_and_jobs.txt'), 'w') as fh:
        fh.write('\n'.join(sorted(j for j in jobs if A[j] and B[j])) + '\n')
    log['complete_AND_by_level'] = dict(collections.Counter(jobs[j]['level'] for j in jobs if A[j] and B[j]))
    notlb = [j for j in jobs if A[j] and B[j] and jobs[j]['file_sha'] is not None and not jobs[j]['lb']]
    log['complete_AND_not_load_bearing'] = notlb[:10]
    log['n_complete_AND_without_file'] = sum(1 for j in jobs if A[j] and B[j] and jobs[j]['file_sha'] is None)
    # ---------------- structures and cells (own derivation)
    reps, sizes = ST.const_orbits()
    keys, msz, _ = ST.moving_patterns()
    cells_c = {si: [tuple(c) for c in ST.const_cells([tuple(x) for x in r])[0]] for si, r in enumerate(reps)}
    nonhole = {si: ST.const_cells([tuple(x) for x in r])[1] for si, r in enumerate(reps)}
    log['const_nonhole_band_meets_live'] = [si for si in nonhole if nonhole[si][0]['nonhole_meet'] or nonhole[si][1]['nonhole_meet']]
    cells_m = {si: [tuple(c) for c in ST.moving_cells(k)[0]] for si, k in enumerate(keys)}
    # every job region must be a cell of its structure; every cell must have both sign singles
    bad_region, missing_single = [], []
    for j, v in jobs.items():
        cl = cells_m if v['level'].startswith('m') else cells_c
        for c in v['regs']:
            if c not in cl[v['si']]:
                bad_region.append(j)
    singles_have = {(v['level'].startswith('m'), v['si'], v['regs'][0], v['signs'][0]) for v in jobs.values() if v['level'].endswith('singles')}
    for mv, cl in ((False, cells_c), (True, cells_m)):
        for si, cs in cl.items():
            for c in cs:
                for sg in (1, -1):
                    if (mv, si, c, sg) not in singles_have:
                        missing_single.append((mv, si, cstr(c), sg))
    log['job_regions_not_cells'] = bad_region[:8]
    log['cells_without_single_job'] = missing_single[:12]
    log['n_cells_without_single_job'] = len(missing_single)

    # ---------------- closure
    def closure(counted, moving, cells_by, mode):
        comp = set()
        for j, v in jobs.items():
            if v['level'].startswith('m') != moving or not counted(j):
                continue
            base = v['level'][1:] if moving else v['level']
            if base in ('cpairs', 'ctriples') and mode == 'D':
                continue
            comp.add((v['si'], tuple(sorted(zip(v['regs'], v['signs'])))))
        out = {}
        for si, cells in cells_by.items():
            done = lambda el: (si, tuple(sorted(el))) in comp
            ref_open, std_open, sign_open = [], [], {}
            closed_memo = {}

            def closed(Sm):
                if Sm not in closed_memo:
                    closed_memo[Sm] = all(done(list(zip(Sm, sg))) or (len(Sm) >= 2 and any(done([e]) for e in zip(Sm, sg)))
                                          for sg in itertools.product((1, -1), repeat=len(Sm)))
                return closed_memo[Sm]
            for ms in itertools.combinations_with_replacement(cells, 3):
                opens = set()
                for sg in itertools.product((1, -1), repeat=3):
                    el = list(zip(ms, sg))
                    hit = any(done([el[i] for i in I]) for k in (1, 2, 3) for I in itertools.combinations(range(3), k))
                    if not hit:
                        opens.add(' '.join(sorted(('p' if s_ == 1 else 'm') + cstr(c) for c, s_ in el)))
                std_hit = any(closed(tuple(sorted(tuple(ms[i] for i in I)))) for k in (1, 2, 3) for I in itertools.combinations(range(3), k))
                if std_hit and opens:
                    problems.append(('std excludes but refined open: impossible', si, ms))
                name = '-'.join(cstr(c) for c in ms)
                if opens:
                    ref_open.append(name)
                    sign_open[name] = sorted(opens)
                if not std_hit:
                    std_open.append(name)
            out[si] = {'refined': ref_open, 'std': std_open, 'signs': sign_open}
        return out

    crit = {'AND': lambda j: A[j] and B[j], 'A': lambda j: A[j], 'B': lambda j: B[j]}
    res = {}
    for cn, cf in crit.items():
        for mode in ('D', 'C'):
            rc = closure(cf, False, cells_c, mode)
            rm = closure(cf, True, cells_m, mode)
            res[(cn, mode)] = (rc, rm)
    # ---------------- item 4 reconstructions (prelim-like states)
    kc_fresh = {j for j, r in kc.items() if r.get('seed_from') is None}
    prelim = {
        'B_base_only': lambda j: B[j] and jobs[j]['unchanged'],             # kernel B before the views ran
        'A_kc_seeded_only': lambda j: A[j] and not (j in kc_fresh and jobs[j]['level'] not in ('singles', 'msingles', 'pairs', 'mpairs')),  # kernel A before the 269 fresh kc checks (kA_out pair verdicts kept)
        'AND_B_base_only': lambda j: A[j] and B[j] and jobs[j]['unchanged'],
    }
    pre = {}
    for cn, cf in prelim.items():
        for mode in ('D', 'C'):
            pre[(cn, mode)] = (closure(cf, False, cells_c, mode), closure(cf, True, cells_m, mode))

    def summ(rc, rm, rule='refined'):
        cex = [si for si in rc if not rc[si][rule]]
        mex = [si for si in rm if not rm[si][rule]]
        return {'const_excluded': len(cex), 'hole_pairs': sum(sizes[si] for si in cex),
                'const_open': {si: len(rc[si][rule]) for si in rc if rc[si][rule]},
                'moving_excluded': len(mex), 'one_chain': sum(1 for si in mex if len(keys[si][0]) == 1),
                'two_chain': sum(1 for si in mex if len(keys[si][0]) == 2),
                'moving_open': {si: len(rm[si][rule]) for si in rm if rm[si][rule]},
                'sign_classes_open': {('c%d' % si): sum(len(x) for x in rc[si]['signs'].values()) for si in rc if rc[si]['signs']} |
                                     {('m%d' % si): sum(len(x) for x in rm[si]['signs'].values()) for si in rm if rm[si]['signs']}}
    out = {'log': log, 'problems': problems, 'results': {}, 'prelim_reconstruction': {}}
    for (cn, mode), (rc, rm) in res.items():
        for rule in ('refined', 'std'):
            out['results'][f'{cn}{mode}_{rule}'] = summ(rc, rm, rule)
    for (cn, mode), (rc, rm) in pre.items():
        out['prelim_reconstruction'][f'{cn}_{mode}'] = summ(rc, rm)
    # ---------------- compare with OPEN_SET_R2.json and open_signs.json
    osr = json.load(open(os.path.join(M, 'OPEN_SET_R2.json')))['open']
    osg = json.load(open(os.path.join(M, 'open_signs.json')))
    cmp = {}
    for tag, (cn, mode) in (('AD_refined', ('AND', 'D')), ('AC_refined', ('AND', 'C')),
                            ('BD_refined', ('AND', 'D')), ('BC_refined', ('AND', 'C'))):
        rc, rm = res[(cn, mode)]
        mine_c = {str(si): rc[si]['refined'] for si in rc if rc[si]['refined']}
        mine_m = {str(si): rm[si]['refined'] for si in rm if rm[si]['refined']}
        theirs_c = osr[tag]['constant']
        theirs_m = osr[tag]['moving']
        cmp[tag] = {'constant_equal': {k: sorted(v) for k, v in mine_c.items()} == {k: sorted(v) for k, v in theirs_c.items()},
                    'moving_equal': {k: sorted(v) for k, v in mine_m.items()} == {k: sorted(v) for k, v in theirs_m.items()},
                    'const_excluded': (osr[tag].get('const_excluded'), sum(1 for si in rc if not rc[si]['refined'])),
                    'moving_excluded': (osr[tag].get('moving_excluded'), sum(1 for si in rm if not rm[si]['refined']))}
    for mode in ('D', 'C'):
        rc, rm = res[('AND', mode)]
        mine = {('c%d' % si): rc[si]['signs'] for si in rc if rc[si]['signs']}
        mine.update({('m%d' % si): rm[si]['signs'] for si in rm if rm[si]['signs']})
        theirs = osg[mode]
        eq = set(mine) == set(theirs) and all({k: sorted(v) for k, v in mine[x].items()} == {k: sorted(v) for k, v in theirs[x].items()} for x in mine)
        cmp['open_signs_' + mode] = eq
    out['compare_with_producer'] = cmp
    # per-orbit explanation data for item 4: for each moving si open in B_base_only D but excluded in AND D,
    # count the changed/new jobs (by shard origin) that are complete and belong to si
    expl = {}
    pbd = pre[('B_base_only', 'D')][1]
    fin = res[('AND', 'D')][1]
    finc = res[('AND', 'C')][1]
    for si in sorted(pbd):
        if pbd[si]['refined']:
            ch = [j for j, v in jobs.items() if v['level'].startswith('m') and v['si'] == si and not v['unchanged'] and A[j] and B[j]]
            org = collections.Counter(man.get(j + '.jsonl.gz', {}).get('origin', '?').split('/')[5] if j + '.jsonl.gz' in man else 'nofile' for j in ch)
            expl[si] = {'prelimBD_open': len(pbd[si]['refined']), 'final_AD_open': len(fin[si]['refined']),
                        'final_AC_open': len(finc[si]['refined']), 'new_or_changed_complete_jobs': len(ch),
                        'by_level': dict(collections.Counter(jobs[j]['level'] for j in ch)), 'by_shard': dict(org)}
    out['item4_per_orbit'] = expl
    # open lists (small) for the final AND modes
    out['open_lists'] = {}
    for mode in ('D', 'C'):
        rc, rm = res[('AND', mode)]
        out['open_lists'][mode] = {'constant': {si: rc[si]['refined'] for si in rc if rc[si]['refined']},
                                   'moving': {si: rm[si]['refined'] for si in rm if rm[si]['refined']}}
    json.dump(out, open(os.path.join(HERE, 'aud_closure.json'), 'w'), indent=1, sort_keys=True, default=str)
    # ---------------- print
    print('jobs', log['n_jobs'], 'changed/new', log['n_changed_or_new'], 'complete AND', log['n_complete_AND'])
    print('A missing', log['A_missing'], 'A fail', len(a_fail), 'A mismatch', len(a_mismatch), 'kc hash mismatch', len(kc_hash_bad),
          '| B missing', log['B_missing'], 'B view fail', b_viewfail, 'B conflicts', len(b_conflict), 'B mismatch', len(b_mismatch))
    print('one-kernel-only jobs', len(one_kernel), '| complete AND not load-bearing', len(notlb), '| regions not cells', len(bad_region),
          '| cells without single job', len(missing_single), '| const non-hole band meets live comp', log['const_nonhole_band_meets_live'])
    for k, v in out['results'].items():
        print(f"{k:14s} const {v['const_excluded']}/21 ({v['hole_pairs']}/120) open {v['const_open']} | moving {v['moving_excluded']}/190 "
              f"(1ch {v['one_chain']}, 2ch {v['two_chain']}) open {v['moving_open']}")
    for k, v in out['prelim_reconstruction'].items():
        print(f"PRELIM {k:22s} const open {v['const_open']} | moving {v['moving_excluded']}/190 open {v['moving_open']}")
    print('compare with producer:', json.dumps(cmp))
    print('problems', problems[:5])


if __name__ == '__main__':
    main()
