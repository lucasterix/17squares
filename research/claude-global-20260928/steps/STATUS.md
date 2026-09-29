# Status der Schritte 1 und 2 (laufend aktualisiert)

Die Definitionen stehen in `FRAMEWORK.md`. Alle „exakt“-Angaben sind Autor-Prüfungen mit exakter Arithmetik; das unabhängige Review steht aus.

## Schritt 1: f ≥ 12 (Rahmenzahl bei D = 4/5, Seite T)

| Teil | Methode | Zertifikat | Überschuss | Status |
|---|---|---|---:|---|
| 4 besetzte Ecken (f = 12; f ≥ 13 ist nach Lemma A unmöglich) | gebunden, Klassen Innen/Ecke/Seite, 3×2486 Intervalle | `step1/certificates/iv_f12_c4_cert.json` | 428571376 | exakt PASS, JS-Nachrechnung identisch |
| 3 besetzte Ecken (alle f ≥ 12, per Monotonie Γ_Seite ≥ Γ_Innen) | gebunden | `iv_f12_c3_cert.json` | 50781151 | exakt PASS, JS-Nachrechnung identisch |
| alle 15 Muster mit f = 13, alle 7 mit f = 14, alle 2 mit f = 15, das eine mit f = 16 sowie 3 Muster mit f = 12 | ungebundenes Muster (Ecken BL, BR; Seiten B, R, T, L = 2, 3, 2, 3), exakte Minima der 9 Standardklassen | `u12_BLBR_2323_ucert.json`, `…_pool.json` | ≥ 105939878 | exakt PASS |
| f = 12, keine Ecke: (B,R,T,L) = (0,4,4,4), (1,3,4,4), (1,4,3,4), (2,2,4,4) | ungebunden, gedeckeltes LP; Pools | `u12_none_0444/1344/1434/2244_ucert.json` + Pools | 4266980610 / 4481420339 / 4483083992 / 1861340923 | exakt PASS; alle 9 Pool-Minima per JS identisch (`js_pool_*_out.json`) |
| f = 12, weitere: keine Ecke (2,3,3,4), (2,3,4,3), (2,4,2,4); eine Ecke BL (2,3,4,2) | ungebunden, gedeckeltes LP mit Warmstart | `u12_none_2334/2343/2424`, `u12_BL_2342` | 133717539 / 172199601 / 57513377 / 192394706 | exakt PASS; Pool-Minima per JS identisch (2334, 2343, 2424) |
| f = 12, eine Ecke BL: (B,R,T,L) = (3,2,3,3), (2,4,2,3); zwei Ecken BL, BR: (2,2,4,2) | ungebunden, gedeckeltes LP mit Warmstart | `u12_BL_3233`, `u12_BL_2423`, `u12_BLBR_2242` | 251497180 / 257777932 / 284090355 | exakt PASS; Pool-Minima per JS identisch (3233), JS für 2423 und 2242 läuft |
| f = 12: BL (2,3,3,3); BL,TR (2,3,2,3) | ungebunden, gedeckeltes LP (Stall führt jetzt zum feineren Stride) | `u12_BL_2333`, `u12_BLTR_2323` | 359222820 / 361430235 | exakt PASS |
| Stand gesamt | unabhängige Abdeckungsprüfung `verify_coverage.py` (D4 über Koordinaten), `step1/coverage_12_16.txt` | – | – | **Schritt 1 abgeschlossen: 57 von 57** Mustern mit f ≥ 12 ausgeschlossen, exakt und per JS nachgerechnet (Autorprüfung; Review der Solo-Seite ohne fatalen Befund) |
| (3,3,3,3) ohne Ecke | gebundener B&B über das Profil (5 Innen, 0 Ecken, 12 Seiten), Eckzonen-Wurzelfälle | `step1/tbnb_3333/` (root, events, lib, report, Prüfausgaben) | min. 793096 | Baum vollständig (50 Blätter, 0 offen); alle 50 Blätter exakt PASS; Baum-Replay mit Fallregel und Lemma exakt; **JS 50/50 identisch** (Status, Überschuss, alle Klassenminima) |

Atlas-Abgleich (194 Becken bis L ≈ 4,75, auf Seite T skaliert): Kein bekanntes Becken hat das Muster (3,3,3,3). Die engen Wurzel-LPs sind also eine Schwäche der Relaxation, kein fast realisierbares Muster. Muster bekannter Becken mit L < 4,75: E1 (4 Ecken; 1,2,2,2) bei 4,67553; (4 Ecken; 1,1,2,2) bei 4,69455; (3 Ecken; 2,2,3,2), (4 Ecken; 2,2,2,2) und (3 Ecken; 1,2,3,2) bei 4,70711; (BL,BR; 2,3,2,3) und (BL,TR; 2,3,2,3) bei 4,72858; (3 Ecken; 2,1,3,2) bei 4,74615. Alle haben f ≥ 10.

## Schritt 2

- **f ≤ 4: erledigt.**
  - Zertifikat: gebunden, Klassen Innen (13) und Rahmen (4), je 2486 feine Intervalle (`step2/certificates/iv_fa4_cert.json`).
  - Γ_Innen = 999999791 und Γ_Rahmen = 822349355 bei M = 16120521052; Überschuss 168873651 (≈ 0,169).
  - Exakt PASS; die JS-Nachrechnung (`iv_fa4_js_out.json`) liefert identische Minima und denselben Überschuss.
  - Monotonie: Wegen Γ_Innen ≥ Γ_Rahmen sind damit auch alle f < 4 ausgeschlossen.
- **f = 5 … 10:** Aggregate reichen nicht:

  | f | 5 | 6 | 7 | 8 | 9 | 10 |
  |---|---:|---:|---:|---:|---:|---:|
  | Marge | −0,002 | +0,155 | +0,289 | +0,379 | +0,432 | +0,47 |

  Weiter geht es mit Ecken-Splits und ungebundenen Mustern.
- **f = 5:** Die Ecken-Aufteilung des gebundenen Profils trägt. c = 0, 1, 2, 3 sind exakt PASS (feine Intervalle, Überschüsse 147830423 / … / 17597300), c = 0 zusätzlich per JS identisch. c = 4: Gitter −0,145, der feine Lauf läuft.
- **f = 6:** Die gebundene Ecken-Aufteilung ohne weitere Teilung trägt nur für c = 0 (Gitter −0,018); für c = 1 … 4 bleibt eine positive Marge (+0,084, +0,140, +0,152, +0,074).
- **Befund (28.09.):** Einzel-LPs scheitern systematisch dort, wo Seitenquadrate an leere Ecken rücken. Beispiele: (3,3,3,3) mit f = 12; alle lokal gerechneten f=10-Muster ohne Ecke mit LP-Wert ≥ 7 = Bedarf. Details in `ANALYSE_3333.md`.
- **Neues Werkzeug: gebundener Klassen-B&B** (`tbnb.py`, Zertifizierung `tbnb_certify.py`).
  - Er rechnet mit dem vollen Orbitsystem.
  - Die Wurzel sind die Fälle nach dem Eckzonen-Lemma, danach folgen Innenring/Kern-, x/y- und Winkelteilungen.
  - Ein Lauf deckt eine ganze Profilfamilie (f, c) ab, also alle Muster mit Rahmenzahl f und c Ecken.
  - Erster Blattnachweis: (3,3,3,3), Fall „keine Eckzonen-Quadrate“, exakt PASS mit Überschuss 74706669; die JS-Nachrechnung läuft.
  - Gitter-Tests für f = 6 mit 4 Ecken über die Anzahl a der Kernquadrate: a = 0 ergibt −0,637, a = 1 ergibt −0,213, a = 2 ergibt +0,023. Der Fall a = 2 wird weiter geteilt.
- **Lokales Zertifikat u10_none_0334** (f = 10, keine Ecke, B,R,T,L = 0,3,3,4): Es entstand lokal im gezielten Nachlauf nach `local/CLOUD_DECISION.md` und wurde von `local-results` übernommen.
  - In der Cloud wurde der exakte Pool neu gerechnet. Alle 9 Minima, das Budget und der Zertifikats-Hash stimmen mit der lokalen Rechnung überein.
  - Eigenes Muster: PASS mit Überschuss 24909646, relativ etwa 2·10⁻⁴, also knapp.
  - Die JS-Nachrechnung (`verify_untied.js`) liefert dieselben 9 Minima und dasselbe Budget. Das Feld „status“ der JS-Ausgabe bezieht sich im Poolmodus auf ein Hilfsprofil und ist ohne Bedeutung.
  - Stand f = 10: 12 von 76 Mustern abgedeckt. f = 5 … 11 insgesamt: 91 von 540 (f = 5 vollständig).
- **Arbeitsteilung mit dem lokalen Rechner:** siehe `local/CLOUD_DECISION.md`.
  - Lokal laufen f = 10 und f = 8 mit mindestens einer Ecke als ungebundene Einzel-LPs.
  - Die Cloud übernimmt alle Profile ohne Ecke sowie f = 6, 7, 9 und 11 als gebundene B&B-Familien.
- **Gruppen-LP** (`group_lp.py`, `run_group_cert.py`): gebaut, beim Test mit f = 6 und 4 Ecken aber ohne Ausschluss (z stieg auf +0,12). Das Werkzeug bleibt für harte Einzelfälle bei f = 10 und 11.
- **f = 11 ohne das E1-Muster (50 Muster):** 15 Muster sind bereits durch die Pools der f=12-Zertifikate ausgeschlossen (exakt). Die übrigen laufen danach (`cover_driver4.py`).
- **Nebenbefund:** Die Pools schließen außerdem 11 Muster mit f=10, 7 mit f=9 und 3 mit f=8 aus.
- **E1-Muster:** Die ungebundene LP ergibt 6,068 bei Bedarf 6. Die Relaxation ist damit sehr eng (Schlupf 0,068), auch mit feinen Intervallen. Die Aufteilung nach dem Vorzeichen der Innenneigungen verbessert nichts (+0,067). Die Verfeinerung (B&B über Klassen) wird vorbereitet.
