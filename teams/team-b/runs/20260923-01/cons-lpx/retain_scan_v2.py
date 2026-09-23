"""cons-lpx RETROACTIVE retention scan (CONSTRUCTION_RULES_v2.md section 1; rev-4 resume notes).
Python 3.12 stdlib; never run with python -O.  LABELLED restricted experiment: fixed rational angles,
narrow squares at exactly 0; nothing here is exhaustive and nothing implies a lower bound.

Scans EVERY float side value written by this worker's completed batches (runs/**/*.jsonl, runs/*.out,
gate_a/e1v_lp_float.json, exact/*.exact_record.json float fields, logs/test_slp_resume.txt) and retains:
  * APPARENT improvements: float side < U_float  -> FROZEN/retro_apparent.jsonl
  * near-threshold cases: U_float <= float side <= U_float + 1e-6 -> NEAR_U/retro_near.jsonl
    (U_float = 4.675530093604551, the double nearest the algebraic U = 4.6755300936045509516...)
  * residual band: every logged record whose minimum float residual lies in (-1e-9, 0) is INDEXED
    (pointer: file, line, sha256 of the line, L, residuals) in NEAR_U/retro_residual_band_index.json;
    the numeric originals stay in the (kept) batch logs.  Their float side is > U_float + 1e-6 unless
    they are also in one of the two lists above.
Numeric originals are copied verbatim (the whole JSON line) and never overwritten.  Exact decision:
SEPARATE reconstruction files under FROZEN/exact/ and NEAR_U/exact/ (exact rational LP re-solve of the
recorded basis at the exact stratum angles, or at rationalised angles for SLP-refined float-angle
states with max_den 1e6 and 1e9), own exact check (exact_lpx.check_packing), Sturm comparison with the
algebraic U (master verifier compare_reference), master verifier, and master verifier
--require-improvement (expected exit 1 unless an improvement is certified).
python retain_scan_v2.py [--no-exact]
"""
import json, glob, os, sys, hashlib, re, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
UF = 4.675530093604551
NEAR = 1e-6
FIELDS = ('L', 'L_refined', 'L_grid', 'bestL', 'coldBest', 'seededBest', 'globalBest',
          'L_float_walk', 'L_float_refined_optimum', 'L_float_at_rational_angles')


def classify(v):
    if not isinstance(v, (int, float)):
        return None
    if v < UF:
        return 'apparent'
    if v <= UF + NEAR:
        return 'near'
    return None


def sha(b):
    return hashlib.sha256(b).hexdigest()


def configs_by_log():
    m = {}
    for f in sorted(glob.glob(str(HERE / 'configs' / '*.json'))):
        c = json.load(open(f, encoding='utf-8'))
        if c.get('campaign_id') and c.get('out_dir'):
            m[(Path(c['out_dir']).as_posix(), c['campaign_id'])] = (Path(f).relative_to(HERE).as_posix(), c)
    return m


def scan_values(obj, path=''):
    """yield (fieldpath, value) for every numeric side-like field, recursively"""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ('state', 'bestState', 'init_seeds'):
                continue
            p = path + '.' + k if path else k
            if k in FIELDS and isinstance(v, (int, float)):
                yield p, v
            elif k == 'refined' and isinstance(v, list):
                for q, w in enumerate(v):
                    if isinstance(w, (int, float)):
                        yield '%s[%d]' % (p, q), w
                    else:
                        yield from scan_values(w, '%s[%d]' % (p, q))
            elif isinstance(v, (dict, list)):
                yield from scan_values(v, p)
    elif isinstance(obj, list):
        for q, w in enumerate(obj):
            yield from scan_values(w, '%s[%d]' % (path, q))


def main():
    do_exact = '--no-exact' not in sys.argv
    cmap = configs_by_log()
    retained, band = [], []
    files = sorted(glob.glob(str(HERE / 'runs' / '**' / '*.jsonl'), recursive=True))
    files += sorted(glob.glob(str(HERE / 'runs' / '*.out')))
    files += [str(HERE / 'gate_a' / 'e1v_lp_float.json')]
    files += sorted(glob.glob(str(HERE / 'exact' / '*.exact_record.json')))
    tslp = HERE / 'logs' / 'test_slp_resume.txt'
    manifest = []
    for f in files:
        rel = Path(f).relative_to(HERE).as_posix()
        raw = open(f, 'rb').read()
        manifest.append({'file': rel, 'sha256': sha(raw), 'bytes': len(raw)})
        text = raw.decode('utf-8')
        if f.endswith('.json'):
            lines = [text]
        else:
            lines = text.splitlines()
        cfg = None
        if rel.endswith('.jsonl'):
            cfg = cmap.get((Path(rel).parent.as_posix(), Path(rel).stem))
        for ln, line in enumerate(lines, 1):
            s = line.strip()
            if not s.startswith('{'):
                continue
            try:
                r = json.loads(s)
            except json.JSONDecodeError:
                continue
            hits = [(p, v, classify(v)) for p, v in scan_values(r)]
            hits = [h for h in hits if h[2]]
            res = r.get('residuals')
            if isinstance(res, dict) and r.get('type') in ('record', 'refined'):
                mr = min(res.get('wall', 0), res.get('pair', 0))
                if -1e-9 < mr < 0:
                    band.append({'file': rel, 'line': ln, 'line_sha256': sha(line.encode('utf-8')), 'type': r.get('type'),
                                 'point': r.get('point'), 'L': r.get('L', r.get('L_refined')), 'residuals': res})
            if hits:
                cls = 'apparent' if any(h[2] == 'apparent' for h in hits) else 'near'
                retained.append({'class': cls, 'file': rel, 'file_sha256': sha(raw), 'line': ln,
                                 'line_sha256': sha(line.encode('utf-8')), 'type': r.get('type', Path(rel).suffix),
                                 'point': r.get('point', r.get('id')), 'fields': [[p, repr(v), c] for p, v, c in hits],
                                 'config': cfg[0] if cfg else None, 'numeric_original': r})
    # console output of the SLP smoke test (re-run at resume; the 19:17 run was not logged)
    if tslp.exists():
        raw = open(tslp, 'rb').read()
        manifest.append({'file': tslp.relative_to(HERE).as_posix(), 'sha256': sha(raw), 'bytes': len(raw)})
        for ln, line in enumerate(raw.decode('utf-8').splitlines(), 1):
            m = re.search(r'refined L ([0-9.eE+-]+)', line)
            if m and classify(float(m.group(1))):
                retained.append({'class': classify(float(m.group(1))), 'file': tslp.relative_to(HERE).as_posix(), 'line': ln,
                                 'line_sha256': sha(line.encode('utf-8')), 'type': 'console', 'fields': [['refined L', m.group(1), classify(float(m.group(1)))]],
                                 'numeric_original': line, 'note': 'test_slp.js SLP refinement of the E1V system at float angles (no state logged; '
                                 'the same system is reconstructed exactly in gate_a/ and the FAM/E1S exports)'})
    for k, r in enumerate(retained):
        r['id'] = 'RETRO-%04d' % (k + 1)
    os.makedirs(HERE / 'FROZEN', exist_ok=True)
    os.makedirs(HERE / 'NEAR_U', exist_ok=True)
    fa = HERE / 'FROZEN' / 'retro_apparent.jsonl'
    fn = HERE / 'NEAR_U' / 'retro_near.jsonl'
    for p in (fa, fn):
        if p.exists():
            raise SystemExit('refusing to overwrite retained numeric originals: %s' % p)
    with open(fa, 'w', encoding='utf-8', newline='\n') as ha, open(fn, 'w', encoding='utf-8', newline='\n') as hn:
        for r in retained:
            (ha if r['class'] == 'apparent' else hn).write(json.dumps(r) + '\n')
    json.dump({'rule': 'residual band (-1e-9, 0), all logged record/refined lines', 'n': len(band), 'entries': band},
              open(HERE / 'NEAR_U' / 'retro_residual_band_index.json', 'w', encoding='utf-8', newline='\n'), indent=0)
    summary = {'U_algebraic': 'root of inputs/reference_U.json in (9351/2000, 11689/2500), 4.6755300936045509516341...',
               'U_float': UF, 'near_band': NEAR, 'scanned_files': manifest,
               'n_apparent_lines': sum(r['class'] == 'apparent' for r in retained),
               'n_near_lines': sum(r['class'] == 'near' for r in retained),
               'n_residual_band_records': len(band),
               'logging_granularity_of_v1_runners': ('walk.js/walkcore.js v1 logged a state only at the first occurrence of its '
                   '9-decimal L key per grid point (record_L 4.70), per-start bests with a 1e-10 improvement hysteresis, and '
                   'point/summary bests; states sharing a logged 9-decimal key were not logged individually. v2 runners retain '
                   'every state below U_float + 1e-6 without deduplication.')}
    if do_exact:
        summary['exact'] = exact_reconstructions(retained, cmap)
    json.dump(summary, open(HERE / 'FROZEN' / 'RETRO_SUMMARY.json', 'w', encoding='utf-8', newline='\n'), indent=1)
    print(json.dumps({k: v for k, v in summary.items() if k not in ('scanned_files', 'exact')}))
    if do_exact:
        ex = summary['exact']
        print(json.dumps({'n_exact': len(ex), 'any_less': any(e.get('compare_U') == 'less' for e in ex),
                          'all_reqimp_exit1': all((e.get('require_improvement') or {}).get('exit') == 1 for e in ex if 'require_improvement' in e)}))


def stratum_for(r, cfg):
    if cfg is None:
        return None
    if 'stratum' in cfg:
        return cfg['stratum']
    pid = r['numeric_original'].get('point', r['numeric_original'].get('id'))
    for p in cfg.get('points', []):
        if p['id'] == pid:
            return p['stratum']
    return None


def exact_reconstructions(retained, cmap):
    import exact_lpx as E
    import export_exact as XE
    out = []
    for r in retained:
        o = r['numeric_original']
        if not isinstance(o, dict):
            out.append({'id': r['id'], 'status': 'no state (console value)', 'see': r.get('note')})
            continue
        cfgp = r.get('config')
        cfg = json.load(open(HERE / cfgp, encoding='utf-8')) if cfgp else None
        t = o.get('type')
        sub = 'FROZEN' if r['class'] == 'apparent' else 'NEAR_U'
        XE.EXD = str(HERE / sub / 'exact')
        os.makedirs(XE.EXD, exist_ok=True)
        jobs = []
        st = stratum_for(r, cfg)
        if t == 'record' and st is not None:
            jobs.append(('record', o, st, None))
        elif t == 'point' and o.get('bestState') and st is not None:
            jobs.append(('record', {'state': o['bestState'], 'L': o['bestL']}, st, None))
        elif t == 'refined' and st is not None:
            jobs.append(('refined', o, st, 10 ** 6))
            jobs.append(('refined', o, st, 10 ** 9))
        if not jobs:
            out.append({'id': r['id'], 'type': t, 'status': 'no state in this line',
                        'see': 'the state of this value is the logged record/refined line of the same file with the same point '
                               '(float-equal L); its exact reconstruction is listed under that line id'})
            continue
        for mode, rec, stt, md in jobs:
            name = '%s_%s%s' % (r['id'], mode, '' if md is None else '_d%d' % len(str(md)))
            if mode == 'record':
                ex = XE.export_record(rec, stt, name, meta={'retained_id': r['id'], 'source': r['file'], 'line': r['line']})
            else:
                ex = XE.export_refined(rec, stt, name, max_den=md, meta={'retained_id': r['id'], 'source': r['file'], 'line': r['line']})
            ent = {'id': r['id'], 'mode': mode, 'max_den': md, 'name': name,
                   **{k: ex.get(k) for k in ('status', 'candidate_path', 'candidate_sha256', 'L', 'L_float', 'compare_U', 'own_check',
                                             'master_verifier', 'fallback', 'L_float_at_rational_angles', 'cell_optimal_exact')}}
            if ex.get('candidate_path'):
                code, res = E.run_master(str(HERE / ex['candidate_path']), require_improvement=True)
                ent['require_improvement'] = {'exit': code, 'strict_improvement': res.get('strict_improvement_over_reference'),
                                              'comparison_to_reference_U': res.get('comparison_to_reference_U')}
                ent['candidate_path'] = Path(ex['candidate_path']).as_posix() if not os.path.isabs(ex['candidate_path']) else \
                    Path(ex['candidate_path']).relative_to(HERE).as_posix()
            out.append(ent)
            print(r['id'], mode, md, ent.get('L_float'), ent.get('compare_U'), (ent.get('master_verifier') or {}).get('geometry'),
                  (ent.get('require_improvement') or {}).get('exit'), flush=True)
    return out


if __name__ == '__main__':
    main()
