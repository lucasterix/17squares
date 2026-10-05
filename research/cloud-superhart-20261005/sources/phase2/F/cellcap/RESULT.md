# cellcap – Kapazitätszellen für das gebundene Klassen-LP (01.10.2026, 00:15–01:10 MESZ)

Agent „cellcap“ (Fork-Sitzung). Evidenzstufen: BEWIESEN / VERIFIZIERT-EXAKT / NUMERISCH / VERMUTUNG / OFFEN.

Rechner und Umgebung:
- s17 ab etwa 00:20 freigegeben. Arbeitsverzeichnis `/root/fork/cellcap/`, Code-Kopie von `/root/s17/local/*.py` in `code/`. md5 von tbnb, tied_lp, capped_lp, interval_class_lp und sweep stimmt mit dem Live-Klon überein.
- Wie in der Produktion: `LP_SOLVER=simplex CHECK_SAFETY=1e-5 LP_TUNE=1 CG_ROUNDS=0`, 1 Thread, nice 10, Kettenbreite 1/1500 (so auch in der Produktion an diesen Knoten).
- Höchstens 8 eigene Prozesse.
- Hinweis: `mkdir`/`cp` nach `/root/fork/cellcap/` liefen um 00:17, also VOR der Sperrmeldung. In `/root/s17/local/` wurde nichts geschrieben. Zweimal hat ein zu breites `pkill -f`/`pgrep -f` die eigene ssh-Shell beendet. Dabei wurden nur eigene Prozesse getroffen.

## 0. Urteile

1. **Gültigkeit der Zellkapazität: BEWIESEN (§1)**, auch in einer allgemeineren Form: Man nehme D4-Bahnen beliebiger Regionen mit Durchmesser < 1 (Zellen, Kreisscheiben, Cliquen-Hüllen). Die Ungleichung lautet Σ_i c_O(p_i) ≤ |O|. Mit v = 0 erhält man das heutige LP.
2. **T/7-Zellen bringen an allen gerechneten flachen Knoten NICHTS: Gewinn 0,0000, NUMERISCH (§2).** Fluss bei gleichem w an 7 Knoten, Zell-LP bis zur Konvergenz an 6 Knoten.
   - Das Fluss-Zertifikat bei gleichem End-w ist gleich Σ n_c G_c.
   - Das LP mit v-Spalten konvergiert mit v ≡ 0 und liefert denselben Wert M.
   - Ursachen:
     - (a) Die Ladungslandschaft im LP-Optimum ist flach. Jede Klasse erreicht ihr Minimum G_c in praktisch jeder Zelle, auch in der Zentrumszelle mit Kapazität 1.
     - (b) Die Dualmasse (die fraktionale Packung) liegt in jeder Bahn unter der Kapazität. Generische Bahnen haben Kapazität 8 ≥ n.
   - Die Annahme „alle n Quadrate sitzen am billigsten Ort“ trifft im Optimum nicht zu. Dort sind alle Orte gleich billig.
3. **Feinere oder größere Regionen (§3), NUMERISCH.** Dichtetest der symmetrisierten Dualpackung:
   - Achsenparallele Quadrate der Seite 0,70 (Kapazität 1): höchstens 0,80–0,97.
   - Quadrate der Seite 1,41 (Kapazität 4): höchstens 2,80–2,85.
   - Beide sind also nie verletzt. Nur runde Regionen mit Durchmesser < 1 sind leicht verletzt: Kreisscheiben 1,07–1,13, Cliquen-Hüllen 1,10–1,33.
   - Mit festen Zeilen (optimistisch) scheint das M um 0,005–0,15 zu senken. Das ist fast ganz ein Artefakt fehlender Zeilen.
   - Mit Zeilen-Separation bleiben 0,0001–0,018 (Hüllen) bzw. 0,0165 (Scheiben an f10_c1 r.0). Diese Werte sind heuristisch separiert
     und durch Sonden gestützt, aber NICHT zertifiziert (§3). Dafür bräuchte es einen neuen Sweep für runde Regionen.
4. **Potential für die Baumtiefe (§4).** Eine gleichmäßige Verbesserung δ des LP-Werts spart in den Nicht-c4-Familien (19 228 Knoten, 728 CPU-h):
   - δ = 0,01: 20 % Knoten
   - δ = 0,02: 31 %
   - δ = 0,05: 39 % (bis δ = 0,05 exakt aus den Events)
   - δ = 0,10: 76 %
   - δ = 0,15: 87 %/91 % CPU (für δ > 0,05 optimistisch)
   - **90 % verlangen also δ ≈ 0,15–0,2 an den oberen Knoten.** Kapazitätszellen liefern 0 bis höchstens etwa 0,02 und damit sicher keine 90 %. VERMUTUNG mit numerischer Grundlage.
5. **Nebenbefund:** An Split-Knoten sind die Produktions-M Frühsplit-Werte. Konvergiert ist der Abstand fast doppelt so groß:
   - f10_c2 r.0: +0,441 (Produktion +0,258)
   - f10_c1 r.5: +0,446 (+0,251)
   - f9_c3 r.0: +0,499 (+0,276)
   - f9_c3 r.1: +0,439 (+0,061)
6. **Korrektur zur Idee:** Aus „Seite < 2“ folgt NICHT „höchstens 4 Zentren“. Gegenbeispiel Seite 1,9: vier Ecken plus Mitte haben paarweise Abstand ≥ 1,34. Richtig ist: Seite < √2 ⇒ ≤ 4 Zentren, weil 5 Punkte im Quadrat der Seite s ein Paar mit Abstand ≤ s/√2 haben (Schubfach auf 4 Viertelquadrate, BEWIESEN). Seite < 1/√2 ⇒ ≤ 1 Zentrum.

## 1. Gültigkeit (BEWIESEN)

**Lemma.** Sei 𝓡 eine D4-invariante Familie von Regionen R ⊂ [0,T]² mit diam R < 1. Sei O ⊂ 𝓡 eine D4-Bahn und
c_O(p) = #{R ∈ O : Zentrum(p) ∈ R}. Dann gilt für jede Packung (Quadrate i, kanonische Bilder p_i = g_i(Quadrat i), g_i ∈ D4):
Σ_i c_O(p_i) ≤ |O|.

*Beweis.* Sei x_i das tatsächliche Zentrum. Es gilt Zentrum(p_i) ∈ R ⟺ x_i ∈ g_i⁻¹R, und g_i⁻¹ permutiert O. Daraus folgt
c_O(p_i) = #{R' ∈ O : x_i ∈ R'} und Σ_i c_O(p_i) = Σ_{R'∈O} #{i : x_i ∈ R'}.
Disjunkte Einheitsquadrate enthalten disjunkte offene Inkreise mit Radius 1/2, also |x_i − x_j| ≥ 1. Eine Region mit Durchmesser < 1
enthält daher höchstens ein Zentrum. ∎

**LP.**
- Zeilen: a_p·w − G_c − Σ_O c_O(p) v_O ≥ 0 (mit G_0 ≡ 1), v_O ≤ 0.
- Ziel: c·w − Σ_{c≥1} n_c G_c − Σ_O |O| v_O.
- Für eine Packung gilt c·w ≥ Σ_i a_{p_i}·w (Kerne disjunkt) ≥ Σ_c n_c G_c + Σ_O v_O Σ_i c_O(p_i) ≥ Σ_c n_c G_c + Σ_O |O| v_O.
- Daraus folgt Ziel ≥ n_0. Also bedeutet M < n_0: keine Packung.
- Mit v = 0 ergibt sich das heutige LP, das neue LP ist also nie schwächer.

Sonderfälle:
- Gitter der Seite T/N: Für N ≥ 7 ist die Diagonale √2·T/7 = 0,9446 < 1. Abgeschlossene Zellen sind erlaubt. Ein Zentrum auf einer Zellgrenze
  wird irgendeiner der Zellen zugeordnet (Transportform: jede Zelle höchstens |Bahn|-mal).
- Kreisscheiben mit Radius 1/2 (offen) und konvexe Hüllen von Punktmengen mit paarweisem Abstand < 1 sind ebenfalls erlaubt.

Zertifikat:
- Die exakten Minima je (Klasse, Zelle) liefert der vorhandene Sweep auf dem Kasten Box ∩ Zelle. Die Zellgrenzen k·T/N sind rational.
- Dazu kommt ein kleines Transport-LP mit rationalem Dual.
- Für runde Regionen braucht man eine konservative Kachelung (§3, `regioncert.py`).
- Nicht umgesetzt, weil der Gewinn 0 ist.

## 2. Nachträglicher Test und LP mit T/7-Zellen (NUMERISCH)

Aufbau:
- Gitter 7 × 7, Seite T/7 = 0,668, D4-Bahnen mit Kapazität |Bahn| (1, 4 oder 8).
- Separation je (Klasse, Zelle) über Box ∩ Zelle.
- Warmstart: Zeilen-pkl der Produktion für den Knoten.
- „heute“: M − need konvergiert, ohne Frühsplit.
  - „Prod.“: aus der Produktion (dort konvergiert, Status not_excluded).
  - Sonst eigener Lauf mit `run_capped`, `eps_split=None`, warm.

| Knoten | Klassen (need-Klasse zuerst) | heute M − need | Fluss bei gleichem w | LP mit Zellen M − need | v < 0 | CPU heute / Zellen | Zeilen heute / Zellen |
|---|---|---:|---:|---:|---:|---:|---:|
| f10_c1 r.0 | mid9 int7 corner1 | +0,18600 (Prod.) | +0,18600 (Gewinn 0) | +0,18590 | 0 | 358 s (Prod., kalt) / 160 s (warm) | 7 034 / 4 376 |
| f10_c1 r.5 | int7 mid7 corner1 hugL1 hugR1 | +0,44614 | +0,44614 (0) | +0,44614 | 0 | 215 s / 438 s | 7 010 / 12 687 |
| f10_c1 r.2.7 | mid7 int.ring7 hugR2 corner1 | +0,10253 (Prod.) | +0,10253 (0) | +0,09882 ¹ | 0 | 341 s (Prod.) / 63 s | – / 2 451 |
| f10_c1 r.5.7 | mid7 int.ring7 corner1 hugL1 hugR1 | +0,15197 (Prod.) | +0,15197 (0) | +0,15185 | 0 | 438 s (Prod.) / 106 s | – / 2 814 |
| f10_c2 r.0 | mid8 int7 corner2 | +0,44144 | +0,44144 (0) | +0,44144 | 0 | 86 s / 253 s | 5 555 / 10 566 |
| f9_c3 r.0 | int8 corner3 mid6 | +0,49908 (kalt) | +0,49908 (0) | – | – | 173 s / – | 6 777 / – |
| f9_c3 r.1 | int8 corner3 hugR1 mid5 | +0,43878 | +0,43878 (0) | +0,43878 | 0 | 212 s / 404 s | 6 913 / 12 548 |

¹ Das Zell-LP hat v ≡ 0. Das reine Zertifikat an seinem End-w ist ebenfalls +0,09882. Der Unterschied zu +0,1025 kommt also
von der unvollständigeren Konvergenz der Produktion, nicht von den Zellen.

Weitere Beobachtungen:
- Fluss bei gleichem w: An allen Knoten sind die Minima je Bahn innerhalb 1e-12 gleich G_c. Beispiel f10_c1 r.0: int hat in allen
  6 Bahnen 0,95242, auch in der Zentrumszelle (3,3) mit Kapazität 1; mid hat überall 1,00000.
- Nur corner und hug haben leicht abgestufte Minima, aber n ≤ 2 ≤ Kapazität.
- Dualmasse je Bahn: In keinem Lauf über der Kapazität (`orbit dual mass > cap: []`).
- Aufwand: Das Zell-LP braucht 2–3 × CPU und etwa 2 × Zeilen (f10_c1 r.5: 438 gegen 215 s; f10_c2 r.0: 253 gegen 86 s) und bringt nichts.
- Das Fluss-Zertifikat kostet 9–31 s CPU je Knoten, ~25 Zellen × 621 Intervalle.

## 3. Feinere und größere Regionen: Dichte der Dualpackung (NUMERISCH)

`density.py`: Die Zeilen-Duale μ des konvergierten LP bilden eine fraktionale Packung im kanonischen Rahmen. Jede Masse wird gleichmäßig
auf die verschiedenen D4-Bilder verteilt. Nach §1 ist eine Bahn-Kapazität genau dann verletzt, wenn die symmetrisierte Masse in einer
Region > 1 ist.

| Knoten | M | Quadrat 0,70 (Kap. 1) | Quadrat 1,41 (Kap. 4) | Scheibe Ø 1 | Clique Mittenabstand < 1 | Clique echte Überlappung |
|---|---:|---:|---:|---:|---:|---:|
| f10_c1 r.0 | 9,175 | 0,834 | 2,802 | 1,129 | 1,300 | 1,576 |
| f10_c1 r.2.7 | 7,070 | 0,965 | 2,851 | 1,066 | 1,104 | 1,576 |
| f10_c1 r.5.7 | 7,138 | 0,958 | 2,850 | 1,132 | 1,159 | – |
| f10_c2 r.0 | 8,441 | 0,803 | 2,805 | 1,121 | 1,330 | 1,532 |

Befunde aus der Tabelle:
- Kapazitäten aus achsenparallelen Zellen (jede Größe) und aus großen Regionen (Kapazität k) greifen nie.
- Die fraktionale Packung verteilt ihre Zentren wie eine echte Packung: mittlere Dichte etwa 17,2 Massen auf der Zentrumsfläche 13,5.
  Eine Scheibe mit Durchmesser 1 trägt im Mittel etwa 1,0, also knapp an der Grenze.
- Verletzt sind nur runde Regionen und Cliquen, und nur lokal um 7–33 %.

**Regionen-LP mit Cliquen- und Scheiben-Kapazitäten** (`regiontest.py` mit festen Zeilen; `regionsep.py` mit Zeilen-Separation,
K = 16 beste Kandidaten je Intervall, Bonus exakt geprüft, heuristisch):

| Knoten | feste Zeilen: Senkung Scheibe / Hülle | mit Separation: Senkung Hülle (Scheibe) | konservatives Zertifikat am End-w |
|---|---:|---:|---:|
| f10_c1 r.0 | 0,080 / 0,147 | Hülle 0,0001 (7 Runden); Scheibe 0,0165 (8 Runden, letzte durch Zeitbudget gekürzt) | kein Kachel-Zertifikat gerechnet; Sonden: 0 Verletzungen (6 157 int, 5 558 mid) |
| f10_c1 r.2.7 | 0,005 / 0,006 | Hülle 0,0182 (8 Runden, 92 Regionen, davon 2 mit v < 0, Σ Kap·(−v) = 0,21) | Kachel-Zertifikat +0,493 (Kachel 0,08 und 0,04: Randproblem); Sonden: 0 Verletzungen (9 068 int.ring, 7 730 mid) |
| f10_c1 r.5.7 | 0,019 / 0,068 | Hülle 0,0033 (8 Runden, 4 mit v < 0) | Kachel 0,08: +0,411 (Randproblem); Sonden: 0 Verletzungen (8 776 int.ring, 6 732 mid) |
| f10_c2 r.0 | 0,002 / 0,081 | Hülle 0,0005 (8 Runden) | – |

Befund:
- Mit festen Zeilen sinkt M scheinbar um bis zu 0,15. Das nutzt fehlende Zeilen aus: Mit Separation bleiben nur übrig:
  - f10_c2 r.0: 0,0005
  - f10_c1 r.0: 0,0001 mit Hüllen, 0,0165 mit Scheiben
  - r.5.7: 0,003
  - r.2.7: 0,018
- Relativ zum Abstand ist das höchstens ~18 % (r.2.7: +0,099 → +0,081) bzw. ~9 % (r.0: +0,186 → +0,169).
- Die Werte sind heuristisch separiert: K = 16 beste Kandidaten je Intervall, der Bonus wird exakt geprüft. Sie sind durch Zufallssonden gestützt:
  Je Knoten 5 500–9 000 Lagen im Umkreis ±0,01 der 300 billigsten Kandidaten, keine verletzte Zeile. NUMERISCH.
- Sie sind NICHT zertifiziert. Die billigsten Lagen (reine Ladung 0,974 < G = 1,033 bei r.2.7) liegen genau auf Regionsrändern, denn die
  Hüllen-Ecken sind Dual-Stützpunkte. Ein Box-Kachel-Zertifikat (`regioncert.py`, auch adaptiv) kann das nicht auflösen und liefert
  +0,41 bzw. +0,49. Für ein Zertifikat bräuchte man einen Sweep, der Polygon- oder Kreisregionen exakt kennt (neuer numba-Code).
- Aufwand: Das Regionen-LP braucht etwa 2 × Zeilen (r.0 Scheibe: 14 192 statt 6 453) und etwa 1 100 s gegen etwa 70 s für das reine LP
  (warm, gleiche Zeilen).

## 4. Potential für die Baumtiefe (aus den Events, `deltasave.py`)

Frage: Wie viele Knoten (und CPU) hätten sich an allen Split-Knoten gespart, wenn das LP gleichmäßig um δ tiefer läge?
- Maß: Teilbäume unter den obersten Knoten mit 0 ≤ M − need < δ (Knoten und CPU).
- Bis δ = 0,05 exakt, denn Frühsplits liegen bei ≥ +0,05.
- Darüber optimistisch, weil Frühsplit-M den konvergierten Abstand unterschätzen (§0.5).

| Familien | Knoten / CPU | δ = 0,01 | 0,02 | 0,05 | 0,10 | 0,15 | 0,20 | 0,30 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ohne c4 (f10_c0/1/2, f11_c2, f9_c3, f7_c3) | 19 228 / 728 h | 20 % / 18 % | 31 / 29 | 39 / 38 | 76 / 78 | 87 / 91 | 90 / 94 | 99,6 / 99,8 |
| alle 12 | 23 759 / 987 h | 33 / 36 | 43 / 46 | 50 / 53 | 80 / 83 | 89 / 93 | 91 / 95 | 99,6 / 99,7 |

Hinweis zu „alle 12“: Diese Zeile enthält die entarteten c4-Knoten mit M = need (§1 im degen-Bericht). Dort nützt jedes δ > 0 sofort, aber
Kapazitäten brechen die Eckschranke nicht.

**Einschätzung: 90 % verlangen δ ≈ 0,15–0,2 an den oberen Knoten, deren Abstände bei 0,19–0,50 liegen.**
- T/7-Zellen: δ = 0.
- Cliquen-Regionen: δ = 0 an den Wurzeln, ≤ 0,02 an Ringknoten.
- Selbst wenn δ = 0,01–0,02 überall hielte (das tut es nicht), wären es höchstens 20–30 %. VERMUTUNG, gestützt durch §2–§3.

## 5. Bewertung und nächste Schritte

1. **T/7-Zellen verwerfen.**
   - Gültig, aber an flachen Knoten wirkungslos, und sie kosten 2–3 × LP-CPU.
   - Feinere Zellen mit Cliquen-Kapazitäten bringen nur mit runden Regionen etwas, und dann höchstens ~0,02.
   - Größere Regionen mit Kapazität k (Seite < √2 → 4) greifen nie: Masse ≤ 2,85 bei Kapazität 4.
2. **Die Schwäche des LP liegt nicht in der Verteilung der Zentren.** Sie liegt in der Überlappung.
   - Die fraktionale Packung hat eine mittlere „Überlappungslast“ von 3,4–3,5 (Maximum 5,0–5,4): Das ist die Masse der Lagen, die eine Lage schneiden.
     In einer echten Packung ist sie 1.
   - Cliquen paarweise überlappender Lagen (mit Winkel) tragen bis 1,53–1,58. Mit reinem Mittenabstand sind es nur 1,10–1,33.
   - Kapazitäten nach Mittenabstand sehen das nicht. Gegen diese Schwäche helfen nur Nebenbedingungen, die die Orientierung kennen.
     Beispiele: Cliquen im Überlappungsgraphen der Lagen (x, y, θ), oder mehr Punktsites (CG).
   - Die Separation wäre deutlich teurer (Regionen in (x, y, θ), keine Boxen). VERMUTUNG; nicht getestet.
3. Wer Kapazitäten dennoch weiterverfolgt, sollte `regionsep.py` an 10–20 Ringknoten laufen lassen (billig, Minuten), bevor irgendetwas
   zertifiziert wird. Erst bei ≥ 0,02 an vielen Knoten lohnt eine exakte Kachel-Separation.
4. Die Frühsplit-Abstände sind irreführend klein. Für Planungsrechnungen die konvergierten Werte nehmen (Tabelle §2).

## Dateien (s17 `/root/fork/cellcap/`, lokal `F/cellcap/`)

- Module und Werkzeuge:
  - `cellcap.py`: Gitter, Bahnen, Zellminima, Transport-LP.
  - `flowcert.py`: Fluss-Zertifikat bei gegebenem w.
  - `celllp.py`: `CellLP(TiedCappedLP)` mit v-Spalten und `run_cell`.
  - `run_lp.py`: Modi base und cell mit Fluss-Zertifikat und Dualmassen je Bahn.
  - `density.py`: Dichtetest.
  - `overlapdens.py`: Überlappungs-Cliquen.
  - `regiontest.py`: feste Zeilen.
  - `regionsep.py`: mit Separation.
  - `regioncert.py`: konservatives Kachel-Zertifikat.
  - `deltasave.py`: δ-Potential.
- Läufe unter `runs/`:
  - `fc_*`: Fluss an Produktions-w.
  - `base_*`, `cell_*`: mit `result.json`, `w.npy`, `rows.pkl`.
  - `den_*`, `ov_*`, `reg_*`, `rs_*` (`old_rs`: erste Version mit K = 8 und ohne State-Dump).
- Tabellen: `deltasave_all.txt`, `deltasave_nonc4.txt`.


Lokal liegen die Lauf-Zusammenfassungen (ohne pkl/npy) unter `F/cellcap/runs_s17/`. `F/cellcap/code/` ist eine Kopie des Live-Klons,
angelegt für den Mac-Plan vor der Server-Freigabe und dann nicht benutzt. Alle eigenen Prozesse auf s17 sind beendet (01:02).
