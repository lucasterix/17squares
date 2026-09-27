"""Retrospective paired-path accounting; not a global runtime estimator."""
from pathlib import Path
from fractions import Fraction
import hashlib
import json
import time

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / 'intake/E/le6-cluster-cuts/out'


def summarize(path):
    data = json.loads(path.read_text())
    records = data['per_dive']
    if not records or 'dcut' not in records[0]:
        return None
    ids = [r['i'] for r in records]
    if len(set(ids)) != len(ids):
        raise ValueError(f'Duplicate paired source IDs in {path}')
    old = []
    combined = []
    accepted = []
    for r in records:
        depth = r['D']
        if r['leaf'] == 'INF':
            cut = r['dcut']
            if not 0 <= cut <= depth:
                raise ValueError('Invalid accepted cut depth')
            accepted.append(2**(cut+1)-1)
        else:
            cut = depth
        old.append(2**(depth+1)-1)
        combined.append(2**(cut+1)-1)
    source_name = Path(data['src']).name
    basepath = SOURCE/source_name
    base = json.loads(basepath.read_text()) if basepath.exists() else None
    base_n = None
    if base is not None:
        valid = [r for r in base['per_dive'] if r['end'] and r['end'].startswith('INF')]
        base_n = len(valid)
        for r in records:
            if valid[r['i']]['d'] != r['D']:
                raise ValueError('Mismatched baseline identity')
    ratio = Fraction(sum(old), sum(combined))
    legacy = Fraction(sum(old)*len(accepted), len(old)*sum(accepted)) if accepted else None
    return {
        'file':str(path.relative_to(ROOT.parent)),
        'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'T':data['T'], 'paired_records':len(records),
        'non_inf_with_baseline_fallback':len(records)-len(accepted),
        'source_INF_records_if_available':base_n,
        'unprocessed_source_INF_records_if_available':base_n-len(records) if base_n is not None else None,
        'accepted_suffix_depth_weight_sum':str(sum(accepted)),
        'baseline_depth_weight_sum':str(sum(old)),
        'combined_depth_weight_sum':str(sum(combined)),
        'legacy_selected_depth_weight_ratio':float(legacy) if legacy is not None else None,
        'uncensored_paired_depth_weight_ratio':float(ratio),
        'ratio_exact':str(ratio),
        'historical_replay_cpu_s':data['cpu_s'],
        'historical_replay_calls':data['calls'],
        'is_measured_global_compute_speedup':False,
        'scope':'Selected backwards replay paths; UNKNOWN retains baseline depth; no measured fallback runtime or full tree.'
    }


def main():
    start = time.process_time()
    rows = [row for path in sorted(SOURCE.glob('*_rp_*.json')) if (row := summarize(path))]
    result = {'status':'RETROSPECTIVE_UNCENSORED_ACCOUNTING_ONLY',
              'new_closed_global_cases':0, 'measured_global_compute_savings':None,
              'files':rows, 'audit_cpu_s':time.process_time()-start}
    (ROOT/'cost_audit.json').write_text(json.dumps(result,indent=2)+'\n')
    for r in rows:
        print(Path(r['file']).name, r['paired_records'], r['non_inf_with_baseline_fallback'],
              round(r['legacy_selected_depth_weight_ratio'],3) if r['legacy_selected_depth_weight_ratio'] else None,
              round(r['uncensored_paired_depth_weight_ratio'],3))


if __name__ == '__main__':
    main()
