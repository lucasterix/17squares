"""Mac-Übergabe prüfen: portable Pfade, rationales Replay und Negativkontrollen."""
import json
import os
import resource
import subprocess
import time
from pathlib import Path

S=Path(os.environ["S"])
report=json.loads((S/"HANDOVER.json").read_text())
started=time.process_time()
before=resource.getrusage(resource.RUSAGE_CHILDREN)
checks=[]
for item in report["exact_partial_certificates"]:
    cmd=[os.environ["PY"],str(S/"tools/profile_replay.py"),"--verify",str(S/item["partial_tree"])]
    result=subprocess.run(cmd,capture_output=True,text=True,cwd=S,timeout=60)
    assert result.returncode==0,(item["base"],result.stderr)
    out=json.loads(result.stdout)
    assert out["status"]=="PASS_PARTIAL_REPLAY_AND_LEAF_BINDING" and not out["full_node_closed"]
    checks.append(dict(base=item["base"],status="PASS_LOCAL_PORTABLE_REPLAY",certificate_sha256=item["certificate_sha256"]))
result=subprocess.run([os.environ["PY"],str(S/"tools/pool_negative_controls.py")],capture_output=True,text=True,cwd=S,timeout=60)
assert result.returncode==0,result.stderr
negative=json.loads(result.stdout)
assert len(negative)==8 and all(r["status"]=="REJECTED_AS_REQUIRED" for r in negative)
after=resource.getrusage(resource.RUSAGE_CHILDREN)
cpu=time.process_time()-started+after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime
out=dict(status="PASS_LOCAL_DELIVERY_REPLAY_AND_NEGATIVE_CONTROLS",host="Mac",checks=checks,negative_controls=negative,cpu_seconds=cpu,
    limitation="Portable Replay und Dateibindung wurden lokal geprüft. Die teuren unabhängigen Geometrieprüfungen stammen aus den vollständigen Remote-Protokollen; ganze Eltern bleiben offen.")
(S/"data/local_delivery_checks.json").write_text(json.dumps(out,indent=2))
print(json.dumps(dict(status=out["status"],profiles=len(checks),negative_controls=len(negative),cpu_seconds=cpu)))
