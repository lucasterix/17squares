# Stand aller offenen Wurzeln – 05.10.2026, 22:50 MESZ (NUMERISCH, aus den Baumdateien gezählt)

„offen“ = pending + running. „exakt“ = Blatt mit Python- und JS-Prüfbericht PASS. Die Elternlücke ist M − need des
Elternknotens, also wie weit der Elternknoten von der Ausschlussgrenze entfernt war.

| Wurzel | Rechner | Knoten | zu | geteilt | offen | Blätter exakt | offene Knoten: Ast (Anzahl, Elternlücke) | letzte 6 h |
|---|---|---:|---:|---:|---:|---|---|---|
| f9_c3 r.1 | Mac, 5 Plätze | 88 | 54 | 25 | **9** | 38/54 | r.1.5.3.2 (9; −0,003 … +0,003) | 14 zu, 5 Teilungen → offen +2 |
| f9_c3 r.2 | s17, 12 Plätze | 94 | 47 | 25 | **22** | 44/47 | r.2.5.3.0 (16; −0,019 … +0,012), r.2.5.3.1 (6; +0,003) | 8 zu, 7 Teilungen → +11 |
| f10_c3 r.0 | Mac, 3 Plätze | 40 | 11 | 12 | **17** | 11/11 | r.0.4.3.x (14; +0,002 … +0,021), r.0.3 (1; +0,025), r.0.5.x.0 (2) | 0 zu, 1 Teilung → +4 |
| f9_c4 r.0 | s17, 5 Plätze + physische Läufe | 804 | 460 | 280 | **64** | 267/460 (außerhalb r.0.5.3.0: 18/24) | r.0.5.3.0 (31; genau 0 = entartet), r.0.5.3.1 (17; +0,014 … +0,058), r.0.6.2.x (11; +0,002 … +0,011), r.0.5.3.2 (5; +0,039) | 151 zu, 76 Teilungen → **−19** |
| f10_c3 r.1 | s17, pausiert seit 16:55 | 120 | 22 | 32 | **66** | 21/22 | r.1.5.2.x (45; −0,000 … +0,047, davon r.1.5.2.5 mit 4 entartet), r.1.4.3.x (20; +0,015 … +0,063), r.1.3.4 (1) | pausiert |
| f10_c3 r.2 | s17, pausiert seit 14:10 | 126 | 24 | 32 | **70** | 23/24 | r.2.3.4.x (24; +0,002 … +0,020), r.2.5.2.x (28; +0,008 … +0,058), r.2.4.3.x (18; +0,019 … +0,076) | pausiert |

Summe offen: **248 Knoten**.

## f9_c4 r.0 im Ganzen

r.0.5.3.0 ist ein Ast der Wurzel f9_c4 r.0, aber der größte: 727 der 804 Knoten, 436 der 460 Blätter und 31 der 64 offenen
Knoten liegen darin.

**Entarteter Ast r.0.5.3.0:**
- Alle offenen Knoten dort stehen genau bei M = need.
- Ein physisches Blatt am Kopf oder an den sechs Kindern der Kopfteilung schließt den ganzen Ast auf einmal.
- Einzelheiten stehen in README §2. Kind .2 ist physisch zu und wird exakt gebaut, .5 ist gebunden zu, .0 war schon zu.
  Offen sind .1, .3 und .4, die Läufe dazu laufen.
- Die 187 noch nicht exakt geprüften Blätter in diesem Ast entfallen, sobald die physischen Blätter eingetragen sind.
- **Nachtrag 06.10., 02:11:** Der Ast r.0.5.3.0 ist vollständig EXAKT geschlossen (.0/.5 gebunden, .1–.4 physisch).
  Der f9_c4-Baum hat danach 102 Knoten; alle 35 Blätter sind exakt, 41 Knoten sind offen, und zwar nur in r.0.5.3.1,
  r.0.5.3.2 und r.0.6.2.
- Nachtrag 23:15: Die beiden Kopf-Zertifikate sind EXAKT (Python + JS). Kind .1 ist in zwei von drei Fällen aus
  ((2,1,1,1) 3,98893, (2,2,1,0) 3,76021). Kind .2 hat für alle drei Fälle Python PASS; JS läuft.

**Übrige 33 offene f9_c4-Knoten** (r.0.5.3.1, r.0.5.3.2, r.0.6.2):
- Sie sind nicht entartet, mit Lücken von +0,002 bis +0,058.
- Der Treiber rechnet sie gewöhnlich weiter: Runden, Teilungen, NEAR_FLAT; `--skip r.0.5.3.0`.
- 6 Blätter außerhalb des entarteten Astes warten noch auf die exakte Prüfung; die Prüfschleife ist aus Kapazitätsgründen
  angehalten.

## Einordnung

- Keine der sechs Wurzeln ist kurz vor dem Abschluss.
- In den letzten 6 h nahm nur f9_c4 netto ab (−19). f9_c3 r.1 blieb ungefähr gleich (+2); f9_c3 r.2 (+11) und f10_c3 r.0
  (+4) wuchsen.
- **Engpass 1 – Rechenzeit:** s17 hat Last 32 auf 16 Threads, der Mac ist mit ≤ 8 Rechenprozessen voll.
- **Engpass 2 – Knoten in der toten Zone:** Bei Lücken um ±0,003 (f9_c3 r.1/r.2) laufen die Runden lange, ohne zu schließen.
- **Endspiel:** Kein Teil braucht nach heutigem Stand das Endspiel. Die e3-Zensus-Konfigurationen liegen alle deutlich über
  T, und der einzige Burns-Schatten (f10_c3 r.2.4.3.5.0, L − T = 0,028) ist laut 02.10. per LP ausschließbar.
