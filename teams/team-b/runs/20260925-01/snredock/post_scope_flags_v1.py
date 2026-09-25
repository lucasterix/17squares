"""SN-REDOCK part 2, post-pilot scope flags, version post_scope_flags_v1 (Python 3 standard library; never run with -O).

Addresses code-check note N3 by a NEW file; prereg.json and every pinned file are unchanged.
Reads every exactly admitted SUCCESS decision of the pilot (stages/<stage>/admission/*_sn_decision.json, decision
'SUCCESS', not forced, not synthetic), re-reads the exact file it names (sha256 checked), and evaluates EXACTLY, on
the actual rational poses (unit frames c^2 + s^2 = 1 are asserted):
  * L_exact from the file equals the decision's L_exact; L_exact <= V = 11689/2500; L_exact > 461300/99853 (EXT461);
  * k = number of tilts > 1/64 rad (sn_classify_v1.classify_exact, exact alternating Taylor bounds) and the
    short-neighbour graph, recomputed and compared with the stored classification (M4);
  * F15  (admitted: >= 15 tilts <= 1/64 rad excluded at L <= V): hypothesis holds iff 17 - k >= 15;
  * C13-T135 (admitted RR-20260925-067: no packing at L <= V has exactly four tilts > 1/64 rad with all four
    <= 13.5 degrees): hypothesis can hold only if k == 4;
  * CM9  (admitted: max tilt <= 9 degrees excluded at L <= V): some square has min(|c|,|s|) > 0.15708 > sin(pi/20)
    (sin x <= x, pi < 3.1416) proves max tilt > 9 degrees exactly;
  * H16W105 (admitted necessary condition: at least three widths > 21/20 at L <= V): count of squares with
    |c| + |s| > 21/20 (exact; width of a unit square with frame (c, s)).
A 'hypothesis holds' result for an exclusion, or a failed necessary condition, would be a contradiction to escalate
(S4); it is not a determination.  Scopes NOT encoded here (their hypotheses are not a function of k and tilts
alone): S1J-78, WALL-ADAPTIVE-CORE, MULTI-NOTCH, FULL-COLUMN-FENCE, UNIT-CHORD-FENCE, THREE-CORE-BUDGET, SI20.
They are left to the non-author pilot check.
usage: python post_scope_flags_v1.py      -> writes post_scope_flags_v1.json (write-once)
"""
import glob, hashlib, json, os, sys, time
sys.dont_write_bytecode = True
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sn_classify_v1 as C  # noqa: E402

V = F(11689, 2500)
EXT461 = F(461300, 99853)
SIN9_UPPER = F(15708, 100000)      # pi/20 < 3.1416/20 = 0.15708 and sin x <= x
W21 = F(21, 20)
OUT = os.path.join(HERE, 'post_scope_flags_v1.json')


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    if not __debug__:
        raise SystemExit('never run with -O')
    if os.path.exists(OUT):
        raise SystemExit('post_scope_flags_v1.json exists; never rewritten')
    t0 = time.process_time()
    rows_out, problems = [], []
    files = sorted(glob.glob(os.path.join(HERE, 'stages', '*', 'admission', '*_sn_decision.json')))
    for dp in files:
        d = json.load(open(dp, encoding='utf-8'))
        if d.get('decision') != 'SUCCESS' or d.get('forced') or d.get('synthetic_control'):
            continue
        ef = d['exact_file']
        ep = os.path.join(HERE, *ef['file'].split('/'))
        if sha(ep) != ef['sha256']:
            problems.append(f"{d['id']}: exact file sha256 mismatch")
            continue
        L, rows = C.exact_rows(json.load(open(ep, encoding='utf-8')))
        for (_, _, c, s) in rows:
            assert c * c + s * s == 1
        cls = C.classify_exact(rows)
        stored = d['classification_exact']
        same_cls = (cls['k'] == stored['k'] and cls['k_decided'] == stored['k_decided']
                    and cls['short_neighbour_edges'] == stored['short_neighbour_edges'])
        ms = [min(abs(c), abs(s)) for (_, _, c, s) in rows]
        n_over9 = sum(1 for m in ms if m > SIN9_UPPER)
        n_wide = sum(1 for (_, _, c, s) in rows if abs(c) + abs(s) > W21)
        r = {'id': d['id'], 'stage': d['record'].split('/')[1], 'exact_file': ef['file'], 'exact_file_sha256': ef['sha256'],
             'L_exact': str(L), 'L_matches_decision': str(L) == d['L_exact'], 'L_le_V': L <= V, 'L_gt_EXT461': L > EXT461,
             'k': cls['k'], 'k_decided': cls['k_decided'], 'n_edges': cls['n_edges'], 'n_components': len(cls['components']),
             'classification_matches_stored': same_cls,
             'F15_hypothesis_holds': cls['k_decided'] and 17 - cls['k'] >= 15,
             'C13T135_hypothesis_possible': (not cls['k_decided']) or cls['k'] == 4,
             'CM9_max_tilt_gt_9deg_proved': n_over9 > 0, 'n_tilts_proved_gt_9deg': n_over9,
             'H16W105_n_widths_gt_21_20': n_wide, 'H16W105_condition_met': n_wide >= 3}
        r['contradiction_flags'] = [x for x, bad in (
            ('L mismatch', not r['L_matches_decision']), ('L > V', not r['L_le_V']), ('L <= EXT461', not r['L_gt_EXT461']),
            ('classification differs from stored', not same_cls), ('F15 hypothesis holds', r['F15_hypothesis_holds']),
            ('C13-T135 hypothesis possible', r['C13T135_hypothesis_possible']),
            ('CM9: max tilt > 9 deg not proved', not r['CM9_max_tilt_gt_9deg_proved']),
            ('H16W105: fewer than three widths > 21/20', not r['H16W105_condition_met'])) if bad]
        rows_out.append(r)
    summary = {'n_admitted_success_files': len(rows_out),
               'n_with_contradiction_flags': sum(1 for r in rows_out if r['contradiction_flags']),
               'k_values': sorted({r['k'] for r in rows_out}), 'n_edges_values': sorted({r['n_edges'] for r in rows_out}),
               'min_n_tilts_proved_gt_9deg': min((r['n_tilts_proved_gt_9deg'] for r in rows_out), default=None),
               'min_H16W105_n_widths': min((r['H16W105_n_widths_gt_21_20'] for r in rows_out), default=None),
               'problems': problems}
    out = {'tool': 'post_scope_flags_v1.py', 'tool_sha256': sha(os.path.abspath(__file__)),
           'sn_classify_v1_sha256': sha(os.path.join(HERE, 'sn_classify_v1.py')),
           'purpose': 'code-check note N3: scope flags on the stored exact files of every admitted pilot SUCCESS; escalation '
                      'flags only, not determinations; not encoded: S1J-78, WALL-ADAPTIVE-CORE, MULTI-NOTCH, FULL-COLUMN-FENCE, '
                      'UNIT-CHORD-FENCE, THREE-CORE-BUDGET, SI20 (left to the non-author pilot check)',
           'summary': summary, 'files': rows_out, 'cpu_s_self': time.process_time() - t0}
    with open(OUT, 'x', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(json.dumps(summary))
    return 0 if not problems and summary['n_with_contradiction_flags'] == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
