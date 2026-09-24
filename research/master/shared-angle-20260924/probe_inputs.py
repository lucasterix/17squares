"""Bounded relevance probe of 23 pinned historical witnesses, offline."""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json
from shared_sine import pair_intervals,common_intervals,s2_passes,rational_frame

HERE=Path(__file__).resolve().parent


def main():
    records=[]
    for src in json.loads((HERE/'INPUTS.json').read_text()):
        raw=(HERE/src['local_path']).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=src['sha256']:
            raise ValueError('pinned input hash mismatch')
        d=json.loads(raw)
        if 'squares' in d:
            continue
        row={'file':src['local_path'],'si':d['si']}
        zz=list(map(F,d.get('centres',d.get('centres_abs',[]))))
        n=len(d['m'])
        if len(zz)!=2*(n+14):
            row.update(status='NOT_APPLICABLE_NO_SHARED_NEAR_CENTRES',coordinates=len(zz))
            records.append(row)
            continue
        obs=[]
        for i in range(n):
            c,s=rational_frame(F(d['m'][i]))
            obs.append(((zz[2*i],zz[2*i+1]),c,s*d['signs'][i],F(1)))
        checks=[]
        for k in range(14):
            a=(zz[2*(n+k)],zz[2*(n+k)+1])
            iv=[pair_intervals(a,q) for q in obs]
            joint=common_intervals(a,obs)
            checks.append({'near_index':k,'S2_all_pairs_pass':all(s2_passes(a,q) for q in obs),
                           'individual_sine_nonempty':[bool(x) for x in iv],
                           'common_sine_nonempty':bool(joint),
                           'new_shared_sine_rejection':all(iv) and not joint})
        row.update(status='EXACT_FIXED_CENTRE_PROBE',checks=checks,
                   S2_rejects_full_record=any(not x['S2_all_pairs_pass'] for x in checks),
                   joint_rejects_full_record=any(not x['common_sine_nonempty'] for x in checks),
                   shared_sine_rejections=sum(x['new_shared_sine_rejection'] for x in checks))
        records.append(row)
    result={'scope':'Only the pinned fixed poses; no box coverage or complete class closure.',
            'records':records}
    (HERE/'INPUT_PROBE.json').write_text(json.dumps(result,indent=2)+'\n')
    for r in records:
        print(Path(r['file']).name,r['status'],
              {k:r[k] for k in ('S2_rejects_full_record','joint_rejects_full_record','shared_sine_rejections') if k in r})


if __name__=='__main__':
    main()
