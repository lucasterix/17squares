"""cons-class: RETROACTIVE retention scan (CONSTRUCTION_RULES_v2 section 1) of every completed batch.

Usage (from the cons-class directory):  python tools/retro_scan_v2.py
Scans every starts.jsonl under campaigns/ and diag/ (all batches run with runner v1 versions, i.e.
before the v2 retention path existed) for
  * APPARENT IMPROVEMENTS: any recorded float side (L_mbh, L_repaired, L_slp, L_best, meta.L_prefix,
    near.L_target) whose exact binary value is < U (exact Sturm comparison with the algebraic U of
    inputs/reference_U.json through the master verifier's compare_reference; no decimal gate);
  * UNCERTAIN NEAR-THRESHOLD cases: a recorded side in [U, U + 1e-6], or a recorded residual
    (res_repaired / res_slp, wall or pair) in (-1e-9, 0) on a record whose side is <= U + 1e-3.
Every flagged case is written to FROZEN/retro/ or NEAR_U/retro/ with the numeric original exactly as
logged (all digits of the record: config / config_slp strings), its source file, line, seed, start,
the batch runner sha256 and the stage. Existing files are never overwritten (mode 'x').
Writes logs/retro_scan_v2.json (summary). Floats are discovery data; the comparisons with U are exact.
"""
import json
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'inputs'))
from verify_rational_packing import compare_reference  # noqa: E402

RES_WINDOW = F(1, 1000)


def cmpU(x):
    return compare_reference(F(x))


def near(x):
    """True iff U <= x <= U + 1e-6 (x a double, exact)."""
    fx = F(x)
    return cmpU(x) != 'less' and compare_reference(fx - F(1, 10**6)) != 'greater'


def within(x, w):
    return compare_reference(F(x) - w) != 'greater'


def batch_sha(p):
    for d in [p.parent, p.parent.parent]:
        f = d / 'runner_sha256.txt'
        if f.exists():
            return f.read_text().strip()
    return 'not snapshotted (diag run; see diag/X00_diagnostics_record.json)'


def main():
    files = sorted(list((HERE / 'campaigns').rglob('starts.jsonl')) + list((HERE / 'diag').rglob('starts.jsonl')))
    flagged, per_file = [], {}
    nvals = 0
    for fp in files:
        rel = fp.relative_to(HERE).as_posix()
        cnt = {'records': 0, 'values_checked': 0, 'apparent_improvements': 0, 'near_threshold': 0, 'min_side_seen': None}
        for ln, line in enumerate(open(fp, encoding='utf-8'), 1):
            r = json.loads(line)
            cnt['records'] += 1
            vals = []
            for k in ('L_mbh', 'L_repaired', 'L_slp', 'L_best'):
                if isinstance(r.get(k), (int, float)):
                    vals.append((k, r[k]))
            meta = r.get('meta') or {}
            if isinstance(meta.get('L_prefix'), (int, float)):
                vals.append(('meta.L_prefix (free-prefix start generator, all squares free)', meta['L_prefix']))
            nr = r.get('near') or {}
            if isinstance(nr.get('L_target'), (int, float)):
                vals.append(('near.L_target (fixed-L run, not feasible: E > tol)', nr['L_target']))
            for stage, x in vals:
                cnt['values_checked'] += 1
                nvals += 1
                if cnt['min_side_seen'] is None or x < cnt['min_side_seen']:
                    cnt['min_side_seen'] = x
                kind = None
                if cmpU(x) == 'less':
                    kind = 'FROZEN'
                elif near(x):
                    kind = 'NEAR_U'
                if kind:
                    flagged.append((kind, rel, ln, r, stage, x, 'side'))
            for rk in ('res_repaired', 'res_slp'):
                res = r.get(rk)
                if not res:
                    continue
                side = r.get('L_repaired' if rk == 'res_repaired' else 'L_slp')
                for comp in ('wall', 'pair'):
                    v = res.get(comp)
                    if isinstance(v, (int, float)) and -1e-9 < v < 0 and side is not None and within(side, RES_WINDOW):
                        flagged.append(('NEAR_U', rel, ln, r, rk + '.' + comp, side, 'residual %r' % v))
        cnt['apparent_improvements'] = sum(1 for f in flagged if f[1] == rel and f[0] == 'FROZEN')
        cnt['near_threshold'] = sum(1 for f in flagged if f[1] == rel and f[0] == 'NEAR_U')
        per_file[rel] = cnt
    out = []
    for kind, rel, ln, r, stage, x, why in flagged:
        d = HERE / kind / 'retro'
        d.mkdir(parents=True, exist_ok=True)
        tag = rel.replace('/', '__').replace('starts.jsonl', '') + 'L%d_%s' % (ln, stage.split(' ')[0].replace('.', '-'))
        path = d / (tag + '.json')
        rec = {
            'retention_kind': kind, 'reason': why, 'stage': stage, 'side_float': repr(x),
            'side_vs_U_exact': cmpU(x), 'side_minus_U_approx': float(F(x) - F('4.67553009360455095')),
            'source': rel, 'line': ln, 'seed': r.get('seed'), 'start': r.get('start'), 'family': r.get('family'),
            'rng_state': 'makeRng(seed, start) of the batch runner (xoshiro128** seeded by splitmix32); deterministic per start',
            'batch_runner_sha256': batch_sha(HERE / rel),
            'numeric_original': {k: r.get(k) for k in ('L_mbh', 'L_repaired', 'res_repaired', 'L_slp', 'res_slp', 'config', 'config_slp', 'class_info', 'class_info_slp', 'meta', 'near') if k in r},
            'note': 'Retroactive retention (CONSTRUCTION_RULES_v2): numeric original copied verbatim from the log line; '
                    'stages whose configuration v1 did not log (mbh, bisection) are reconstructed only by a v2 '
                    'bit-identical replay stored separately. Discovery floats; no exact claim here.',
        }
        try:
            with open(path, 'x', encoding='utf-8', newline='\n') as f:
                json.dump(rec, f, indent=1)
                f.write('\n')
            status = 'written'
        except FileExistsError:
            status = 'exists (not overwritten)'
        out.append({'kind': kind, 'file': path.relative_to(HERE).as_posix(), 'stage': stage, 'side': repr(x), 'vs_U': cmpU(x), 'why': why, 'status': status})
    summary = {'tool': 'tools/retro_scan_v2.py', 'files_scanned': len(files), 'values_checked': nvals,
               'U_comparison': 'exact (Fraction of the double vs algebraic U by Sturm, master verifier compare_reference)',
               'near_window': '[U, U + 1e-6] (exact); residual window (-1e-9, 0) on records with side <= U + 1e-3',
               'apparent_improvements': sum(1 for o in out if o['kind'] == 'FROZEN'),
               'near_threshold': sum(1 for o in out if o['kind'] == 'NEAR_U'), 'flagged': out, 'per_file': per_file}
    (HERE / 'logs').mkdir(exist_ok=True)
    (HERE / 'logs' / 'retro_scan_v2.json').write_text(json.dumps(summary, indent=1) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({k: summary[k] for k in ('files_scanned', 'values_checked', 'apparent_improvements', 'near_threshold')}))
    for o in out:
        print(o['kind'], o['stage'], o['side'], o['vs_U'], o['why'], o['file'])


if __name__ == '__main__':
    main()
