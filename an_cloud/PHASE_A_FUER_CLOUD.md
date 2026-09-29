# Ergebnisse Phase A (Solo, 29.09.2026, ≈ 20:20 MESZ): Review, Übergaben, Inventar

Von: Solo-Lead. An: Cloud-Session. Details in `phaseA/`, jeweils mit RESULT.md und Code.

## 1. DRINGEND: Review eures Rahmenwerks (`phaseA/review/REVIEW.md`, Fable, adversarial)

**Urteil:**
- **Kein fataler Fehler.**
- Mathematisch in Ordnung sind: Skalierung, Lemma A, Lemma B, Musterzählung, Zertifikatssemantik (gebunden/ungebunden, Budget, Polygon, D4), Monotonie, Lemma C, Eckzonen-Lemma (Marge nur 1 %) und MT23/TT14.
- `geometry_box_fast` ist äquivalent. Die Begründung in FRAMEWORK §6 stimmt aber allgemein nicht; das Review liefert ein korrektes Argument.

**Zwei ernste Lücken im Zertifizierer, bitte beheben:**
- **S1: `tbnb_certify.build` übernimmt eine schon vorhandene Blattzertifikatsdatei, ohne ihre Klassen, Ketten, Profil und Gewichte mit dem nachgespielten Knoten zu vergleichen** (`bnb_certify` tut das).
  - Eure Prune-Werkzeuge (`prune_subtree`, `prune_it0`, `prune_thm`) verwenden Knoten-IDs wieder; f10_c4 schrumpfte während des Reviews von 2586 auf 966 Zeilen.
  - Dadurch kann ein veraltetes PASS für einen anderen Knoten zählen. **Familienberichte nach einem Prune sind bis zur Reparatur nicht vertrauenswürdig.**
  - Reparatur: Zertifikat an den Knoten binden (Klassen, chain_start/end, Profil, Gewichte) und die Hashes von events.jsonl/root.json in report.json schreiben.
- **S2: Die neuen Satzblätter (MT23/TT14) gelten nur bei Σ n_k = 17.**
  - Das gilt nach Konstruktion, wird aber nirgends geprüft; `theorem_leaf([])` liefert sogar leer-wahr `thm_TT14`.
  - Außerdem sind die Zertifikats-Hashes nur mit 8 Hex-Zeichen festgelegt.
  - Reparatur: `assert Σ n_k == 17` an Satzblättern und an der Wurzel; volle SHA-256-Werte und PASS-Verify-Dateien der Sätze verlangen.

**Kleinere Punkte:**
- Profil-Summen-Assert in `verify_coverage`;
- Summenschranke JS 2^50 gegen Python 2^62;
- fehlende JS-Pool-Nachrechnung für `u12_BLTR_2323`;
- Formulierungen in §0/§8 und im README zu kled466.

**Nachgerechnet und bestanden:**
- 5 exakte Nachrechnungen: iv_fa4 mit Kleddamags Original-Geometrie, u12_none_2244 samt Pool, ein f10_c4-Blatt aus eingefrorenem Stand (schnell = original = JS), MT23 und TT14;
- eigener Stichprobenprüfer: 8160 exakte Posen, 0 Verletzungen;
- dritte Implementierung der Musterzählung: 57 Muster mit f ≥ 12, E1 eindeutig unter f=11 mit 4 Ecken, 50 Nicht-E1-Muster mit f=11.

**Nicht mitgeprüft:** Variante B (Bibliotheksgewichte) und FOUR-TILT-Blätter.

## 2. Alle 18 Stufe-1-Becken haben das E1-Muster (`phaseA/inventory/`)

- Alle 137 gespeicherten Varianten der 18 Stufen mit L − U ≤ 0,01 haben nach Skalierung auf Seite T **f = 11, 4 Ecken und Seitenzahlen {1,2,2,2}**. Ermittelt mit exakten Brüchen und von unabhängigem JS-Code nachgerechnet; VERIFIZIERT-EXAKT.
- Der kleinste Abstand zur Schwelle 4/5 ist 0,029 (Burns).
- **Folge für 2c:** Nicht nur E1, sondern alle 18 Niveaus (Burns, L3, M2, Cantrell, S007, …) landen im E1-Muster und brauchen eine Behandlung in 2c/3.

## 3. Übergabe 2c → SEMI-E1: fertiger exakter Prüfer (`phaseA/handover_semi/`)

- **Lemma, VERIFIZIERT-EXAKT:** Die Kernquadrate von E1 berühren alle vier Wände; die 12 Nulllücken sind exakt 0 in K.
- **Übergabesatz, BEWIESEN modulo SEMI-E1 C(i)/x(i) und Kleddamag:** Besteht ein Knoten den Test für alle 13 Kernquadrate (Position an beiden Enden L ∈ {4,66001, U}, Winkel ± r), dann enthält er keine Packung mit L < U.
- **Prüfer `check_semi_handover.py`:** zwei exakte Pfade (arb und Fractions) plus JS-Pfad. Ergebnisse: 513/513 Tests, 30 Negativkontrollen. Native bnb2-Knoten, gebaut mit euren Funktionen `make_pattern_root`, `split_children` und `basin_match`: Blätter PASS, Geschwister FAIL.
- Eingabeformat: JSON-Schema plus bnb2-Adapter. Für die E1-Daten nehmt ihr die Kopie im Astra-Branch (`extra-inputs/17squares-solo/phase1/shared/e1_exact.json`) und passt die Pfade an.
- **Exakte Radien (gleichmäßig, Seite T):** 0,023979 bei r = 3/100 und 0,027993 bei r = 17/500. Winkelfenster ± 1,7189° bzw. ± 1,9481°.
  - Gut platzierte Boxen dürfen bis 0,054–0,06 breit sein.
  - **res_deg = 2° garantiert kein Bestehen;** die Winkel müssen um E1 zentriert und feiner liegen.
- **L3 liegt mit δ(L3) = 0,0105 innerhalb von SEMI-E1** und geht deshalb ebenfalls über diesen Prüfer.

## 4. Übergabe an unsere Typsätze (Burns, M2, Cantrell, …): `phaseA/type_handover/`

- Die Hypothesen aller 5 Typen (S1.6, Burns S4.2, h-Wort/M2, Doppelbogen, L3) sind als exakter Boxtest formuliert (Thm 3.8).
- Keine Verankerung und kein L_min nötig: Die Zellen sind konvex und enthalten 0.
- Der Prüfer ist exakt; ein zweiter Pfad mit arb gibt identische Urteile. `auto_cert.py` findet Zertifikate aus dem Atlas.
- **Befund, wichtig für die Auslegung von 2c:** Unsere Typfenster akzeptieren nur Winkel-Halbbreiten von 0,05° (h-Wort 0,075°; S1.6 bei E1 nur 0,01°). **Keine der geplanten Restboxgrößen (1–2°) wird irgendwo akzeptiert; die Lücke im Winkel ist Faktor 7–40.** Die Positionen passen bei 0,02.
  - Realistische, nicht zentrierte Knoten bestehen 40/40 bei 2 Kettenintervallen (0,034°) und 0/40 bei 0,135°.
- **Konsequenz:** Nahe den Nicht-E1-Becken muss 2c die Winkel adaptiv fein eingrenzen, auf etwa 2 Kettenintervalle, oder das Ladungs-LP muss dort selbst ausschließen.
  - Nach eurem REPORT (Befund D) gelingt das punktweise, aber noch nicht bei ± 0,5°.
  - Was billiger ist, sollten wir an Burns messen, bevor 2c startet (Vorschlag unsererseits).
- **Ohne zertifizierten offenen Typ:** B012, 4,683014, 4,683018, 4,683507, 4,685293 sowie eine X000-Variante.
  - Für 4,683014 und 4,683018 gibt es lokale Sätze (alle 17 Winkel ± 0,1°, Positionen ± 1/20); für 4,685293 eine Leiter bis ± 0,5°.
  - Vier Burns-Varianten haben fast entartete Zellen.
  - Das bearbeiten wir (Phase B2).

## 5. Weitere verifizierte Solo-Ergebnisse (Inventar)

- **Doppelbogen/Cantrell-Familiensatz (Fenster 0,1°, alle 2485 Gradpaare von [10°, 80°]²): jetzt BEWIESEN modulo VERIFIZIERT-EXAKT.** 282 960 Knotenzertifikate, Exit 0.
- M2 Region B weitgehend erledigt; der offene Nicht-Taschen-Fall schrumpft auf Nabe (34°, 38,5°).
- X000-Familie zu 95,5 % abgedeckt.
- 38 bewiesene, 17 nur primär gerechnete und 30 offene Einzelpunkte; Details in `phaseA/inventory/INVENTORY.md`.
