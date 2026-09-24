"""Compare own replay of the GR-only U chain with the producer's committed-to-be records (all fields but ms/src_ms)."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent; O = H.parent / 'cons-infl'
pairs = [('replay/A/starts.jsonl', 'campaigns/C1v4/gr_s1703/starts.jsonl', lambda r: r['start'] == 323),
         ('replay/B/starts.jsonl', 'campaigns/C1v4/wp_r0/starts.jsonl', lambda r: r['rank'] == 0),
         ('replay/C/starts.jsonl', 'campaigns/C1v4/s3_r0_Na10000/starts.jsonl', lambda r: True)]
out = {}
drop = ('ms', 'src_ms')
for mine, theirs, sel in pairs:
    a = [json.loads(l) for l in (H / mine).read_text(encoding='utf-8').splitlines()]
    b = [json.loads(l) for l in (O / theirs).read_text(encoding='utf-8').splitlines()]
    b = [r for r in b if sel(r)]
    a0 = {k: v for k, v in a[0].items() if k not in drop}; b0 = {k: v for k, v in b[0].items() if k not in drop}
    diff = sorted(k for k in set(a0) | set(b0) if a0.get(k) != b0.get(k))
    out[mine] = {'vs': theirs, 'n_mine': len(a), 'n_theirs_selected': len(b), 'identical_but_ms': not diff, 'differing': diff,
                 'L_final_raw_mine': a[0]['L_final_raw'], 'L_final_raw_theirs': b[0]['L_final_raw']}
nm = [json.loads(l) for l in (H / 'replay/NEAR_U').glob('*.jsonl').__next__().read_text(encoding='utf-8').splitlines()] if (H / 'replay/NEAR_U').exists() else []
th = [json.loads(l) for l in (O / 'NEAR_U/C1v4S3_wp_s1722_r0.jsonl').read_text(encoding='utf-8').splitlines()]
strip = lambda r: {k: v for k, v in r.items() if k not in ('source_commit', 'batch')}
out['NEAR_U_stage3'] = {'mine': len(nm), 'theirs': len(th), 'identical_except_source_commit_batch': [strip(x) for x in nm] == [strip(y) for y in th]}
print(json.dumps(out, indent=1))
(H / 'replay_compare.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
