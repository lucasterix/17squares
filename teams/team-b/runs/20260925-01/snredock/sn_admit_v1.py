"""SN-REDOCK admission wiring, version sn_admit_v1 (Python 3 standard library only; never run with -O).

Takes one engine record (schema sn_redock_record_v1: the engine's raw float output, or a synthetic control record of
the same schema) and decides it EXACTLY.  Pinned tools (sha256 checked before every use; full commits in
inputs/INPUTS.json):
  inputs/retro/exact_admit_n_v2.py            (2c9ec41a..., 960eb2a2...)  executed IN-PROCESS via its decide() -- the
      function its own CLI main() calls -- because a CLI call would add a third live process under the controller;
      it runs its versioned verifier inputs/retro/verify_rational_packing_n_v2.py (4ff58184...) as a subprocess and
      reads inputs/retro/inputs/reference_U.json (5442c892...).
  inputs/master/verify_rational_packing.py     (00050cfb..., f81c4eab...)  master verifier, CLI subprocess, with its
      own inputs/master/reference_U.json (5442c892...); compares to the algebraic U.
  inputs/teamA/admit_indep_R2.py               (dad9678a..., 6549fc62...)  Team A independent checker, CLI subprocess,
      run with --require-improvement for EVERY exact file whose master comparison to U is 'less' (any L < U claim)
      and, in controls, on given exact files.
Stage-P criterion (reference rat:11689/2500 = V):
  SUCCESS  iff  (1) the record's rigid_zero_overlap is true (core_v1 energy exactly 0 at the search side and the
  fresh-kernel recheck bit-equal) AND (2) exact_admit_n_v2 (reference rat:V) finds an exactly feasible file (raw, or
  dilated by its dilation lemma) with own check feasible, verifier-v2 geometry PASS, own and verifier comparisons
  agreeing and in {less, equal} AND (3) the master verifier gives geometry PASS on the SAME exact file AND (4) its
  side L_exact <= V (Fraction comparison here).  A zero float energy or a small residual alone is never success.
  --force (controls only) runs the exact path even without (1); a forced record can never be SUCCESS (its decision is
  CONTROL_FORCED_MEETS_SIDE_CRITERION or CONTROL_FORCED_REJECTED_<reason>); the controller counts only the exact
  string 'SUCCESS' of non-forced, non-synthetic Stage-P records.
Improvement route (S3): if the master verifier compares an admitted exact file 'less' than U, or if the float tight
  side of a rigid-zero-overlap record is below U + 1e-6 (then the record translated to its bounding box is decided
  with exact_admit_n_v2 --reference U), the claim is re-checked by the master verifier --require-improvement and by
  Team A's admit_indep_R2.py --require-improvement; 'S3' is set only if all agree ('less' everywhere).  Any
  disagreement sets 'S4' (escalate).  The M4 classification (k, short-neighbour graph) of every exact file is
  recomputed from its actual rational poses (sn_classify_v1.classify_exact); consistency flags set 'S4'.
usage: python sn_admit_v1.py RECORD.json OUTDIR [--force] [--diagnose]
  --diagnose: also list every conflict of an infeasible raw exact file (verifier v2 --all-conflicts).
Writes OUTDIR/<id>_sn_decision.json and prints a one-line summary.
"""
import argparse, hashlib, importlib.util, json, math, os, subprocess, sys, time, traceback
sys.dont_write_bytecode = True  # keep pinned directories free of __pycache__
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sn_classify_v1 as C  # noqa: E402

V = F(11689, 2500)
REF_V = 'rat:11689/2500'
U_FLOAT = 4.67553009360455
PINS = {
    'exact_admit_n_v2': ('inputs/retro/exact_admit_n_v2.py', '960eb2a2d8d6a9b40e79df42120cb9a3402d366ce6343aa29be713f63c8e1499'),
    'verifier_v2': ('inputs/retro/verify_rational_packing_n_v2.py', '4ff5818475863bd0e4215d1b139aa4a8f3a64f554bc45e035e29078d0fd3e5c4'),
    'retro_reference_U': ('inputs/retro/inputs/reference_U.json', '5442c89227944035f707f2ef763840ab898d64401289fade4b9397d4d817fa47'),
    'master_verifier': ('inputs/master/verify_rational_packing.py', 'f81c4eabb5a64bf99849250db3e05117586bf17b873157c4ab4af9edc6c4904a'),
    'master_reference_U': ('inputs/master/reference_U.json', '5442c89227944035f707f2ef763840ab898d64401289fade4b9397d4d817fa47'),
    'teamA_admit_indep_R2': ('inputs/teamA/admit_indep_R2.py', '6549fc62fe51cdc2ac2f1db82a45b90248b61260867ac4032f398611796687ae'),
    'sn_classify_v1': ('sn_classify_v1.py', None),
}


def sha_file(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def check_pins():
    out = {}
    for k, (rel, exp) in PINS.items():
        h = sha_file(os.path.join(HERE, *rel.split('/')))
        if exp is not None and h != exp:
            raise RuntimeError(f'pinned tool changed: {rel} {h}')
        out[k] = {'path': rel, 'sha256': h}
    return out


_EA = None


def exact_admit():
    global _EA
    if _EA is None:
        p = os.path.join(HERE, 'inputs', 'retro', 'exact_admit_n_v2.py')
        if sha_file(p) != PINS['exact_admit_n_v2'][1]:
            raise RuntimeError('exact_admit_n_v2.py changed')
        spec = importlib.util.spec_from_file_location('exact_admit_n_v2_pinned', p)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _EA = mod
    return _EA


def run_json(args):
    p = subprocess.run([sys.executable] + args, capture_output=True, text=True)
    try:
        o = json.loads(p.stdout)
    except Exception:
        o = {'unparsed_stdout': p.stdout[-2000:], 'stderr': p.stderr[-2000:]}
    return p.returncode, o


def master_verify(path, require=False):
    mv = os.path.join(HERE, 'inputs', 'master', 'verify_rational_packing.py')
    if sha_file(mv) != PINS['master_verifier'][1]:
        raise RuntimeError('master verifier changed')
    code, o = run_json([mv, path] + (['--require-improvement'] if require else []))
    o.pop('pair_witnesses', None)
    return {'exit': code, 'geometry': o.get('geometry'), 'comparison_to_reference_U': o.get('comparison_to_reference_U'),
            'strict_improvement': o.get('strict_improvement_over_reference'), 'L': o.get('L'), 'reason': o.get('reason'),
            'pair': o.get('pair'), 'input_sha256': o.get('input_sha256'), 'error': o.get('error')}


def teamA(path, require=True):
    ta = os.path.join(HERE, 'inputs', 'teamA', 'admit_indep_R2.py')
    if sha_file(ta) != PINS['teamA_admit_indep_R2'][1]:
        raise RuntimeError('admit_indep_R2.py changed')
    p = subprocess.run([sys.executable, ta, path] + (['--require-improvement'] if require else []), capture_output=True, text=True)
    return {'exit': p.returncode, 'stdout_tail': p.stdout[-3000:], 'stderr_tail': p.stderr[-1000:],
            'require_improvement': require}


def all_conflicts(path):
    v2 = os.path.join(HERE, 'inputs', 'retro', 'verify_rational_packing_n_v2.py')
    code, o = run_json([v2, path, '--all-conflicts'])
    return {'exit': code, 'geometry': o.get('geometry'), 'overlapping_pairs': [q['pair'] for q in o.get('overlapping_pairs', [])],
            'n_wall_violations': o.get('n_wall_violations')}


def float_tight(cfg):
    xs, ys = [], []
    for s in cfg['squares']:
        x, y, t = float(s['x']), float(s['y']), float(s['theta'])
        c, sn = math.cos(t), math.sin(t)
        for a in (-0.5, 0.5):
            for b in (-0.5, 0.5):
                xs.append(x + c * a - sn * b)
                ys.append(y + sn * a + c * b)
    return max(max(xs) - min(xs), max(ys) - min(ys)), min(xs), min(ys)


def ea_summary(rec, retro_dir):
    out = {'reference': rec['reference'], 'agree': rec['own_and_verifier_agree'], 'exact_feasible_L': rec['exact_feasible_L'],
           'HIT_less_than_reference': rec['HIT']}
    for key in ('raw', 'dilated'):
        r = rec.get(key)
        if r:
            out[key] = {'file': rel(os.path.normpath(os.path.join(retro_dir, r['file']))), 'sha256': r['sha256'], 'L': r['L'],
                        'own_feasible': r['own_feasible'], 'own_cmp': r['own_cmp'], 'own_worst_pair': r['own_worst_pair'],
                        'own_min_pair_float': r['own_min_pair'], 'own_min_wall_float': r['own_min_wall'],
                        'verifier_geometry': r['verifier']['geometry'], 'verifier_comparison': r['verifier']['comparison'],
                        'verifier_exit': r['verifier']['exit']}
            if key == 'dilated':
                out[key]['k'] = r['k']
    return out


def rel(p):
    return os.path.relpath(p, HERE).replace(os.sep, '/')


def absp(r):
    return os.path.join(HERE, *r.split('/'))


def feasible_file(s):
    for key in ('raw', 'dilated'):
        r = s.get(key)
        if r and r['own_feasible'] and r['verifier_geometry'] == 'PASS':
            return key, r
    return None, None


def decide(record_path, outdir, force=False, diagnose=False):
    t0 = time.process_time()
    os.makedirs(outdir, exist_ok=True)
    raw = open(record_path, 'rb').read()
    rec = json.loads(raw)
    if rec.get('schema') != 'sn_redock_record_v1':
        raise ValueError('not an sn_redock_record_v1')
    rid = rec['job']['id']
    out = {'tool': 'sn_admit_v1.py', 'tool_sha256': sha_file(os.path.abspath(__file__)), 'pins': check_pins(),
           'record': os.path.relpath(record_path, HERE).replace(os.sep, '/'), 'record_sha256': hashlib.sha256(raw).hexdigest(),
           'id': rid, 'synthetic_control': bool(rec.get('synthetic_control')), 'forced': force,
           'stage_criterion': 'exact side <= V = 11689/2500 via exact_admit_n_v2 ' + REF_V + ' + master verifier',
           'rigid_gate': rec.get('rigid_zero_overlap') is True, 'S3': False, 'S4': False, 'S4_reasons': []}
    if not out['rigid_gate'] and not force:
        out['decision'] = 'FAILURE_NO_RIGID_ZERO'
        out['cpu_seconds_self'] = time.process_time() - t0
        return finish(out, outdir, rid)
    try:
        cfg = rec['config_for_admission']
        cpath = os.path.join(outdir, f'{rid}_config.json')
        with open(cpath, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(cfg, f, indent=1)
            f.write('\n')
        out['config_file'] = {'file': os.path.relpath(cpath, HERE).replace(os.sep, '/'), 'sha256': sha_file(cpath)}
        EA = exact_admit()
        ea = EA.decide(cpath, outdir, 17, REF_V, 'auto', None)
        retro_dir = os.path.dirname(EA.__file__)
        s = ea_summary(ea, retro_dir)
        out['exact_admit_V'] = s
        if diagnose and s.get('raw') and not s['raw']['own_feasible']:
            out['raw_all_conflicts'] = all_conflicts(absp(s['raw']['file']))
        key, r = feasible_file(s)
        if r is None:
            decision = 'FAILURE_NOT_EXACTLY_FEASIBLE'
        else:
            out['exact_file'] = {'stage': key, 'file': r['file'], 'sha256': r['sha256']}
            if sha_file(absp(r['file'])) != r['sha256']:
                raise RuntimeError('exact file changed after exact_admit_n_v2 wrote it')
            mv = master_verify(absp(r['file']))
            out['master_verifier'] = mv
            Lx = F(r['L'])
            out['L_exact'] = str(Lx)
            out['L_exact_float'] = float(Lx)
            out['L_exact_le_V'] = Lx <= V
            data = json.load(open(absp(r['file'])))
            Lc, rows = C.exact_rows(data)
            cls = C.classify_exact(rows)
            out['classification_exact'] = cls
            flags = C.consistency_flags(Lc, cls)
            out['consistency_flags'] = flags
            if flags:
                out['S4'] = True
                out['S4_reasons'].append('consistency flags on an exactly admitted packing: ' + '; '.join(flags))
            if mv['geometry'] != 'PASS':
                decision = 'FAILURE_MASTER_VERIFIER'
                out['S4'] = True
                out['S4_reasons'].append('exact_admit_n_v2 feasible but master verifier ' + str(mv['geometry']))
            elif not s['agree'] or r['own_cmp'] != r['verifier_comparison']:
                decision = 'FAILURE_DISAGREEMENT'
                out['S4'] = True
                out['S4_reasons'].append('own/verifier-v2 disagreement')
            elif r['own_cmp'] in ('less', 'equal') and Lx <= V:
                decision = 'SUCCESS'
            else:
                decision = 'FAILURE_SIDE_ABOVE_V'
            if mv['geometry'] == 'PASS' and mv['comparison_to_reference_U'] == 'less':
                out['improvement_route'] = improvement(absp(r['file']))
        # tight-side route (only meaningful for a zero-overlap state)
        tight, mx, my = float_tight(cfg)
        out['float_tight_side'] = repr(tight)
        if (out['rigid_gate'] or force) and tight < U_FLOAT + 1e-6:
            tcfg = {'L': repr(tight), 'squares': [{'x': repr(float(q['x']) - mx), 'y': repr(float(q['y']) - my), 'theta': q['theta']}
                                                  for q in cfg['squares']]}
            tdir = os.path.join(outdir, 'tight')
            os.makedirs(tdir, exist_ok=True)
            tpath = os.path.join(tdir, f'{rid}_tight_config.json')
            with open(tpath, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(tcfg, f, indent=1)
                f.write('\n')
            eaU = EA.decide(tpath, tdir, 17, 'U', 'auto', None)
            sU = ea_summary(eaU, retro_dir)
            out['tight_route'] = {'config': os.path.relpath(tpath, HERE).replace(os.sep, '/'), 'exact_admit_U': sU}
            k2, r2 = feasible_file(sU)
            if r2 is not None and r2['own_cmp'] == 'less':
                out['tight_route']['improvement_route'] = improvement(absp(r2['file']))
        for route in (out.get('improvement_route'), (out.get('tight_route') or {}).get('improvement_route')):
            if route:
                if route['all_agree_less']:
                    out['S3'] = True
                else:
                    out['S4'] = True
                    out['S4_reasons'].append('L < U claim not confirmed by every checker')
        if force:
            # a forced (control) record is never a success, whatever the exact outcome
            decision = 'CONTROL_FORCED_MEETS_SIDE_CRITERION' if decision == 'SUCCESS' else 'CONTROL_FORCED_REJECTED_' + decision
        out['decision'] = decision
    except Exception:
        out['decision'] = 'FAILURE_ADMISSION_ERROR'
        out['error'] = traceback.format_exc()[-3000:]
    out['cpu_seconds_self'] = time.process_time() - t0
    return finish(out, outdir, rid)


def improvement(path):
    mv = master_verify(path, require=True)
    ta = teamA(path, require=True)
    agree = mv['exit'] == 0 and mv['comparison_to_reference_U'] == 'less' and ta['exit'] == 0
    return {'file': os.path.relpath(path, HERE).replace(os.sep, '/'), 'sha256': sha_file(path), 'master_verifier_require_improvement': mv,
            'teamA_admit_indep_R2_require_improvement': ta, 'all_agree_less': agree}


def finish(out, outdir, rid):
    p = os.path.join(outdir, f'{rid}_sn_decision.json')
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    out['_decision_file'] = p
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('record')
    ap.add_argument('outdir')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--diagnose', action='store_true')
    a = ap.parse_args()
    o = decide(a.record, a.outdir, a.force, a.diagnose)
    print(json.dumps({'id': o['id'], 'decision': o['decision'], 'L_exact': o.get('L_exact'), 'S3': o['S3'], 'S4': o['S4'],
                      'k_exact': (o.get('classification_exact') or {}).get('k')}))
    return 0


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('never run with -O')
    sys.exit(main())
