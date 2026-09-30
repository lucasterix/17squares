# C1 für die Cloud: Pilot Schritt 2c (E1-Muster, bnb2 + unsere Blatttypen), 30.09.2026

Verzeichnis `phase2/C/c1-2c-pilot` (Treiber `code/c1bnb.py`, Tauchgänge `code/c1_geodive.py`, Läufe `runs/`, Prüfungen `spot/`).
Der Mac war stark belastet (Last 30–46), deshalb nur 3,7 CPU-h. Kein ALERT. Status: alles FLOAT, außer §5 (VERIFIZIERT-EXAKT);
die Hochrechnung in §4 ist VERMUTUNG.

## 1. Wurzel und Oberstufe (FLOAT)
- **Wurzel** `runs/root_e1p`:
  - `make_pattern_root.py 'BL,BR,TR,TL' '2,2,1,2'` in der E1-Karte;
  - Seitenboxen nach dem Eckzonen-Lemma: [D+W, T−D−W];
  - mx-Normierung: oberes Seitenquadrat x ≤ T/2;
  - Warmstart und pre_lib aus `probe_e1pattern_fine.pkl`.
  - 24 Atlasbilder liegen in der Wurzel: alle Becken außer LAD_4.7353; Cantrell und 4.685293 je zweimal.
- **Reduktion an der Wurzel:** 253 CPU-s, Lücke 0,090, 18 Schnitte, log10-Volumen 39,8 → 31,9. Von den 38 Abschnittskindern wurde
  eine Stichprobe von 8 geprüft: alle billig geschlossen (5 Bibliothek, 3 leer).
- **Erster LP-Knoten** (Tiefe 18, int mit n = 6):
  - Zielwert 6,00000 = Bedarf schon ab Iteration 0 (E1 liegt im Knoten);
  - 54–139 CPU-s je Iteration; nach 19 CPU-min noch nicht konvergiert.
  - „Alle Klassen einzeln“ wurde von der Wurzel aus **nicht erreicht**.
  - Mittelteilung der int-Klasse in x bzw. y: Alle 14 Kinder (k = 0 … 6 Quadrate unten) bestehen die billigen Tests mit den
    Probe-Gewichten. Jede int-Teilung verzweigt also bis 7-fach in LP-Knoten.

## 2. Beckenbereiche mit LP (Teilläufe mit 17 Einzelklassen, ±0,1/±2°, FLOAT)
- **Burns:** 3 Reduktions-LPs (443, 177, 147 CPU-s; 28, 7, 5 Schnitte), danach echte Teilungen zu je 132–145 s.
  - M = Bedarf in 9/9 LP-Knoten, auch bei den 3 Geschwistern, die Burns nicht enthalten.
  - Bei der ersten echten Teilung liegen noch 26 Koordinaten über dem g10-Tor.
  - Die Reduktion schneidet keinen Winkel.
- **E1:** 4 LPs, M = Bedarf 4/4; 31 Kernkoordinaten liegen über der SEMI-Breite.
- **Generischer Knoten** (Mittelpunkt von E1 und Burns): LP M = Bedarf; g10 schließt ihn in 3,2 CPU-s.
- **Verschiebungstest:** Eine Burns-Klasse wird verschoben, die übrigen liegen bei ±0,05/±1°.
  - g10 schließt 5/5, die Ladung 2/5.
  - Mit den übrigen Klassen bei ±0,1/±3° schließt g10 nur noch 1/5.

## 3. Geometrische Knuth-Tauchgänge (kein LP; SEMI/g10 an jedem Einzelklassen-Knoten bis (0,32; 46°); FLOAT)
**Innere Knoten N_int** (22 vollständige Tauchgänge, 4,4 CPU-s je Knotentest, 2 Tests je innerem Knoten):

| Start | N_int |
|---|---|
| Burns ab Tiefe 40, nach der Ladung (8 Tauchgänge) | 267 … 3,3·10⁴, Mittel 6,8·10³ ± 3,8·10³ |
| Burns ab Teilwurzel, ohne Ladung | 651; 2443 |
| M2 | 21; 263; 823 |
| Cantrell | 117; 403; 515 |
| E1 (6 Tauchgänge) | 219 … 1083 |
| gepoolt | Mittel 2,8·10³, Median 583 |

**Geführte Pfade:**
- **Burns:** Nach 34 Ebenen am Tor (0,093; 3,06°) schließt g10 die Burns-Zelle nicht. Nach 4 weiteren Winkelhalbierungen schließt sie.
  Auf diesem Pfad schließt das Geschwister bei 9 von 18 Positionsteilungen, aber nur bei 1 von 16 Winkelteilungen.
  Über alle Zufallstauchgänge: Positionsteilungen 294/408 (72 %), Winkel- und Vorzeichenteilungen 21/85 (25 %).
- **E1:** SEMI schließt die E1-Zelle nach 63 + 13 Ebenen (Kern ≤ 0,036, ≤ 2°).
  - Eine Nachbarzelle, in der Quadrat 14 um 0,015–0,034 verschoben ist, wird mit einem Schnitt bei E1 − 0,0275 geschlossen:
    innen SEMI, außen g10.
  - g10 schließt die äußeren Scheiben ab 0,025 (5/5). SEMI und g10 überlappen sich also; es gibt keinen Spalt.

**Gegenproben:**
- Freie Quadrate nie teilen: g10 ist nie anwendbar, der Baum terminiert nicht.
- g10 erst zulassen, wenn alle Klassen ≤ (0,3; 30°) sind: W ≈ 2⁷⁵.

## 4. Hochrechnung 2c (VERMUTUNG, Knuth-Schätzer)
Der Knuth-Schätzer ist erwartungstreu, aber schwer-schwänzig. Mit 2–8 Tauchgängen je Becken wird der Mittelwert eher unterschätzt.
- **Je Beckenbild und Ankunft:** 1,8 CPU-h (geometrisches Mittel) bis 6,9 CPU-h (Mittel), schlimmste Gruppe (Burns) 16,6 CPU-h.
- **Lokal gesamt** (24 Bilder × 1–10 Ankünfte): 4·10¹ / 5·10² / 4·10³ CPU-h für niedrig / zentral / hoch.
- **Oberstufe** (ungemessen): 10²–10⁴ LP-Knoten zu 0,1–0,5 CPU-h, also 10 bis 5·10³ CPU-h.
- **Gesamt mit dem empfohlenen Design: ~10² – 10⁴ CPU-h, zentral ~10³ CPU-h** (≈ 1,3 Tage auf 32 vCPU).
- **bnb2 wie heute** (LP an jedem Knoten mit 130–440 s statt 9 s; g10 erst ab (0,1; 2°); freie Quadrate nie geteilt):
  mindestens Faktor 20 teurer, im E1-Bereich nicht terminierend.
- **Treiber:**
  1. Winkelteilungen nahe den Becken, bei denen beide Kinder offen bleiben;
  2. die Zahl der Ankünfte je Becken und die Kosten der Oberstufen-LPs (größter ungemessener Posten).

## 5. Exakte Stichproben (VERIFIZIERT-EXAKT)
- **g10, 11/11:**
  - `check_chain.py`: Exit 0; mit Ziel T + 1/100: Exit 1.
  - `g10_contain_exact.py` (zwei Pfade): Exit 0; mit L_min = 4,6198: Exit 1; mit vergrößertem Knoten: Exit 1.
- **SEMI, 6/6** (davon 1 echte Schließung auf dem E1-Pfad):
  - Pfade A+B: Exit 0; JS: PASS.
  - Negativkontrollen: Verschiebung → Exit 1; falsches g → Exit 1; r = 1/100 → Exit 2 (Eingabe abgelehnt).
- **Ladung, 4/4:** `bnb_certify` und `verify_untied.js` geben PASS mit identischen ganzzahligen Überschüssen.
  Negativkontrolle am E1-Knoten: INCOMPLETE bzw. FAIL.

## 6. Empfehlungen
1. **Einzelklassen-Knoten bis (0,3; 45°):** g10/SEMI zuerst, kein LP. In den Teilläufen schloss das LP 0 von 14 solchen Knoten,
   im Verschiebungstest 2 von 5; g10 schloss dort alle 5.
2. **E1:** Die freien Quadrate so weit teilen, wie g10 es braucht. Kernschnitte an der SEMI-Grenze E1 ± ρ± setzen, nicht am Median.
3. **Beckenzellen:** Positionen zuerst teilen. Winkel beckenzentriert schneiden. Alternativ Enthaltensein in vorab zertifizierten
   zentrierten g10-Boxen für alle 24 Bilder.
4. **Oberstufe:** Gewichte vorab berechnen (pre_lib) und reduzieren, statt jedes LP bis zur Konvergenz zu rechnen. Messen, bevor 2c startet.
5. **Fehler in `bnb2._basins_in`:** `bnb.init_worker` überschreibt `iv['b']` mit B/2, daher ignoriert die Beckenzuordnung die obere
   Winkelgrenze. Beispiel: Ein Quadrat bei 10° gilt als Mitglied der Klasse |θ| ≤ 1,72°. Das betrifft nur die Etiketten der Restboxen.
   Korrektur: `chain_ab = [(k/6000, min((k+1)/6000, THI))]`.
