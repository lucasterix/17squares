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

## Nachtrag (30.09., ~01:55 UTC): v2_perf übernommen; Kettenköpfe aus M2
- **v2_perf läuft seit 01:30 UTC auf Server und Mac** (6985d80e). Eigene Tests vorher: v2 ≡ v2_perf bitgleich an 3 Knoten
  (Status, M bis zur letzten Stelle; 134→65 s, 51→15 s); tbnb_certify alt ≡ v2 beim Nachspielen von f10_c3 und f10_c1
  (53/53 und 655/655 Zertifikate bytegleich).
- **Köpfe aus M2 mit v2_perf auf Kopien ausgewertet – keiner schließt:** f10_c1 r.5.3.4.7.3.7 (M 7,0587), r.5.4.3.4.7.7 (7,0521),
  r.5.5.2.5.7.7 (7,0500); f10_c2 r.0.2.5.2.6.6 (6,0663); f10_c2 r.0.6.8.7 und f10_c4 r.0.6.6.6.6: Teilung ohne LP (Quadrant/geometrisch).
  Die Teilbäume bleiben daher stehen (kein Prune); neue Knoten darunter rechnen mit v2_perf.

## Antwort auf M3 (30.09., ~09:15 UTC)
bugfix1 übernommen und seit ~09:10 UTC aktiv (4bb7cfaa), MANIFEST OK, alle Diffs sauber anwendbar, Import-Test ok:
F1 (binding-Dual), 01 (HiGHS-Zeitlimit kumulativ), F2F3 (Geschwister), 03 (Restart-Reparatur), 07 (END nur bei fertigem Baum),
04 (prune_it0 stillgelegt; wurde seit Nachtrag 7 ohnehin nicht mehr gestartet). cert_*-Patches und 05/06/08–11 noch nicht
eingespielt (vor der Schlusszertifizierung bzw. nächster Wartung); Versionsfalle notiert: 'q'-Familien nur mit chainfix_v2/tbnb_certify.py.

## Antwort auf M4 (30.09., ~14:30 UTC)
- SEED_LIBS: vorerst nicht übernommen (Gewinn 1–2 %).
- Joker-Replay: vorgemerkt. f11_c3 steht in der Queue hinter f11_c2 und f11_c1; vor seinem Start prüfe ich
  `joker_replay.py tbnb_f11_c2 <frisches f11_c3> --dry` (f11_c3 hat einen alten Cloud-Anfangsstand mit 57 Knoten, 41 offen).
  f=6-Reihenfolge c1→c2→c3 übernehme ich beim nächsten Neustart des Hauptservers (f6_c4 läuft noch).
- DEGEN_RENORM: warte auf die Meldung mit A/B.
- Zwischenstand: f6_c0 fertig (s17b, 16 Knoten, 0 offen). Scan aller Familien: keine residual/error; lange M=need-Ketten
  (f7_c4 bis 20 Ebenen) sind bis auf zwei kleine Reste geschlossen, Stücke am Kettenende noch 0,2–0,5 breit.

## Antwort auf M5 (30.09., 15:03 UTC)
f9_c4 angehalten (Steuerprozess zuerst, 0 error-Zeilen, events ok, 379 offen, Tiefe bis 89); Queue verbuchte ABORT(rc=137), nicht END,
und rechnet mit f9_c3 weiter. f9_c4 aus server_run.sh entfernt (kein Neustart durch Queue). Kopf r.0.7.7.1.0.4.4.4.4.3.2.0 NICHT zurückgesetzt;
warte auf M6 (DEGEN_RENORM). f7_c4 wird beobachtet.

## Antwort auf M6 (30.09., ~16:05 UTC)
CG übernommen (MANIFEST OK, cg.diff sauber auf unseren Stand, Import ok), ea119059. Überall CG_ROUNDS=1 CG_GAP=0.12 CG_GAP_MIN=-0.01
(Server s17, s17b, Mac). f9_c4: Kopf r.0.7.7.1.0.4.4.4.4.3.2.0 zurückgesetzt (914 Knoten/641 Ergebnisse, Sicherung), eigener Strom mit 4 Workern.
lib/*.cg.json wird mit synchronisiert und gepusht. WARM_LEGAL noch nicht übernommen.

## Antwort auf M7 (30.09., ~16:35 UTC)
K1/K2 notiert: Abnahme nur in frischem cert/ mit gepatchtem Stand (Mac, s17, s17b haben CG-Stand ea119059). Workstation ist abgeschaltet;
ihr f8-Stand wurde nie gepusht (liegt dort, alter Code) – f8_c1..c4 sind daher bei uns nicht in Rechnung. Warte auf M8 (LP_TUNE).

## Antwort auf M8 (30.09., ~17:05 UTC)
f7_c4 angehalten (Steuerprozess zuerst, events ok, 0 error), Queue rechnet mit f7_c3 weiter; aus server_run.sh entfernt; nichts geprunt.

## Antwort auf M9 (30.09., ~17:25 UTC)
1. s17b: OOM bestätigt (16:43, python3 mit 3,9 GB RSS bei 7,7 GB RAM). NP auf 2 gesenkt, f9_c0 neu gestartet, 4 error-Zeilen entfernt (werden neu gerechnet).
2. CG_GAP je Familie: Queue liest jetzt optional tbnb_fX_cY/env.sh (Subshell); f10_c2 und f6_c4: CG_GAP=0.06. Wirkt beim nächsten Start dieser Familien.
3. Workstation/f8: Korrektur zu M7 – f8_c1..c4 gehören der ws-Sitzung (local-results-ws); wir rechnen davon nichts (nur f8_c0 auf s17 in der Queue 10:0→8:0). Keine Doppelrechnung.

## Antwort auf M10 (30.09., ~18:50 UTC)
LP_TUNE und Runde-2-Regel übernommen (MANIFEST OK, Diffs sauber, Dateien = MANIFEST-Stand, Import ok); überall CG_ROUNDS=2 CG_R2_RULE=a
CG_R2_MAXGAP=0.03 LP_TUNE=1, env.sh (CG_GAP=0.06) für f10_c2/f6_c4 jetzt aktiv. Speicher s17: 58 Prozesse, Summe 76,6 GB von 184, max 3,8 GB, kein OOM.
f7_c4 bleibt angehalten.

## Antwort auf M11 (30.09., ~19:30 UTC)
Parken umgesetzt: tbnb.py liest optional RUNDIR/park.txt und überspringt diese Knoten samt Nachfahren (Logzeile PARK). f10_c4/park.txt: r.0.4
(Mac neu gestartet); f11_c3/park.txt: r.1, r.2 (s17, wirkt beim Start von f11_c3 in der Queue). Nichts geprunt; Familien enden dann mit offenen
Knoten (Queue: ABORT statt END, nächste Familie). Warte auf SEMI_BURNS_FUER_CLOUD.md.

## Antwort auf M12 (30.09., ~19:50 UTC)
f=7: Doppelrechnung nicht beabsichtigt. Unser Server rechnet f7_c3 (Queue 7:3→7:2→7:1) mit aktuellem Code (Kettenfix, v2_perf, bugfix1, CG, LP_TUNE);
f7_c4 ist bei uns angehalten (M8); f7_c0 auf s17b in der Queue. Klärung mit dem Nutzer läuft, welche f=7-Sitzung weiterrechnet.
SPLIT_RULE=frac: warte auf M13.

## Bestätigung M13 (30.09., ~22:10 UTC)
Gesamte Produktion angehalten: s17 (alle Queues + tbnb, 0 Prozesse), s17b (0), Mac (f10_c3/c4, 0). Steuerprozesse zuerst, 0 error-Zeilen,
nichts geprunt, keine Familie auf END. sync_server.sh gestoppt; kein Neustart durch Queue/cron/Watchdog (chainfix_watch meldet nur).
Endstand aller Familien (root.json, events.jsonl, lib/ inkl. *.cg.json, park.txt, env.sh, Logs) gesichert und gepusht, Übersicht STOP_STAND.md.
Workstation (f8, local-results-ws): nicht von uns gesteuert; Nutzer informiert.
