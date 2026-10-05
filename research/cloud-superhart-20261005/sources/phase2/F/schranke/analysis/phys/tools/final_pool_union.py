"""Exakte Vereinigung bereits vollständig geprüfter kompatibler Teillisten."""
import hashlib
import json
import os
from pathlib import Path

S = Path(os.environ["S"])
def read(p):
    return json.loads(p.read_text())
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
groups = {}
for p in sorted((S / "data").glob("*_multi_profile.json")):
    check = p.with_name(p.stem + "_js_verify.json")
    if not check.exists():
        continue
    d, v = read(p), read(check)
    assert v["status"] == "PASS_BIGINT_PARTIAL_MULTI_PROFILE_COVER"
    assert v["package_sha256"] == sha(p)
    signature = json.dumps([d["parent_classes"],d["enumeration"],
        [[(d["band_classes"][i]["box"],d["band_classes"][i]["k0"],d["band_classes"][i]["k1"]) for i in g] for g in d["groups"]]],sort_keys=True)
    key = (d["pilot_index"],signature)
    groups.setdefault(key, []).append((p, check, d))
for (index,signature), packs in groups.items():
    V = packs[0][2]["V"]
    assert all(d["V"]==V for _,_,d in packs)
    covered = sorted(set().union(*(set(d["covered_indices"]) for _,_,d in packs)))
    out = dict(type="diagnostic_union_of_exact_partial_lists_v1",
        evidence="VERIFIZIERT-EXAKT, endliche Vereinigung zuvor geprüfter Listen",
        pilot_index=index, source_node=packs[0][2]["source_node"],
        fam=packs[0][2]["fam"],signature=signature,
        packages=[dict(path=str(p.relative_to(S)),sha256=sha(p),
            verifier=str(check.relative_to(S)),verifier_sha256=sha(check)) for p,check,_ in packs],
        V=V,covered=len(covered),remaining=V-len(covered),
        covered_indices=covered,full_node_closed=len(covered)==V)
    path=S/"data"/f"exact_union_{index}.json"
    path.write_text(json.dumps(out,indent=2))
    print(json.dumps({k:v for k,v in out.items() if k not in ["signature","covered_indices","packages"]}))
