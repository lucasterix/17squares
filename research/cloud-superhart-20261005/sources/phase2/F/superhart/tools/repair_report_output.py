"""Repariert doppelte stdout-Ausgabe, ohne Prüfaussagen zu verändern.

Einige Aufrufe leiteten stdout auf die JSON-Datei um, die der Prüfer selbst
schreibt. Das erste vollständige JSON-Objekt blieb erhalten; nur ein Rest des
formatierten Objekts wurde angehängt. Rohbytes werden davor SHA-gebunden gesichert.
"""
import argparse, hashlib, json
from pathlib import Path

def main():
    ap=argparse.ArgumentParser();ap.add_argument('reports',nargs='+');a=ap.parse_args()
    records=[]
    for name in a.reports:
        p=Path(name);raw=p.read_bytes()
        try: json.loads(raw);continue
        except json.JSONDecodeError: pass
        d,end=json.JSONDecoder().raw_decode(raw.decode())
        assert d['status'].startswith('PASS_EXACT_') and d.get('certificate_sha256')
        digest=hashlib.sha256(raw).hexdigest()
        saved=Path('data/report_raw_'+digest+'.txt');saved.write_bytes(raw)
        p.write_text(json.dumps(d,indent=2)+'\n')
        records.append(dict(report=name,raw_file=str(saved),raw_sha256=digest,
                            decoded_end=end,certificate_sha256=d['certificate_sha256'],
                            repaired_sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    if records:
        audit=Path('data/report_output_repairs.json')
        previous=json.loads(audit.read_text()) if audit.exists() else []
        audit.write_text(json.dumps(previous+records,indent=2)+'\n')
    print(json.dumps(records))

if __name__=='__main__':main()
