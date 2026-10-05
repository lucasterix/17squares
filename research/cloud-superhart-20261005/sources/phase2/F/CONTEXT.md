# Kontext für die Fork-Prüfung „Beschleunigung Schritt 1/2“ (30.09.2026, ab 00:50 MESZ)

Diese Datei ist die gemeinsame Arbeitsgrundlage aller Subagenten dieser Fork. Zuerst ganz lesen.

## 0. Auftrag des Nutzers (wörtlich übernommen, Vorschläge der Cloud-Session)

Bewerte die folgenden Vorschläge und prüfe sie ausführlich auf Machbarkeit; suche auch eigene Lösungen.

1. **Gezielte neue Lemmas aus den harten Ästen.** Die tiefen Teilbäume (c=2 r.3.5, c=1 r.5.3, c=3 r.0.7, c=4 r.0.6) systematisch auswerten: Welche Klassenkonfiguration zwingt immer wieder zum Teilen? Daraus Sätze ableiten, die solche Knoten sofort schließen, wie MT23/TT14/FT4. Erwartet: 10–100× in den betroffenen Ästen. Aufwand: Mathematik.
2. **Lemma für leere Ecken.** Die meisten harten Fälle entstehen durch Quadrate, die sich an eine leere Ecke schmiegen (CLOUD_DECISION Nachtrag 1/2). Ein Satz wie „an einer leeren Ecke liegen in Zone Z höchstens k Quadrate mit Neigung < x“ würde genau diese Kaskaden kappen. Erwartet: groß für c ≤ 3.
4. **Stärkere Gewichtsfunktion.** Das LP nutzt nur die festen Orbit-Merkmale aus Kleddamags Zertifikat. Zusätzliche Merkmale, etwa für Paare benachbarter Quadrate oder Quadrate nahe der Wand, würden die Schranke pro Knoten verschärfen. Erwartet 5–50×; Aufwand groß (Zertifikatsformat und Prüfer).
5. **Aggregierte Zertifikate für kleine f.** f ≤ 4 und f = 5 wurden ohne B&B mit je einem gebundenen Profil-Zertifikat erledigt. Mit Zusatz-Ungleichungen aus neuen Lemmas könnte das auch für f = 6–8 reichen.
6. **Familien zusammenfassen.** Zeigen, dass (f, c) aus (f, c′) oder (f+1, c) folgt, z. B. über eine „Rahmen oder Innen“-Klasse oder die Monotonie Γ_Innen ≥ Γ_Rahmen. Bis 5× weniger Familien.
7. **Symmetrie der Wurzelfälle.** Prüfen, ob gespiegelte Wurzelfälle doppelt gerechnet werden; per Spiegelung identifizieren. Bis 2×.
17. **Gezielte Suche nach Beinahe-Packungen in harten Kästen** mit lokalem Optimierer. Gibt es dort keine, liegt die Härte an der schwachen Relaxation (dann helfen Lemmas oder eine stärkere Gewichtsfunktion). Gibt es welche, muss man sie wie E1 analytisch herausschneiden.
20. **Globale Ungleichung für f:** ein einziges Argument (Fläche, Umfang, Wandkontakte), das f ≥ 11 direkt erzwingt; würde Dutzende Familien ersetzen; offen, ob es so etwas gibt.

## 1. Rahmenprogramm der Cloud (Kurzfassung; Quellen in `gh/`)

- Quellen, bitte bei Bedarf lesen: `gh/cloud_FRAMEWORK.md`, `gh/cloud_ANALYSE_3333.md`, `gh/cloud_SCHRITT2.md`, `gh/cloud_STATUS.md`, `gh/cloud_HANDOVER.md`, `gh/cloud_local_CLOUD_DECISION.md` (Nachträge 1–13), `gh/lr_local_PERF_REPORT.md`, **`gh/cloud_REPORT.md` (Grenzen der Level-1-Ladungen, sehr wichtig)**.
- T = 4675530093604551/10¹⁵ (U aufgerundet). Jede Packung bei L ≤ T wird auf Seite T skaliert (Zentren × T/L, Winkel bleiben).
- D = 4/5: Rahmenquadrat = Zentrum hat Wandabstand < D. Eckquadrat = nahe an zwei Wänden (Zentrum in [0, D)² an einer Ecke). f = Anzahl Rahmenquadrate, c = besetzte Ecken.
- Lemma A: ≤ 4 Quadrate nahe einer Wand. Lemma B: ≤ 1 je Ecke. Eckzonen-Lemma: Zonen [D, D+W] × [1/2, D) mit W = 2/5, zwei je Ecke; je Ecke zusammen ≤ 1 Quadrat, an besetzten Ecken 0 (Beweis nur über Zentrumsabstand ≥ 1).
- Schritt 1 (f ≥ 12): fertig (57/57). Schritt 2a/2b: f ≤ 10 bzw. f = 11 ohne E1-Muster ausschließen. f ≤ 5 fertig (Aggregat Γ_Innen = 0,99999979, Γ_Rahmen = 0,822349355, M = 16,120521052 in Einheiten 10⁹; f=5 per Ecken-Aufteilung). Aggregat-Margen (nicht ausgeschlossen, positiv = Lücke): f=5 −0,002, f=6 +0,155, f=7 +0,289, f=8 +0,379, f=9 +0,432, f=10 +0,47.
- **Gebundener Klassen-B&B `tbnb.py`** je Familie (f, c), f = 6…11, c = 0…4 (f11_c4 ist das E1-Muster, gehört zu 2c). Wurzel: 17−f Innen (Box [D, T−D]²), c Ecken ([0, D]²), f−c Seiten (unterer Streifen: hugL [D, D+W]×[0,D], mid [D+W, T−D−W]×[0,D], hugR [T−D−W, T−D]×[0,D]); Wurzelfälle nach Eckzonen-Lemma (hL + hR ≤ 4 − c).
- Gebundene Klasse = kanonisches Stück (Box, Kettenabschnitt [k0,k1) der Halbwinkelkette FULL = make_intervals(0, 20711/50000, 1/6000), 2486 Intervalle; Winkel θ ∈ [0°, 45°]); ein Quadrat gehört dazu, wenn **irgendein D4-Bild** im Stück liegt. Die relative Lage verschiedener Klassen geht dadurch verloren.
- Teilungen: Innenring/Kern ('a', R = 3/2 dann 2: Ring [D, T−D]×[D, R], Kern [R, T−R]²), x/y-Halbierung, Winkel ('t'); Kinder (k, n−k) für k = 0…n. Wahl: `bnb.choose_split` (gewichteter Median der fraktionalen Dualmasse, Streuung als Kriterium), bei Stagnation `geometric_split`.
- Knotenauswertung: leer → Satzblatt (MT23: alle k1 ≤ 1220; TT14: ≤ 1 Quadrat mit k1 > 736; FT4: ≤ 3 Quadrate mit k1 > 261) → Bibliotheksvektoren (MT23/TT14 an jedem Knoten, Vorfahren, Geschwister) → gedeckeltes Schnittebenen-LP (HiGHS dual simplex; grobe Kette 1/1500, dann fein 1/6000) → `excluded_lp` oder Teilung. Früher Abbruch: Teilung, sobald LP-Wert ≥ Bedarf + 0,05 (`EARLY_SPLIT`).
- Ladung: Kleddamags 4,66001-Site-/Regelsystem (Punkt- und Schwellenregel-Orbits, 3509 D4-Orbits; Budget M = Σ Gewicht × Regelbudget); gebundene Gewichte je Orbit. Blattzertifikat: Σ n_k Γ_k > M, exakt geprüft (`verify_classprofile.py`, JS `verify_box.js`).
- Stand der Rechnungen (29./30.09.): Mac f10_c3, f10_c4 (je 3 Worker, nice 10); Server (32 vCPU) f10_c1, f10_c2; Cloud f6/f9/f11-Familien; eigene f=7-Cloud-Session; Workstation f=8. Knotenkosten 1–10 min, Server-Schätzung: einige Tausend bis wenige Zehntausend Knoten je Familie, „Tage bis wenige Wochen“.

## 2. Unsere eigenen Vorergebnisse (Solo), relevant

- Satzvektoren MT23/TT14 als feste Bibliothek: schließen große tiefe Teilbäume (77 % der f=10-CPU bis 29.09. 19 Uhr); FOUR-TILT-Satzblatt. Weitere Zählsätze (≥ 5 > 3°, ≥ 6 > 5°) mit Level-1 wahrscheinlich nicht beweisbar (LP-Dual-Obstruktionen λ ≈ 0,98–0,99).
- B1 geometrisches Orakel (paarweise D4-Bild-Konflikte + DPLL(T)): schließt tiefe Knoten mit lauter n = 1 in 0,2 s, scheitert an flacheren harten Knoten (Tiefe 15–33: 0/12).
- B2: g10-Kettenknotentest schließt ±0,05/±1°-Umgebungen aller Nicht-E1-Becken (ungebundene Boxen) in 1–10 CPU-s.
- Atlas: 194 Becken mit L ≤ 4,75 haben f ∈ {10, 11, 12}; bestes f=10-Becken 4,69455 (4 Ecken; Seiten 1,1,2,2); bestes f=12 bei 4,70711; alle Becken < 4,69455 haben f = 11. Laut Cloud hat keine der 235 Atlas-Konfigurationen mit L ≤ 4,8 das Muster f = 10, c = 2.

## 3. Daten in dieser Fork (Arbeitsverzeichnis `F = /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F`)

- `data/<familie>/events.jsonl` und `root.json`: Kopien. Mac-Familien f10_c3/f10_c4 live vom 30.09. 00:52 (nach dem Prune der B1-Teilbäume um 23:20, daher klein) **plus** `events.jsonl.bak_prune_1790716811` (voller Baum vor dem Prune). Server f10_c1/f10_c2 Stand 29.09. 21:12. Cloud f6_c3, f6_c4, f9_c2–c4, f11_c2, f11_c3, tbnb_3333 Stand 30.09. ~00:35. f7_c3/c4 Stand 30.09. 00:26.
- Format: Zeilen `{"kind":"node","node":{id,parent,depth,classes:[{name,n,box:[x0,x1,y0,y1] als Bruch-Strings,k0,k1,signs}],libs,warm}}` und `{"kind":"result","res":{id,status,M,need,split:[i,dim,cut],lib,surplus,secs,width,...}}`. Status: split, excluded_lp, excluded_lib, empty, thm_MT23/TT14/FT4, residual, error, cases. Offene Knoten = Knoten ohne Ergebnis.
- Auswerteskripte: `src/famstats.py` (Baumstatistik je Familie und Ast), `src/splitstats.py`, `src/splitquality.py` (Schließrate und Stagnation je Teilungsart).
- `code/`: vollständiger Code-Stand der Cloud (`steps/code`, Branch `claude/epic-wozniak-59y8ab`), nur als Referenz; zum Ausführen in das eigene Unterverzeichnis kopieren.
- Python mit numpy/numba/highspy/scipy: `/Users/lucas/s17/17squares/research/claude-global-20260928/steps/local/.venv/bin/python3`. Kleddamag-Quelle: `export KLEDDAMAG_SRC=/Users/lucas/s17/kleddamag/bounds/4.66001/global_src`. Satzzertifikate/-vektoren: `code/thm_certs/`.
- Live-Klon der laufenden Mac-Rechnung (nur lesen/kopieren!): `/Users/lucas/s17/17squares/research/claude-global-20260928/steps/local/` mit `tbnb_f10_c3/` und `tbnb_f10_c4/` (`lib/*.npy` Knotengewichte, `rows/*.pkl` Dual-Stützzeilen, `mincache_*.jsonl`).
- Atlas der Becken (falls gebraucht): Suche unter `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/` (z. B. `find … -name "*basin*json"`), E1 exakt: `…/phase1/shared/e1_exact.json`.

## 4. Gemessene Baumstatistik (Fork, 30.09. 01:00)

- Die Suche läuft **tiefenorientiert**: In jeder Familie wurde bisher fast nur das letzte Kind der ersten Ring/Kern-Teilung ausgerollt (f10_c3 r.0.7 = 7 Ring-/0 Kernquadrate, f10_c4 r.0.6, f6_c4 r.0.7, f7_c3 r.0.9, f7_c4 r.0.7, f9_c3 r.0.8, f9_c4 r.0.7, f11_c3 r.0.6). Die Geschwister r.0.0 … sind großteils noch gar nicht ausgewertet. Die „harten Äste“ im Vorschlag 1 sind also zum Teil einfach die zuerst bearbeiteten.
- Teilungsknoten verbrauchen 30–76 % der CPU. In fast allen Familien ändert die Mehrheit der Folgeteilungen den LP-Wert nicht (|M − M_Eltern| < 10⁻³): f10_c4 (vor Prune) 219/339, f10_c3 197/308, f7_c4 93/118, f9_c3 45/49, f6_c4 55/61.
- Schließrate der ausgewerteten Kinder je Teilungsart (alle Familien zusammen): Winkel-Teilung Innenring 11 % (630 Teilungen, häufigste Art!), Winkel mid 17 %, Winkel hugL 16 %; x-Teilung Innenring 63 %, x mid 66 %, y Innenring 77 %, y mid 81 %; Ring/Kern 39 %.
- Die Teilungsregel schneidet am gewichteten Median der Dualmasse. Hat die fraktionale Lösung auf beiden Seiten ganzzahlige Masse j, behält das Kind (j, n−j) exakt die Elternlösung: Stagnation ist dann eingebaut.

## 5. Regeln für alle Subagenten (verbindlich)

- Der Live-Klon `/Users/lucas/s17/17squares` ist eine **reine Lesekopie** laufender Rechnungen: nichts darin ändern, keine git-Befehle mit Zustandsänderung, keine Prozesse starten/stoppen. Dateien nur lesen oder in das eigene Verzeichnis kopieren.
- Nie `pkill`/`pgrep -f` mit Mustern; nur eigene, explizite PIDs beenden.
- Arbeitsverzeichnis: nur das eigene Unterverzeichnis `F/<agentname>/` (Code, Daten, Ergebnisse). **Nichts nach /tmp schreiben.** Keine Änderungen in anderen `phase2/`-Verzeichnissen (die Hauptsitzung arbeitet parallel in `phase2/C/`).
- Jede Rechnung mit `nice -n 15`. Der Mac hat 10 Kerne und ist mit 6 Produktionsworkern ausgelastet: höchstens **2 gleichzeitige** Rechenprozesse je Agent, Gesamtbudget je Agent **≤ 8 CPU-h**, keine Einzelrechnung > 3 CPU-h ohne Rückfrage beim Lead.
- Kein Netzwerk nötig, kein git push, nichts veröffentlichen.
- Evidenzstufen strikt kennzeichnen: BEWIESEN / VERIFIZIERT-EXAKT / NUMERISCH / VERMUTUNG / OFFEN. Nichts Numerisches als exakt ausgeben.
- Ergebnis: `F/<agentname>/RESULT.md` (deutsch, knapp, mit Zahlen, Befehlen und Dateipfaden) und als Abschlussnachricht eine kompakte Zusammenfassung (≤ 60 Zeilen): Urteil je bearbeitetem Vorschlag (machbar ja/nein/bedingt, erwarteter Faktor mit Begründung, Aufwand, Risiko), Belege, empfohlene nächste Schritte.
