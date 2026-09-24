"""cons-frame exact admission batch, version admit_batch_v1 (driver only; decisions by tools/exact_admit_v1.py, the
verbatim cons-obst tool @e51c611d, sha256 e64ca624...8594: own Fraction check + own Sturm comparison with the algebraic
U + master verifier geometry, and --require-improvement for FROZEN records / rational sides below U).
usage: python tools/admit_batch_v1.py OUTDIR INDEX.json FILE.json [FILE.json ...]
"""
import sys, os, json, hashlib
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'tools'))
import exact_admit_v1 as XA  # noqa: E402

def main():
    outdir, index = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    rows = []
    for src in sys.argv[3:]:
        try:
            rec = XA.decide(src, outdir)
            r = {'source': rec['source'], 'retention_class': rec.get('retention_class'), 'float_L': rec['float_L'],
                 'raw_feasible': rec['raw']['own_feasible'], 'raw_cmp': rec['raw']['own_cmp_U'], 'raw_verifier': rec['raw']['verifier']['geometry'],
                 'dil_feasible': rec.get('dilated', {}).get('own_feasible'), 'dil_cmp': rec.get('dilated', {}).get('own_cmp_U'),
                 'dil_verifier': rec.get('dilated', {}).get('verifier', {}).get('geometry'),
                 'require_improvement_exits': [rec[k]['verifier_require_improvement']['exit'] for k in ('raw', 'dilated') if k in rec and 'verifier_require_improvement' in rec[k]],
                 'exact_improvement': rec['exact_improvement'], 'agree': rec['own_and_master_agree']}
        except Exception as e:  # recorded, never silently dropped
            r = {'source': src, 'error': repr(e)[:300]}
        rows.append(r)
        print(json.dumps(r)[:240], flush=True)
    summ = {'n': len(rows), 'errors': sum('error' in r for r in rows), 'exact_improvements': sum(bool(r.get('exact_improvement')) for r in rows),
            'all_agree': all(r.get('agree') for r in rows if 'error' not in r),
            'feasible_after_dilation_or_raw': sum(bool(r.get('raw_feasible') or r.get('dil_feasible')) for r in rows)}
    with open(index, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'tool': 'tools/admit_batch_v1.py', 'exact_admit_sha256': hashlib.sha256(open(os.path.join(HERE, 'tools', 'exact_admit_v1.py'), 'rb').read()).hexdigest(), 'summary': summ, 'rows': rows}, f, indent=1)
    print(json.dumps(summ))

if __name__ == '__main__':
    main()
