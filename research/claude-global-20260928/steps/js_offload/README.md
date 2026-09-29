# JS-Nachrechnung der tbnb-Blätter auf dem Server (Auslagerung, ab 29.09.2026)

Die Cloud hat nur 4 Kerne. Die JS-Nachrechnung (`verify_box.js`, zweiter unabhängiger Rechenkern) der Blattzertifikate übernimmt deshalb der Server. Die Cloud prüft weiterhin jedes Blatt exakt in Python und vergleicht die JS-Ergebnisse damit.

## Eingaben

- **Cloud-Familien:** `steps/js_offload/<familie>/{root.json, events.jsonl, lib/*.npy}` auf Branch `claude/epic-wozniak-59y8ab`. Die Cloud aktualisiert sie regelmäßig.
- **Mac/Server-Familien (f10_c*):** eure eigenen Verzeichnisse in `steps/local/`.
- **Code:** `steps/local/` des Cloud-Branches, Stand Nachtrag 11 oder neuer: `tbnb_certify.py`, `tbnb_names.py`, `tbnb_thm.py`, `thm_certs/`, `run_classprofile.py`, `verify_box.js` usw.
- `KLEDDAMAG_SRC` wie gehabt (Kleddamag 57519bb, SHA-256 von certificate.json 280af3d4…).

## Lauf

Priorität 1 ist `tbnb_3333` (Schritt 1): **alle** Blätter, `JS_SAMPLE=1`. Alle anderen Familien laufen mit `JS_SAMPLE=0.25`, derselben deterministischen Stichprobe wie in der Cloud.

```
cd steps/local
W=../js_work; mkdir -p $W
cp -r ../js_offload/tbnb_3333 $W/                    # Arbeitskopie; cert/ entsteht darin
JS_SAMPLE=1 python3 -u tbnb_certify.py $W/tbnb_3333 --partial --js > $W/log_tbnb_3333.txt 2>&1
# danach die übrigen Cloud-Familien:
for d in ../js_offload/tbnb_f*_c*; do f=$(basename $d); rm -rf $W/$f; cp -r $d $W/;
  JS_SAMPLE=0.25 python3 -u tbnb_certify.py $W/$f --partial --js > $W/log_$f.txt 2>&1; done
# eigene Familien (f10_c1..c4):
for f in tbnb_f10_c1 tbnb_f10_c2 tbnb_f10_c3 tbnb_f10_c4; do
  JS_SAMPLE=0.25 python3 -u tbnb_certify.py $f --partial --js > log_js_$f.txt 2>&1; done
```

- Ohne `--verify` baut `tbnb_certify.py` nur die Blattzertifikate, schnell und deterministisch, und startet `node verify_box.js` für die Stichprobe.
- Mehrere Familien dürfen parallel laufen, **jede Familie aber nur einmal gleichzeitig**.
- Ein Blatt dauert grob 5–30 min je Kern.

## Rückgabe (Branch `local-results`)

Nur die JS-Ausgaben, **nicht** die Zertifikate (≈ 0,6 MB je Blatt):

- `steps/local/js_results/cloud/<familie>/leaf_*_js_out.json` für die Cloud-Familien;
- `steps/local/js_results/local-results/<familie>/leaf_*_js_out.json` für f10_c*.

Bitte regelmäßig committen und pushen, z. B. stündlich.

## Wie die Cloud das prüft

- `js_offload_import.sh` kopiert die Ausgaben in die Zertifikatsverzeichnisse der Cloud.
- `tbnb_certify.py` nimmt eine JS-Ausgabe nur an, wenn ihr `certificate_sha256` gleich dem SHA-256 der **in der Cloud** neu gebauten JS-Eingabe ist. Sonst wird sie verworfen, etwa nach einem Prune oder bei veralteten Daten.
- Danach wird verglichen: Status, Überschuss und alle Klassenminima müssen mit der exakten Python-Prüfung der Cloud übereinstimmen (`js_match`).
- Ein vom Server gemeldetes PASS allein zählt nicht.
