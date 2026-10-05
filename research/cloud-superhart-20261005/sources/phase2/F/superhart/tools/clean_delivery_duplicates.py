"""Nur nachgewiesene eigene Duplikate einer falsch strukturierten Kopie entfernen."""
import hashlib
import json
import os
from pathlib import Path

S=Path(os.environ["S"]).resolve()
assert S==Path("/root/superhart")
protected={"tools","code","data","certs","state","logs","tmp","pycache","numba_cache",
           "env.sh","RESULT.md","KURZBERICHT.md","HANDOVER.json","SHA256SUMS.txt",
           "AUFTRAG.md","own_pids.txt","monitor_pid.txt"}
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
removed=[]
preserved=[]
for directory in [S/"tools",S/"code",S/"data"]:
    for source in directory.iterdir():
        target=S/source.name
        if source.name in protected or not target.exists():
            continue
        if source.is_file() and target.is_file() and not source.is_symlink() and not target.is_symlink() and sha(source)==sha(target):
            target.unlink()
            removed.append(str(target.relative_to(S)))
        elif source.is_dir() and target.is_dir() and source.name in {"tbnb_f10_c3","tbnb_f10_c2","tbnb_f9_c4","negative_controls","remote","thm_certs"}:
            paths=list(target.rglob("*"))
            files=[p for p in paths if p.is_file()]
            if any(p.is_symlink() for p in paths) or any(not (source/p.relative_to(target)).is_file() or sha(p)!=sha(source/p.relative_to(target)) for p in files):
                preserved.append(str(target.relative_to(S)))
                continue
            for p in files:
                p.unlink()
            for p in sorted((p for p in paths if p.is_dir()),key=lambda p:len(p.parts),reverse=True):
                p.rmdir()
            target.rmdir()
            removed.append(str(target.relative_to(S))+"/")
        else:
            preserved.append(str(target.relative_to(S)))
out=dict(reason="Eine Mehrquellen-rsync-Kopie hatte Verzeichnisinhalte vorübergehend zusätzlich im eigenen Spiegelwurzelordner abgelegt. Die richtigen Verzeichnisse wurden vollständig kopiert; ausschließlich identische eigene Duplikate wurden entfernt.",removed=removed,preserved=preserved,foreign_paths_changed=False)
(S/"data/delivery_duplicate_cleanup.json").write_text(json.dumps(out,indent=2))
print(json.dumps(dict(removed=len(removed),preserved=preserved,foreign_paths_changed=False)))
