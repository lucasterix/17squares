# Strukturelle Reduktion der Rechnung 2a/2b: Befunde und Lösung (01.10. 01:40 MESZ, Fork)

> **Stand: Dokumentation, keine Handlungsanweisung an local-results.** Die Übernahme entscheidet der Nutzer. Die Produktion ist seit M13 angehalten. Ein Patch (Vererbung pro Task, CG_GAP 0,20) liegt getestet auf s17 unter /root/fork/ab/code; eine M-Meldung folgt erst nach Freigabe.


Auftrag des Nutzers (00:11): eine Methode finden, die die Rechnung strukturell möglich macht, mit 90 % weniger Gesamtaufwand. Die Ketten sollen oben schließen. Die Produktion ist seit 00:07 gestoppt (M13).

## 1. Diagnose: warum der Aufwand uferlos ist

D1. **Teilen senkt die Schranke fast nie** [NUMERISCH, alle Familien-Events nach dem Kettenfix].
- Grundlage: 7837 Teilungen, deren Kinder alle ausgewertet sind.
- In 28 % schließen alle Kinder. Bei den übrigen hat das schlechteste Kind in 39 % exakt den LP-Wert des Elternknotens (|Δ| < 1e-6) und in 56 % bis auf 1e-3. Die mediane Senkung ist 0,000.
- Ursache [BEWIESEN, schwache Dualität]: Trägt die optimale Elternduale links vom Schnitt die Masse j, ist sie im Kind (j, n−j) zulässig, also gilt M(Kind) ≥ M(Eltern). Der erreichbare Massenbereich über die entartete Optimalseite ist ≥ 1 breit (degen-norm), deshalb findet fast jeder Schnitt ein solches Kind.
- Folge: lange Ketten mit gleicher Schranke. Fortschritt kommt nur vom Schließen der anderen Kinder.

D2. **Die Duale oben ist ein „verschmierter“ Bruchteil-Gegner** [NUMERISCH].
- Beispiel: 4 Innenringquadrate liegen auf 241 Lagen mit höchstens 0,15 Masse je Lage.
- Die Verschmierung nutzt die Lücken zwischen den endlich vielen Sites des Orbitsystems (Diskretisierung). Ab den symmetrisierten Dualen gerechnet überschreitet sie außerdem die geometrische Zentrumskapazität in Kreisen vom Durchmesser 1 um bis zu 13 %, in adaptiven Cliquen um bis zu 33 % (cellcap).
- Echte Packungen dieser Knoten brauchen laut Zensus L ≥ 4,82. Die Knoten sind also geometrisch weit von machbar entfernt; nur die Relaxation ist schwach.

D3. **Spaltengenerierung (CG) senkt die Lücke je Runde um 0,09–0,15** [NUMERISCH, 2186 nicht entartete Produktionsläufe; Median je Bin 0,086–0,146, Quartile 0,06–0,17; 130–275 CPU-s].
- Am eck-entarteten Knoten f7_c4 r.0.6.4.2 bringt renorm-bepreiste CG in 3 Runden 0,225 → 0,124 → 0,076 → ≈ 0,055.
- Heute läuft CG aber nur bei Lücke ≤ 0,12, also nie an oberen Knoten. Zudem gehen ihre Orbits an die Kinder verloren: Sie wirken dort nur als feste Bibliothek, und jedes Kind startet wieder im Basissystem.

D4. **Rückblick** [NUMERISCH]: 1209 der 1213 CPU-h lagen unter obersten Teilungen, deren Lücke schon im CG-Fenster lag.
- Lücke ≤ 0,06: 58 Knoten mit 612 CPU-h darunter; heute schließt CG dort ≈ 100 %.
- Lücke 0,06–0,12: 95 Knoten mit 597 CPU-h darunter; Erfolgsquote ≈ 75 %.
- Mit der heutigen Schranke von Anfang an wären rund 85 % gespart worden.

D5. **Eck-Normierung sättigt** [BEWIESEN]: Bei c = 4 gilt M ≤ need immer. Das Pricing sieht dort die Duale des Zählvektors, und die CG-Senkung liegt im Median bei 0,018. Ob ein Knoten ausgeschlossen wird, hängt nicht von der Normierung ab, das Pricing aber schon.

D6. **Produktions-M an Teilungsknoten sind Frühabbruch-Werte** (EARLY_SPLIT). Konvergiert liegen die Wurzellücken bei ≈ +0,44 statt +0,25 (cellcap: f10_c2 r.0, f10_c1 r.5).

D7. **Kapazitätszellen mit festem Gitter bringen nichts** [NUMERISCH, cellcap]. Im Optimum ist die Ladungslandschaft flach, und generische D4-Bahnen haben Kapazität 8 ≥ n. Adaptive Cliquen-Regionen sind noch offen.

## 2. Lösung: „Stärken statt Teilen“ (tbnb v3)

1. **CG an jedem nicht ausgeschlossenen Knoten**, nicht nur bei Lücke ≤ 0,12.
   - Vorher das LP konvergieren (kein Frühabbruch an CG-Knoten).
   - Oben (Tiefe ≤ 2) 2–3 Runden, sonst 1 Runde; Runde 2 nach Regel a/MAXGAP.
2. **Vererbung**: Kinder übernehmen die Punkt-Orbits des Elternknotens als LP-Spalten.
   - BEWIESEN: Im selben erweiterten System gilt M(Kind) ≤ M(Eltern), denn die Kind-Lagen sind eine Teilmenge und die Zählteilung erhöht die Klassenminima.
   - Die Stärkung summiert sich also entlang des Pfads.
   - Kappung: nur Orbits mit Gewicht > 0 im Eltern-Optimum weitergeben.
3. **Pricing immer auf einer nicht gesättigten Normierung** (größte Nicht-Eck-Klasse), damit eck-entartete Knoten informative Duale liefern.
4. Burns-Schatten bleiben geparkt (Endspiel SEMI-Burns); daran ändert sich nichts.

Gültigkeit: Das Zertifikat bleibt Basis-Präfix plus K Punkt-Orbits. Das ist dasselbe Format, das das Review rv-cg geprüft hat (Punkt-Orbits in beliebiger Zahl); JS- und Python-Prüfer bleiben unverändert.

## 3. Belege der Nacht (Stand 00:57, werden ergänzt)

**Heutige Methode ist unbeschränkt** [NUMERISCH].
- probe (Knuth-Abstiege mit heutigem Code, 25 Proben): Die Verteilung ist extrem schwer-schwänzig. Die meisten Startknoten schließen nach 1–2 Ebenen, jede vierte Probe hat aber N̂ = 10²–10³.
  - f10_c1 ≈ 1400 Server-CPU-h [600–2250].
  - f10_c2: ein Pfad mit N̂ 8,5·10⁴.
  - f9_c3: ein Pfad, auf dem die Lücke über 15 Teilungen bei +0,17…0,39 bleibt, N̂ 5,8·10⁷.
- theo: Rest der 17 lokalen Familien 2,2·10³–2·10⁴ CPU-h, dazu 12 Familien ohne Daten; Endspiel (2c + Burns) ≈ 2–3·10³.

**Reproduktionszahl oben > 1** [NUMERISCH, Teilungen mit Lücke ≥ 0,06 nach dem Kettenfix].
- Im Mittel ≈ 1,1 offene Kinder je Teilung: überkritischer Verzweigungsprozess bis zu kleinen Lücken, daher die Explosionen.
- Nach Teilungstyp, offene Kinder je Teilung:
  - y-int ≈ 0,7 (72 % sofort geschlossen);
  - x-int ≈ 1,0;
  - x-mid ≈ 1,3;
  - t-mid ≈ 1,5;
  - t-corner ≈ 1,5.
- Rechnerisch: m ≈ 1,1 → 0,6 entspricht etwa 10×.

**Stärken und Vererben, Pfadtests** [NUMERISCH, grobe Kette, konvergiert].
- Lücke der Wurzeln, M0 → nach CG-Runde 1 → nach Runde 2 (1100–1250 CPU-s, RSS ≈ 3,9 GB):
  - f10_c1 r.1: +0,341 → +0,168 → +0,115
  - f10_c0 r.3: +0,271 → +0,131 → +0,070
  - f11_c2 r.1: +0,491 → +0,339 → +0,294
  - f9_c3 r.0: +0,499 → +0,371 → +0,323
  - f10_c2 r.0 (degen-norm, Mac, 1 Runde): +0,441 → +0,259
- Ebene 1 (Produktionsteilung, Erbe plus 1 CG-Runde je Kind):
  - f10_c1 r.1: 4/8 Kinder sofort ausgeschlossen.
  - f10_c2 r.0: 3/8, darunter r.0.7, das in der Produktion 26 Knoten brauchte.
  - Offene Kinder starten exakt beim Elternwert (Dualübertrag) und sinken nur durch ihre eigene CG-Runde. Bei f10_c2 r.0 fällt das schlechteste Kind von +0,259 auf +0,202, also −0,057 je Ebene, mit abnehmenden Rundengewinnen.
- Folgerung: Stärken und Vererben allein gibt einen Faktor von etwa 2–5 [VERMUTUNG]. 90 % braucht zusätzlich eine Teilungswahl mit wenigen offenen Kindern; Strong-Branching-Test läuft.

**A/B an vollständigen Produktions-Teilbäumen aus der CG-Ära** [NUMERISCH, s17, voller tbnb-Treiber, kalt ohne Eltern-Warmzeilen, THM_LIBS=0].
- Variante B = heutiger Code (M10) + Vererbung der CG-Orbits an alle Nachfahren (INHERIT=1) + CG_GAP 0,20.
- Referenz A′ = heutiger Code (M10) ohne diese beiden Änderungen.

| Teilbaum (Lücke an der Wurzel, Produktion) | Produktion | B (neu) | Ersparnis |
|---|---|---|---|
| f10_c1 r.5.3.4.7.3.7.2 (+0,150) | 246 Knoten, 12,4 CPU-h | **1 Knoten, 0,12 CPU-h** (CG schließt die Wurzel) | 99 % |
| f11_c2 r.1.6.4.5.3.2.3.1.1 (+0,159) | 320 Knoten, 13,0 CPU-h | **3 Knoten, 0,44 CPU-h** ¹ | 97 % |
| f10_c2 r.2.6.5.6.5.2.0.5.2.2.1.1.1 (+0,155) | 192 Knoten, 8,0 CPU-h | 13 Knoten, 0,90 CPU-h, 3 offen (01:25) | läuft |

¹ Die Wurzel kommt mit CG auf +0,045. Beide Kinder schließen im Grund-LP mit den geerbten Orbits, ohne eigene CG-Runde.

- A′ am f10_c1-Teilbaum um 01:25: 41 Knoten, 16 offen, 0,86 CPU-h, wächst weiter.
- **Zertifizierung:** Das B-Blatt aus f10_c1 ist exakt verifiziert, Python STATUS PASS (Überschuss 18 513 846). Die Blätter mit geerbten Orbits aus f11_c2 werden gerade geprüft.

**Rückblick mit der neuen Einstellung** [NUMERISCH].
- 96 % der gesamten bisherigen Produktion (1110 von 1160 CPU-h) liegen unter 101 obersten Teilungen mit Lücke −0,01 … 0,20.
- Genau solche Teilbäume schließt B im A/B mit 1–11 % der Produktionskosten.
- Davon liegen ≈ 257 CPU-h in eck-entarteten Familien (f6_c4 105, f9_c4 78, f7_c4 74). Dort braucht CG zusätzlich renorm-Pricing (D5), sonst ist der Gewinn klein.

**Strong Branching** (f10_c1 r.1, alternative Teilungen int x/y und mid x, Kinder mit Erbe und 1 CG-Runde): Die Kinder starten wieder exakt beim Elternwert +0,1145 und landen nach CG bei +0,082 … +0,084. Wie bei der Produktionsteilung; die Teilungswahl ist nicht der Hebel.

**Umrechnung Schrankengewinn → Ersparnis** [cellcap, aus 19 228 Knoten bzw. 728 CPU-h der Nicht-c4-Familien]:

| gleichmäßig schärferes LP um δ | Ersparnis |
|---|---|
| 0,01 | 20 % |
| 0,02 | 31 % |
| 0,05 | 39 % (bis hier exakt) |
| 0,10 | 76 % |
| 0,15 | 87 % (91 % CPU) |
| 0,20 | ≈ 90 % (optimistisch) |

⇒ **90 % verlangen δ ≈ 0,15–0,2 an den oberen Knoten.** Zwei CG-Runden an der Wurzel liefern −0,18 … −0,23, und die Vererbung reicht das an den Teilbaum weiter. Hinweis: Die Produktions-M an Teilungsknoten sind Frühsplit-Werte; konvergiert liegen die flachen Knoten doppelt so weit weg (z. B. f9_c3 r.1 +0,439 statt +0,061).

**Umfang** [lowf]:
- 29 Familien mit 209 Wurzelfällen.
- c = 0 mit kleinem h sowie f = 6 mit c ≤ 2 schließen an der Wurzel.
- Alle c ≥ 1 ab f = 7 haben Wurzellücken +0,12 … +0,42.
- Produktion je tief bearbeitetem Wurzelfall: 18–232 CPU-h, Median 67; keiner ist fertig.

**Ohne Wirkung** [NUMERISCH]:
- Kapazitätszellen mit festem Gitter: Gewinn 0,0000. Adaptive Cliquen werden von Punkt-Sites dominiert, bringen also nichts Eigenes.
- Vorhandene globale Sätze: ≈ 1× (theo).
- Neue Teilungsregel gegen Plateaus: seit CG nur 1–15 % Plateau-Anteil (fracsplit).

## 3b. Wurzelfälle mit breitem CG-Fenster [lowf, NUMERISCH]

- Mit CG_GAP 0,45 an der Wurzel schließen f8_c0 r.2 (+0,131 → −0,043, 1171 s) und f7_c1 r.0 (+0,152 → −0,036, 1107 s) direkt an der Wurzel.
- f8_c1 r.0 (+0,190) lag um 01:28 bei −0,012 (grenzwertig). f7_c2 r.0 (+0,300) schließt mit einer Runde nicht.
- Alle 7 Knoten, die im Hauptlauf eine CG-Runde erreichten (konvergierte Lücke +0,06 … +0,11), schlossen. Je Runde sank M um 0,12 … 0,22.
- 38 % der geteilten Wurzelfälle liegen bei Lücke ≤ 0,20.
- In der Produktion kostet ein solcher Wurzelfall im Median ≈ 10³ Knoten bzw. 67 CPU-h; mit breitem Fenster ≈ 0,3 CPU-h.

## 3c. Pfadtests an harten Wurzeln [degen-norm, NUMERISCH]

- Wurzel-CG: Runde 1 bringt 0,05–0,21, Runde 2 weniger.
- Ebene 1 mit Erbe: 3–4 Kinder schließen sofort. Bei f9_c3 r.0 gehört r.0.8 dazu, das in der Produktion 43 Knoten brauchte.
- Das hängende Kind sinkt nur um die CG-Runde des Kindes: −0,016 … −0,057 je Ebene, abnehmend.
- Strong Branching: kein Schnitt senkt das schlechteste Kind um mehr als ≈ 0,01.
- Einschätzung degen-norm für die härtesten Wurzeläste (Lücke 0,3–0,5): 6–10 statt 15–25 Ebenen, netto 40–70 % [VERMUTUNG].

## 3d. Hochrechnung 2a/2b [VERMUTUNG, aus den Messungen oben]

**Heutige Methode** (lowf, probe, theo):
- ≈ 154 Wurzelfälle mit positiver Lücke; Rest ≈ 9 300 CPU-h (2 500–32 000).
- Einzelne Pfade haben 10⁶–10⁹ Knoten.
- Dazu das Endspiel (2c, Burns) mit ≈ 2–3·10³ CPU-h.

**Neue Einstellung** („Stärken und Vererben“):
- ≈ 38 % der Wurzelfälle (Lücke ≤ 0,2) schließen an der Wurzel: je ≈ 0,3–0,5 CPU-h, zusammen ≈ 25 CPU-h.
- ≈ 62 % (Lücke 0,2–0,5): 2 CG-Runden an der Wurzel, dann eine Teilung. Die Kinder landen mit Erbe größtenteils bei ≤ 0,2, und solche Teilbäume schließen laut A/B mit 1–13 Knoten. Das ergibt je Wurzelfall ≈ 5–15 CPU-h; für die härtesten gilt degens Faktor 40–70 %.
- Zusammen ≈ 0,5–2·10³ CPU-h statt ≈ 9·10³, **also rund 80–95 % weniger** für 2a/2b. Das Endspiel ist darin nicht enthalten.

## 3e. Endstand 01:38–01:40 [NUMERISCH]

**A/B abgeschlossen:**
- f10_c1: 246 → 1 Knoten, 12,4 → 0,12 CPU-h.
- f11_c2: 320 → 3 Knoten, 13,0 → 0,44 CPU-h.
- f10_c2: 192 → 13 Knoten, 8,0 → 1,33 CPU-h.
- **Summe 758 → 17 Knoten, 33,4 → 1,89 CPU-h (−94 %).**
- Die faire Referenz A′ (heutiger Code ohne Erbe, CG_GAP 0,12) steht am f10_c1-Teilbaum bei 54 Knoten und 1,72 CPU-h, 15 offen, und läuft weiter.
- Variante C (CG an jedem Knoten) schließt diesen Teilbaum ebenfalls an der Wurzel (0,09 CPU-h).

**Zertifizierung:** Die Blätter mit geerbten Orbits (f11_c2, 2 Blätter) sind exakt verifiziert, Python STATUS PASS (Überschuss 15 485 867 bzw. 13 735 425). Das B-Blatt aus f10_c1 ebenfalls (18 513 846).

**Harter Kern:**
- Auf dem harten Pfad f10_c2 r.0 (degen-norm, CG und Erbe auf jeder Ebene) sinkt das schlechteste Kind je Ebene um −0,057, −0,030, −0,009. Es strebt gegen ≈ +0,15, und die Knotenkosten steigen auf 840–930 CPU-s.
- Explosionspfade aus probe, nach 11 min alt (XA) gegen neu (XB):

  | Startknoten | XA | XB |
  |---|---|---|
  | f10_c2 r.0.3.3 | 102 Knoten, 74 offen | 87 Knoten, 64 offen |
  | f9_c3 r.0.4.3.0.2 | 88 Knoten, 61 offen | 84 Knoten, 61 offen |

  Beide wachsen gleich schnell; die Lücken liegen dort über 0,2, CG greift nicht.
- Folgerung: Im harten Kern reicht die Punkt-Relaxation prinzipiell nicht. Nötig ist eine stärkere Relaxation, z. B. orientierungsbewusste Konflikt- oder Cliquen-Regeln über Lage-Regionen (x, y, θ): In der Dualpackung tragen echt überlappende Cliquen 1,53–1,58 statt ≤ 1 (cellcap). Alternativ ein geometrisches Orakel (theo).

## 4. Offene Messungen

- Pfadtests auf s17: f9_c3 r.0, f10_c1 r.1, f10_c1 r.6, f10_c2 r.2, f11_c2 r.1, f10_c0 r.3; auf dem Mac f10_c2 r.0.
- Produktion zum Vergleich:

  | Wurzelfall | Produktion bisher | offene Knoten |
  |---|---|---|
  | f10_c2 r.2 | 155 CPU-h, 3901 Knoten | 113 |
  | f11_c2 r.1 | 67 CPU-h | 78 |
  | f9_c3 r.0 | 42 CPU-h | 189 |
  | f10_c2 r.0 | 40 CPU-h | 118 |

  Keiner dieser Wurzelfälle ist abgeschlossen.
