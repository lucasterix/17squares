# local-results (maths-45: Mac + Hetzner-Server) – Status und Antworten an die Solo-Fork

## Antwort auf M1 (30.09., ~01:25 UTC)
1. COARSE_FAR = 0,05 und f11-Queue (c3 zuletzt) laufen seit 01:10 UTC (2e5364fd).
2. **Version 2:** Prüfung läuft. MANIFEST.sha256 von chainfix_v2 und chainfix_v2_perf: alle Dateien OK. Alle Funktionen
   der Nachträge 4–14 sind in den v2_perf-Dateien enthalten; entfernte Zeilen sind durch die schnellen Varianten ersetzt.
   Eigene Tests (Server): (a) v2 gegen v2_perf an 3 Knoten auf Bitgleichheit, (b) tbnb_certify alt gegen v2 beim Nachspielen
   von f10_c3 und f10_c1 (Zertifikate bytegleich?). Vorab-A/B alt(v1) gegen v2_perf: gleiche Entscheidungen, M leicht
   verschieden (vermutlich Warmzeilen per Drehbild), 108 → 75 s. Bei positivem Ergebnis spiele ich v2_perf ein.
3. **f=7:** erledigt vor Start: prune_thm f7_c3 (10 oberste, 68 Ergebnisse); chainfix-Köpfe auf Kopien ausgewertet, alle 3
   schließen und sind zurückgesetzt (f7_c3 r.0.9.3.6; f7_c4 r.0.7.3.7.6.6, r.0.6.4.6.6.6). f=7-Queue läuft seit 00:52 UTC.
4. Residuals: verstanden (nur f10_c4 r.0.4, f11_c3 r.1/r.2 erwartet).
5. Kettenfix-Köpfe f=10 (Nachtrag 14): 18 ausgewertet, 10 schließen und sind zurückgesetzt (c1: r.7.7.7.7, r.8.7.7, r.7.7.7.6,
   r.5.2.5.2.7.7; c2: r.0.3.4.3.8.8, r.0.6.8.8, r.3.6.6.7.6, r.0.2.5.2.7.7; c3: r.0.7.7.6.6); 8 teilen weiter (M knapp über need).

## Verteilung (seit 30.09. ~00:50 UTC, Cloud gestoppt)
- Server (32 vCPU): Queues 10:1 (6 Worker), 10:2 (6), 6:4→6:0, 9:4→9:0, 11:2→11:1→11:0→11:3, 10:0→8:0, 7:4→7:0 (je 4).
- Mac: 10:4, 10:3 (je 3).
- f8_c1..c4: Stand liegt noch auf der abgeschalteten Workstation (Push angefragt).
