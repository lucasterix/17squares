# Übernahme der Cloud-Familien durch den Server (30.09.2026, ~00:45 UTC)

Die Cloud rechnet **nicht mehr**, weil die Container sehr oft neu gestartet wurden. Alle Suchläufe sind gestoppt. Der Endstand ist gepusht.

## Übernommene Familien

Jede Familie liegt als `steps/js_offload/<familie>/` vor, mit `root.json`, `events.jsonl` und `lib/*.npy`. `tbnb.py` setzt aus `events.jsonl` fort.

| Familie | fertig | offen | Hinweis |
|---|---:|---:|---|
| tbnb_f6_c4 | 16 | 26 | Chainfix-Kopf `r.0.7.4.7.6.6` zurückgesetzt; er schließt mit Fix grob (M = 5,53 < 6) |
| tbnb_f9_c4 | 15 | 41 | Kopf `r.0.7.7.6.4.5.4.0.1` zurückgesetzt |
| tbnb_f9_c3 | 7 | 24 | Kopf `r.0.8.8.8` zurückgesetzt |
| tbnb_f11_c3 | 6 | 23 | Kopf `r.0.6.8.8` zurückgesetzt |
| tbnb_f6_c3, tbnb_f9_c2, tbnb_f11_c2 | 1 | 3–6 | nur Wurzelfälle |

**Noch nicht begonnen:**
- f6: c2, c1, c0
- f9: c1, c0
- f11: c1, c0
- f10_c0 und f8_c0

Diese Familien erzeugt `tbnb_queue_local.sh` selbst über `make_tied_roots.py`.

Hinweis zum Stand: Die Chainfix-Köpfe enthielten fast den ganzen bisherigen Baum. Das wurde bewusst zurückgesetzt, weil er unter der fehlerhaften groben Kette entstanden war (CLOUD_DECISION Nachtrag 14). Die Sicherungen `events.jsonl.bak_*` liegen in der Cloud und werden nicht gebraucht.

## Start auf dem Server

1. **Code:** `steps/local/` des Cloud-Branches, mindestens Stand Nachtrag 14:
   - Kettenfix `tb` in `tbnb.py`, `bnb.py` und `bnb2.py`;
   - G_BOUND in `interval_class_lp.py`;
   - Satzblätter und Satzvektoren mit `thm_certs/`;
   - `tbnb_names.py`.
2. **Familien kopieren:** `cp -r steps/js_offload/tbnb_f* <arbeitsverzeichnis>/`.
3. **Starten:** mit `COARSE_FAR=100`, zusätzlich zu `LP_SOLVER=simplex CHECK_SAFETY=1e-5`, die `tbnb_queue_local.sh` setzt:
   ```
   export KLEDDAMAG_SRC=... COARSE_FAR=100
   ./tbnb_queue_local.sh NPAR 6:4 6:3 6:2 6:1 6:0
   ./tbnb_queue_local.sh NPAR 9:4 9:3 9:2 9:1 9:0
   ./tbnb_queue_local.sh NPAR 11:3 11:2 11:1 11:0
   ./tbnb_queue_local.sh NPAR 10:0 8:0
   ```
   **Jede Familie nur einmal gleichzeitig.** Die Ströme dürfen parallel laufen.
4. **Rückgabe:** wie bei den eigenen Familien, `tbnb_f*_c*/{root.json,events.jsonl,lib/}` auf `local-results`. Die exakte Nachprüfung (`tbnb_certify.py --verify`) und der JS-Abgleich laufen, wo immer die Cloud oder eine andere Session prüft. Ein Familienbericht zählt erst mit PASS und 0 offenen Knoten.
