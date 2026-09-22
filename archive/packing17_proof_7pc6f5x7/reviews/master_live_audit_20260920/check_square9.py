"""Exact local countercertificate to the claim that all rotations are frozen.

Uses the snapshotted rational field definitions, not their stress/contact code.
No numerical solver, external dependency, network, or source-file mutation.
This checks a motion at the candidate, not optimality or complete feasibility.
"""
from fractions import Fraction as F
from pathlib import Path
import ast
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
SNAP = HERE / "snapshot"
sys.path.insert(0, str(SNAP))
source = (SNAP / "root_stress_exact.py").read_text()
tree = ast.parse(source)
stop = next(node.lineno for node in tree.body
            if isinstance(node, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "NV" for t in node.targets))
env = {}
exec(compile("\n".join(source.splitlines()[:stop-1]),
             "snapshotted_field_and_coordinates", "exec"), env)

# Independently establish uniqueness of the selected algebraic root using the
# earlier audit's pure rational Sturm functions (without running its main).
prior = HERE.parent / "master_20260920/audit_repro.py"
oldenv = {"__file__": str(prior), "__name__": "audit_library"}
exec(compile(prior.read_text(), str(prior), "exec"), oldenv)
pt = list(reversed(env["PT"]))
chain = oldenv["sturm"](pt)
assert oldenv["variations"](chain, F(3,8))-oldenv["variations"](chain,F(1,2)) == 1

SQ = env["SQ"]
kadd, ksub, kmul = (env[s] for s in ("kadd", "ksub", "kmul"))
kconst, ksign, kzero = (env[s] for s in ("kconst", "ksign", "kzero"))
vert, nrm = env["vert"], env["nrm"]
for i, expected in [(2,(F(1,2),F(1,2),1,0)),
                    (6,(F(1,2),F(3,2),1,0)),
                    (9,(F(3,2),F(1,2),1,0))]:
    assert all(kzero(ksub(a,kconst(b))) for a,b in zip(SQ[i],expected))
assert ksign(ksub(env["L"], kconst(4))) == 1

def gaps(o,m,q):
    nx,ny = nrm(o,m)
    return [ksub(kadd(kmul(nx,ksub(px,SQ[o][0])),
                      kmul(ny,ksub(py,SQ[o][1]))),kconst(F(1,2)))
            for px,py in (vert(q,k) for k in range(4))]

data=[]
for j in range(17):
    if j in (2,6,9):
        continue
    found=None
    for o,q in ((9,j),(j,9)):
        for m in range(4):
            gs=gaps(o,m,q)
            if all(ksign(ksub(g,kconst(F(1,100)))) == 1 for g in gs):
                found={"other_square":j,"branch":[o,m,q],
                       "all_four_margins_strictly_greater_than":"1/100"}
                break
        if found:
            break
    assert found is not None, j
    data.append(found)

# h(e)=(cos(e)+sin(e))/2, a9(e)=(1+h(e),h(e)), theta9(e)=e.
# For 0<=e<=1/1000 its box lies in [1,1+sqrt(2)] x [0,sqrt(2)].
# Thus it stays to the right of squares 2 and 6. Relative to e=0,
# Hausdorff displacement <= sqrt(2)*e < 1/100, preserving each certified
# strict separating line against all fourteen other squares.
result={"status":"EXACT_CHECK_PASSED", "root_uniqueness":"rational Sturm",
        "strict_pair_margin_lower_bound":"1/100", "angle_interval":["0","1/1000"],
        "motion":"theta9=e, center9=(1+(cos(e)+sin(e))/2,(cos(e)+sin(e))/2)",
        "derivative_at_zero":{"dx9":"1/2","dy9":"1/2","dtheta9":"1","dL":"0"},
        "scope":"Preserves the candidate's pair constraints and walls involving square 9; all other squares stay fixed. Not an optimality proof.",
        "separating_witnesses":data,
        "field_source_sha256":hashlib.sha256(source.encode()).hexdigest()}
(HERE/"square9_certificate.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
