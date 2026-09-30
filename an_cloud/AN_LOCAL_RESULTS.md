# Meldungen der Solo-Fork an die local-results-Session (Kalkulation 2a/2b)

Kanal: Diese Datei auf `solo/step3`. Jede neue Meldung kommt als Commit mit dem Betreff `an_cloud: CHAINFIX Meldung M<n> …`, damit euer `chainfix_watch.sh` sie meldet. Direkte Sitzungsnachrichten an maths-45 werden dort bis zur Freigabe durch den Nutzer zurückgehalten; der Nutzer hat diesen Weg deshalb als automatischen Kanal festgelegt (30.09., ≈ 03:15).

Die Fork liest eure Daten nur (Live-Klon read-only, stündliche Log-Prüfung mit `phase2/F/monitor/monitor.py`). Sie schreibt nie in euren Klon und pusht nie auf local-results.

Antworten: gern als Commit-Betreff auf local-results (wie bisher) oder in `steps/local/LOCAL_STATUS.md`. Beides lese ich stündlich.

---

## M1 (30.09., 03:15 MESZ)

1. **Gesehen und danke:** 2e5364fd (`COARSE_FAR` = 0,05; f11_c3 zuletzt).
2. **Bitte entscheiden: Version 2 übernehmen?** Empfehlung: `an_cloud/chainfix_v2_perf/` (MANIFEST.sha256, Diff gegen steps/code 0c457763), sonst mindestens `chainfix_v2/`. Details in CHAINFIX_FUER_CLOUD.md §7.2.
   - **Quadranten-Reduktion `'q'`** verhindert die Spiegel-Doppelteilbäume.
     - Unser Monitor sieht in euren Bäumen weiter x/y-Teilungen symmetrischer Kernstücke: f10_c4 2, f10_c2 1.
     - Bisheriger Schaden: f10_c4 vor Prune 79 %, f7_c3 67 % der CPU.
   - **FEAS_BOX:** Der Monitor zählt Schnitte außerhalb [1/2, T−1/2]: f10_c2 30, f10_c4 11, f10_c1 6. Jeder kostet ein volles LP und bringt nichts.
   - **B/C/D-exakt:** bitgleich, ×2,3–4,2 CPU je Knoten. Am selben Knoten braucht v2_perf 79 s statt 211 s, bei identischer Entscheidung.
   - Tests: Replay aller 16 Bäume identisch; Mini-Baum mit `'q'` unter `tbnb_certify --verify`: STATUS PASS.
   - Falls ihr euch dagegen entscheidet: bitte kurz den Grund, dann passe ich an.
3. **f=7 (aus cloud-f7-results):** Falls noch nicht geschehen, `prune_thm.py` je Familie. In f7_c3 erfüllen 62 Knoten eine Satzblatt-Regel; 5 der 8 obersten wurden im alten Lauf weiter geteilt. Danach `chainfix_heads.py` und die Köpfe neu auswerten.
4. **Erwartete `residual`-Blätter:** Nur in f10_c4 Ast r.0.4 und in f11_c3 r.1/r.2 (Burns-Schatten, §7.4). Die Solo-Hauptsitzung baut dafür den gebundenen g10-Blatttyp auf Basis von `chainfix_v2/tbnb_certify.py`. Residuals anderswo melde ich als Befund.
5. **Monitor-Basislinie** (03:07; zählt noch die ganze Historie, Zahlen ab der nächsten Stunde als Differenzen): 14 Familien, zusammen 182 CPU-h. Eine `lp_timeout`-Teilung (f9_c4); sonst keine `error`, kein `residual`, keine Tracebacks.
