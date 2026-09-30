# D2 für die Cloud: E1-Gebiet in Schritt 2c — lokaler Baum, Lücken, Parameter (30.09.2026)

Verzeichnis `phase2/D/d2-e1-region` (Solo-Programm, Auftrag d2-e1-region). Kein ALERT: Es wurde keine Packung unter U
gefunden oder berechnet. Statusmarken wie im Programm. Alle Baumentscheidungen sind FLOAT; Blätter zählen nur über die
exakten Prüfer (Abschnitt 6).

## 0. Kurzfassung

- **Reparaturen (Teil 1): erledigt.** a3a leerer Batch = Fehler; `g10_contain_exact.py` mit Asserts (17 Quadrate,
  x0, y0 ≥ 0, injektive Zuordnung, L_min ≤ 466001/100000); `leaf_ext.py` mit harter Regel (beide Prüfer Exit 0),
  Vollperioden-Teilregel und Fehler bei leeren Läufen; Kleddamag-Abhängigkeit in allen drei READMEs erklärt.
  Tests: 31/31 neu, a3a 513/513, c3 14/14 positiv und 24/24 Negativkontrollen.
- **E1-Gebiet: der lokale Baum ist NICHT geschlossen.** Genau ein D4-Bild von E1 (id) liegt in der E1-Muster-Wurzel.
  - Der E1-Pfad hat 98 Schnitte bis zur SEMI-Zelle; SEMI schließt sie.
  - 20 der 98 Geschwisterknoten schließen direkt, 36 wenn die freien Quadrate in ihren Slots liegen.
  - Zwei Geschwister-Teilbäume sind vollständig geschlossen und exakt zertifiziert (309 und 153 Knoten, Slot-Variante).
  - Die übrigen Teilbäume sind groß. Schätzung (Knuth, kalibriert, VERMUTUNG): **~150 CPU-h pro E1-Bild für den
    Slot-Teil** (Spanne ~30–700), **mindestens ~30-mal mehr ohne Slot-Satz.**
- **Zwei Lücken** (Kostenlücken, keine Zellen an der Auflösungsgrenze):
  - (G1) die freien Quadrate 2, 4, 9, 13 im Hohlraum;
  - (G2) Winkelplatten der gekippten Quadrate 0, 3, 5, 7, 8 knapp außerhalb des SEMI-Winkelradius 1,95°.
- **Empfehlung.** Vor dem Rechnen einen Slot-Satz für die lokale Box beweisen (Schritt-3-Typsatz: T3/SLIDE-4/STRUT-4
  von 0,034 auf ±0,1/±3° erweitern) und SEMI im Winkel über 1,95° hinaus ausdehnen (die Knotenseite bei 0,05,
  Prop. d05 in `semi_e1.tex`, ist VERIFIZIERT-EXAKT; es fehlen T3, SLIDE-4 und STRUT-4 bei 0,05). Ohne beides dominiert das E1-Gebiet die Kosten von 2c.

## 1. Reparaturen (Teil 1): Dateien und Diff-Liste

Gepatchte Kopien liegen unter `repairs/`, Diffs unter `repairs/DIFFS/`, Hashes in `repairs/DIFFS/SHA256_patched.txt`.

| Datei | Änderung (rv-leaves-Befund) |
|---|---|
| `a3a/code/check_semi_handover.py` | `--batch` mit 0 Restblättern → INPUT ERROR, Exit 2, mit Statuszählung (A-M1) |
| `a3a/code/bnb2_adapter.py` | `status_counts()`; CLI mit 0 Knoten → Exit 2 (A-M1) |
| `a3a/README.md` | Abhängigkeitserklärung Kleddamag (A-S1), leerer Batch |
| `b2/scripts/g10_contain_exact.py` (= `c3/vendor/g10contain/…`) | Asserts: Summe n = 17, x0, y0 ≥ 0, Box nicht leer, optionales `assign` (injektiv, n = 1, Länge = Zertifikat-n) für weggelassene Klassen, 0 < L_min ≤ 466001/100000; Exit 2 bei Strukturfehler (B-M2, B-S2) |
| `b2/B2_FUER_CLOUD.md` | Kleddamag-Erklärung, harte Regel, Asserts, U_hi (B-S2, B-S1, B-M2, B-D2) |
| `c3/leaf_ext.py` | harte Regel `g10_hard_rule` (jedes Stück check_chain Exit 0 und Enthaltensein Exit 0 mit Pfaden A und B), Schalter `C3_HOOK_VERIFY=0` wirkungslos (B-S1); Enthaltenseinsprüfer bekommt vollen Stückknoten plus `assign` (B-M2); `full_period_split`/`g10_split_hint`: Klassen mit Fenster > 3/2 rad werden vorzeichengeteilt, B2s Regel „keine Vorzeichenteilung bei k0 = 0" gilt für sie nicht (B-M4); `verify` ohne ext-Blätter und `produce` ohne Restblätter → Exit 2 (A-M1); `cert/` wird bei Bedarf angelegt |
| `c3/README_ADAPTER.md`, `c3/MANIFEST.sha256` | Reparaturhinweise, Hashes aktualisiert (Original als `MANIFEST.sha256.c3orig`) |

Tests (VERIFIZIERT-EXAKT über Exit-Codes, mit Negativkontrollen):
- `repairs/tests/test_repairs.py`: **31/31**. Darunter:
  - leerer Live-Lauf `dyn_burns` → Exit 2; `dyn_burns_replay` → Exit 1 wie bisher;
  - Enthaltensein: Identität, `assign` und Drop-Kette → 0; negative Koordinaten, 16 Klassen, 18 Quadrate, nicht
    injektiv, falsche Länge, L_min 4,67 → 2; L_min 4,6198 und vergrößerte Box → 1;
  - Hook ignoriert `C3_HOOK_VERIFY=0`.
- a3a `tests/run_tests.py` auf der Kopie: **513/513**.
- c3 `tests/run_tests.py` auf der Kopie: **pos 14/14, NC 24/24**, 500 CPU-s, gleiche Urteile wie vorher.

## 2. Aufbau des lokalen Baums

- **Wurzel B0** (`data/B0_e1_p010_a3.json`).
  - 13 Kernquadrate bei E1 ± 0,1 (Seite T) und ± 3°, geschnitten mit der Wurzelklassen-Box und mit [1/2, T − 1/2].
  - Freie Quadrate mit voller Wurzelklasse und vollem Winkel: 2 → cBL, 4 und 13 → int, 9 → sB.
  - **Genau ein D4-Bild (id)** von E1 liegt in `root_e1p`; die anderen sieben verletzen die Muster/mx-Normierung.
- **Knotenreihenfolge.**
  1. leer (exakt);
  2. Lemma C (Float-Vortest, bestätigt durch den exakten Paartest `pair_overlap.forced_overlap`);
  3. SEMI-Suche (a3a, r = 17/500), nur wenn alle 13 Kernklassen in ihrer exakten Zielregion liegen;
  4. g10 nur auf Knoten, die die E1-Kernlage NICHT enthalten, mit weggelassenen freien Quadraten, sofern sie nicht
     lokalisiert sind (≤ 0,2 / 8°);
  5. Teilung.
- **Schnitte.**
  - E1-Leiter, Positionen vor Winkeln: E1 ± 0,05, dann die exakten SEMI-Zielgrenzen als Brüche (Rundung hatte 26
    überflüssige Splitter-Schnitte erzeugt).
  - Winkel: K0/K1 der Zielfenster (Achse [0,102) beide Vorzeichen; 0, 3, 5, 8 [2058,2288) Vorzeichen −1;
    7 [1874,2099) Vorzeichen +1), danach Vorzeichenteilung.
  - In Plattenknoten: Leiter auf den E1 enthaltenden Kernkoordinaten (Maß Breite/0,03 bzw. Winkel/1°), Halbierung der
    verschobenen Koordinaten (Breite/0,06, Winkel/2°).
  - Freie Quadrate erst, wenn der Kern „moderat" ist (≤ 0,07 / 4°); dann zuerst Vorzeichenteilung (Vollperioden-Regel),
    dann Position/Winkel mit Toren 0,1 / 6°.
  - Auflösungsgrenze: Kern 0,01 / 0,25°, frei 0,025 / 1,5°.
- **Code:** `code/d2tree.py` (Treiber, DFS/Tauchgänge), `code/census.py` (Pfad), `code/sibdfs.py`,
  `code/verify_leaves.py`; g10-Erzeuger mit neuer Option `--drop` (`ext/g10engine/g10_leaf_producer.py`).
- **Falle.** Im Modus `drop` mit leerer Drop-Menge rechnet der Erzeuger gar nichts; dann `full` verwenden.

## 3. Messungen (FLOAT, außer wo vermerkt)

**E1-Pfad** (`runs/census`):
- 98 Schnitte:
  - 40 auf der ±0,05-Stufe;
  - 40 an den Positionszielgrenzen;
  - 18 an den Winkelzielgrenzen (8 Achs-, 10 Kippschnitte).
- Die Endzelle besteht SEMI (0,9 s).
- Die Pfadknoten selbst kosten nichts (kein g10, da sie E1 enthalten).

**98 Geschwister, direkt getestet:**

| Klasse | Anzahl | offen (freie voll, g10 ohne Freie) | offen (freie im Slot E1 ± 0,05/±3°) |
|---|---|---|---|
| ±0,05-Stufe | 40 | 29 | 21–22 |
| Positionsziel | 40 | 31 | 26 |
| Winkelziel | 18 | 18 | 15 |

Direkt geschlossen: 2 leer, 4 Lemma C, 14 g10 (Freie weggelassen). Mit Slot-Freien zusätzlich 16.

**Teilbäume, Deckel 40 Knoten** (`runs/sibdfs_slot`, 16 gleichmäßig gewählte offene Slot-Geschwister):
- 0/16 geschlossen;
- je 40 Knoten 8–18 g10-Blätter und 0–2 Lemma-C-Blätter; 5–24 offen übrig; Tiefe 9–29;
- 2,2–3,8 CPU-s pro Knoten; 1700 CPU-s gesamt.

**Zwei Teilbäume vollständig geschlossen und exakt zertifiziert** (Slot-Variante; `runs/full_slot`,
`code/verify_tree.py`, VERIFIZIERT-EXAKT):
- Wiederholung aller Teilungen aus der Wurzel mit exakter Überdeckung; jedes Blatt einzeln exakt geprüft
  (check_chain Exit 0 UND Enthaltensein Exit 0, Pfade A und B).

| Geschwister | Knoten | Blätter | Tiefe | CPU-s | Knuth-Mittel (3 Tauchgänge) vs. wahr (innere Knoten) |
|---|---|---|---|---|---|
| s53 (Quadrat 0, y, Positionsziel) | 309 | 155 g10 | 12 | 756 | 74 vs 154 |
| s86 (Quadrat 15, Winkel, Achse) | 153 | 77 g10 | 20 | 360 | 28 vs 76 |

Knuth mit 3 Tauchgängen unterschätzt hier also um den Faktor 2–3.

**Knuth-Tauchgänge** (`runs/dives_slot`, `runs/dives_drop`; innere Knoten je Tauchgang, FLOAT):

| Geschwister | Klasse | Schätzungen | Mittel |
|---|---|---|---|
| s5 (Quadrat 1, y) | ±0,05-Stufe | 55 / 409 / 2073 | 846 |
| s23 (Quadrat 8, y) | ±0,05-Stufe | 8 / 8 / 8 (DFS mit Deckel 40: > 40 Knoten) | ≥ 20 |
| s53 (Quadrat 0, y) | Positionsziel | 31 / 63 / 127 | 74 (wahr 154) |
| s53, Freie VOLL | Positionsziel | 4607 / 1023 / 511 | 2047 (×28) |
| s86 (Quadrat 15, Achse) | Winkel | 28 / 28 / 28 | 28 (wahr 76) |
| s88 (Quadrat 7) | Winkel, gekippt | 399 / 447 / 383 | 410 |
| s89 (Quadrat 0) | Winkel, gekippt | 79 / 1055 / 8215 | 3116 |
| s90 (Quadrat 3), 6 Tauchgänge | Winkel, gekippt | 87 / 14343 / 32799 / 16415 / 135 / 135 | 10652 |
| s92 (Quadrat 8) | Winkel, gekippt | 6146 / ≥ 2050 (CPU-Deckel) | ≥ 4098 |
| s96 (Quadrat 5) | Winkel, gekippt | 1024 / 512 / 2048 | 1195 |

**Hochrechnung** (VERMUTUNG). Knoten ≈ 2 × innere + 1; Knuth-Werte ×2,5 kalibriert; 2,5 CPU-s pro Knoten.

Slot-Teil pro E1-Bild:
- ±0,05-Stufe: 21,5 offene × ~2,5·10³ ≈ 5·10⁴ Knoten;
- Positionsziel: 26 × 309 (gemessen) ≈ 8·10³;
- Winkel, Achse: 8 × 153 (gemessen) ≈ 1,2·10³;
- Winkel, gekippt: 7 × ~2·10⁴ ≈ 1,4·10⁵ (Mittel der 5 gekippten Quadrate 3,9·10³ innere, ×2,5).

Summe ≈ 2·10⁵ Knotentests ≈ **150 CPU-h** (Spanne etwa 30–700 CPU-h). Etwa 70 % davon sind gekippte Winkelplatten,
25 % die ±0,05-Stufe.

Ohne Slot-Satz (Freie voll): s53 ×28. Für Platten an Streben (8 +x, 6 −y, 12 −x, 3, 16) ist es deutlich schlimmer:
dort schließt g10 ohne Freie selbst bei ±0,002/±0,05° nicht (6 −y, 12 −x) oder nur dort (8 +x). Größenordnung
≥ 5·10³ CPU-h, möglicherweise ohne Abschluss.

## 4. Lücken (Zellen, die weder SEMI noch g10 bei vertretbarer Auflösung schließt)

In keinem abgearbeiteten Teilbaum wurde eine Zelle an der Auflösungsgrenze offen gelassen (0 „gap"-Blätter). Die
Lücken sind Kostenlücken.

**(G1) Freie Quadrate / Streben.** In E1 berühren die freien Quadrate den Kern: 2–6, 2–9, 4–8, 4–16, 9–6, 13–3, 13–12.
- Nach Lemma C gegen den Kern in Zielbreite überleben (Zellen 0,1 / 6°): Quadrat 2: 16, Quadrat 4: 1097,
  Quadrat 13: 1097, Quadrat 9: 575. Lemma C allein lokalisiert also nichts.
- g10 schließt die meisten Platten nur, wenn die Strebe im Slot liegt.
  - Beispiel: Quadrat 8 +x bei ±0,1/±3° schließt genau mit Quadrat 4 bei ±0,05/±3°. Mit ±0,07/±5° liegt die
    Schranke bei 4,619.
  - Ohne Freie schließt Quadrat 8 +x erst bei ±0,002/±0,05°. Quadrat 6 −y und Quadrat 12 −x schließen dort
    überhaupt nicht (Schranke 4,6724).
- Liegen ALLE freien Quadrate lokalisiert, schließen auch verrückte Streben sofort: Quadrat 4 um bis zu (−0,2, −0,3)
  verschoben oder Quadrat 13 um 0,1 verschoben → Farkas in Runde 0. Der Hohlraum ist also eng. Teuer ist die gemeinsame
  Aufzählung der Hohlraum-Anordnungen.
- **Gemessen am Geschwister s63** (Quadrat 6, y, Positionsziel; Strebe Quadrat 2/9):
  - mit Slot-Freien schließt g10 den Knoten direkt (1 Knoten);
  - mit vollen Freien stehen nach 60 Knoten 2 g10- und 2 Lemma-C-Blätter gegen 53 offene Knoten, bei Tiefe 55.
    Der Baum verengt erst alle Kernwinkel und beginnt dann, 4, 13 und 9 zu lokalisieren (`runs/sibdfs_drop`).
- **Wie groß dürfen Slot-Boxen sein?** Geprüft an den 16 Geschwistern, die mit Streben bei ±0,05/±3° direkt schließen
  (Freie in der Kette gehalten, `runs/slotsize`):
  - ±0,1/±6°: 7/16 schließen direkt;
  - ±0,15/±8° (etwa die SEMI-Schnittstellenmargen von Quadrat 4): 6/16.

  Auch mit Slot-Satz müssen die Streben daher im Slot noch etwa 2–4-fach geteilt werden.
- **Bedarf:** ein Slot-Satz für die lokale Box. Das ist die Erweiterung von [TF] T3, [SL4] SLIDE-4 und [S4] STRUT-4
  vom Kernradius 0,034 auf ±0,1/±3°. Alternativ ein Hohlraum-Kapazitätslemma.

**(G2) Winkelplatten gekippter Quadrate knapp außerhalb von SEMI.**
- Quadrat 8 um 1,95°–4,5° weiter gekippt, übrige in SEMI-Zielbreite, Freie ±0,05/±3°: g10 scheitert
  (Schranke 4,6668–4,6711). Erst ab 5,5° schließt es (4,687).
- Quadrat 5 verhält sich wie Quadrat 8. Das Wandquadrat 15 (Achse) schließt ab 2,5°.
- Die Platte von Quadrat 8 schließt, sobald alle übrigen Winkel ≤ ±0,5° liegen (Positionen ±0,03). Mit ±1,0° scheitert
  sie knapp (4,67528).
- Gegenläufige Doppelplatten (8 hi + 0 lo) schließen, gleichläufige Paare (8+0, 8+3, 8+7) nicht. Die volle Mitdrehung
  von 0, 3, 5, 8 (7 gegenläufig) schließt.
- Mehr g10-Runden oder -Knoten helfen nicht (20/600: gleiche Schranke).
- **Bedarf:** SEMI im Winkel über 1,95° hinaus, oder ein Blatttyp zweiter Ordnung. Sonst trägt der gekippte
  Winkelanteil den größten Teil des Slot-Teils.

**SEMI/g10-Naht bei Positionen: keine Lücke.**
- Positionsplatten an der Zielgrenze schließen mit Slot-Freien teils direkt (14/40 Geschwister), sonst in kleinen
  Teilbäumen (s53 vollständig: 309 Knoten, Tiefe 12).
- Das stimmt mit c1s Befund überein (Überlapp [0,025; 0,0275]).

## 5. Kosten pro E1-Bild

- **Slot-Teil** (freie Quadrate als in ihren Slots angenommen): ≈ 150 CPU-h (VERMUTUNG, Spanne ~30–700),
  überwiegend gekippte Winkelplatten (~70 %) und die ±0,05-Stufe (~25 %).
- **Voller Teil:** mindestens ×30 und nicht abschließbar ohne Lemma zu den Streben (G1).
- Es gibt ein E1-Bild in der Wurzel. Die übrigen 23 Atlasbilder betrifft das nicht.
- Vergleich: c1s zentrale Schätzung für ganz 2c war ~10³ CPU-h. Ohne G1/G2-Sätze wäre das E1-Gebiet allein von
  dieser Größe oder größer.

## 6. Exakte Prüfungen (VERIFIZIERT-EXAKT; `code/verify_leaves.py`, `runs/verify/verify_results.json`, Exit 0)

| Typ | Ergebnis | Pfade | Negativkontrollen |
|---|---|---|---|
| SEMI | 8/8 | Suche Exit 0; Einzelanfrage Exit 0 (Pfade A+B intern); JS-Pfad PASS | Quadrat 8 um +0,05 verschoben → Exit 1 |
| g10 | 8/8 | check_chain Exit 0, nfail 0; Enthaltensein (repariert, mit `assign`) Exit 0, Pfade A und B | Wandlinie +1/10 → abgelehnt; L_min 4,6198 → Exit 1; Klasse um 0,02 vergrößert → Exit 1 |
| Lemma C | 8/8 | exakt (Brüche, Cloud-Code) UND unabhängig mpmath.iv mit direkter Trigonometrie | Paar um 2 auseinander → nicht erzwungen |
| leer | 8/8 | exakt UND mpmath.iv | Box auf [0,T] erweitert → nicht leer |

- Das SEMI-Material sind die SEMI-Zelle und acht Teilzellen.
- **Vollständige Teilbäume** (`code/verify_tree.py`): s53 (309 Knoten, 155/155 Blätter) und s86 (153 Knoten, 77/77
  Blätter). Jede Teilung wurde aus der Wurzel deterministisch nachgerechnet und mit dem Protokoll verglichen (exakte
  Überdeckung). Jedes Blatt hat check_chain Exit 0 und Enthaltensein Exit 0 mit Pfaden A und B. Keine offenen Knoten.
  Beide gelten nur für den Slot-Teil (freie Quadrate in E1 ± 0,05/±3°).
- **Hinweis zu den Negativkontrollen.** Die Kontrolle „Ziel auf T + 1/100 oder T + 1/2 anheben" ist für
  Farkas-Blätter (claimed_bound inf) keine Negativkontrolle. Diese Zertifikate gelten für jedes Ziel. Pflicht ist
  daher die Korruption einer Wandlinie.

## 7. Empfohlene Parameter

1. **SEMI:** r = 17/500 (Satz x). Zielregionen aus a3a `logs/target_regions.json` als exakte Brüche schneiden, nicht
   runden.
2. **E1-Pfad:**
   - Positionen zuerst, E1 ± 0,05 nur wenn der Bereich ≥ 0,01 darüber hinausreicht, dann die Zielgrenzen.
   - Winkel K0/K1, Achswinkel-Platten sofort vorzeichenteilen.
   - Auf dem Pfad kein g10 und kein LP (die Knoten enthalten Fam).
3. **g10:**
   - nur auf Knoten ohne E1-Kernlage; rounds 10, max_nodes 150;
   - freie Quadrate in der Kette halten, sobald ihr Fenster zulässig ist und ihre Box ≤ ~0,3 misst (Slot-Test: 6/16
     schließen noch bei ±0,15/±8°). Weglassen nur bei voller Periode oder Hohlraum-Box; die Schwelle ≤ 0,2/8° dieses
     Laufs war zu streng;
   - Erzeuger-Modus `drop` mit expliziter Menge, bei leerer Menge `full`.
4. **Freie Quadrate:**
   - nie in E1-haltigen Knoten teilen (SEMI ignoriert sie);
   - in Platten erst ab Kern ≤ 0,07/4°;
   - Vollperioden-Klassen zuerst vorzeichenteilen (Regel aus Teil 1).
5. **Platten:** E1-Leiter auf den übrigen Koordinaten (Winkeltor 1°, Positionstor 0,03). Kontaktgraph-Gewichtung
   brachte nichts Eindeutiges (s23 besser, s53 schlechter).
6. **Vor dem großen Lauf:** G1-Satz (Slot für die lokale Box) und G2-Erweiterung von SEMI in den Winkeln. Danach
   erneut messen: der Slot-Teil sollte auf den Positionsanteil schrumpfen (≈ 6·10⁴ Knoten, ~40 CPU-h).

## 8. Offen

- Kein vollständiger lokaler Baum.
- Die Knuth-Stichproben sind klein (2–6 Tauchgänge je Geschwister, 10 Geschwister); an zwei vollständigen
  Teilbäumen unterschätzten sie um den Faktor 2–3.
- Die Slot-Box ±0,05/±3° ist angenommen, nicht bewiesen. Echte Slots sind entlang der Gleitrichtungen breiter (SEMI:
  Quadrat 4 gleitet bis −0,136 an Quadrat 8 entlang, ±8°).
- Die Top-Ebene (Ankünfte je E1-Bild) ist nicht gemessen.
- tbnb_certify ist unverändert.

## 9. Dateien

- `repairs/` (Teil 1), `code/`, `ext/`, `runs/` (census, sibdfs_slot, dives_slot, dives_drop, verify, exp1–3),
  `logs/`, `STATE.md`, `RESULT.md`.
