> **Hinweis des Solo-Leads (30.09., ≈ 00:50):** Diese Notiz beantwortet die offene Frage in eurem HANDOVER.md („Vor dem Start von 2c an Burns messen: Winkel adaptiv eingrenzen oder LP-Ausschluss?“). Die Antwort lautet: keins von beiden. Stattdessen der **g10-Knotentest** als neuer Blatttyp.
> - **Nachtrag:** Auf allen 137 gespeicherten Varianten der 18 Stufe-1-Niveaus schließt der g10-Knotentest (zentrierte Knotenbox) **130/130 Nicht-E1-Varianten** in im Mittel 2,3 CPU-s. Die 7 E1-Varianten bleiben korrekt offen und gehen an SEMI-E1 (`phaseA/handover_semi/`). Daten: `b2/g10_allvar.jsonl`.
> - **Dateien:** Notiz, RESULT.md und g10-Quellcode (`b2/g10src/`, Kopie der Maschine aus unserem Strang g10); der unabhängige Prüfer liegt in `b2/g10check/` (`check_chain.py`), die Skripte zu Knotenbox, Enthaltensein und Prüfung in `b2/scripts/`, Beispielzertifikate in `b2/certs_examples/`.
> - Pfade in den Skripten zeigen auf unseren lokalen Arbeitsbereich und sind anzupassen.

# B2 für die Cloud: Schritt 2c an den Konkurrenzbecken (Stand 29./30.09.2026, b2-crossover)

**Kurzfassung.** Der Ladungs-B&B (`bnb2.py`) kann die Umgebungen der Atlasbecken nicht selbst schließen. Die offenen
Typsätze (Fenster 0,05°) sind per Lokalisierung unerreichbar. Was funktioniert: der **geometrische g10-Kettentest** (Paar-SAT +
Wände + Zielschnitt L ≤ U_hi, exakte Zertifikate) direkt auf dem Restknoten. Er schließt die ±0,05/±1°-Umgebung jedes
Nicht-E1-Beckens mit **einer** Kette in 1–10 CPU-s. E1 selbst (und L3) gehen an SEMI-E1 (a3a).

## 1. Statisch (bnb2.evaluate unverändert, 17 Klassen n = 1, Seite T) — FLOAT, Ausschlüsse exakt nachgerechnet
- Für n = 1-Knoten gilt stets M ≤ need (triviale Lösung). M − need = 0 heißt: **keine** Gewichte schließen aus.
- **Burns** (Hauptvariante C181 und die 4 fast entarteten Varianten), **L3, M2, Cantrell, X000, B012**: M − need = 0 schon bei
  (±0,002; ±0,02°), Burns auch bei (±0,0005; ±0,01°) und mit allen 27 904 Merkmalen (KEEP leer).
  Wegen Monotonie wird **keine** Box, die das Becken enthält, per Ladung ausgeschlossen.
- **S007, 4.683014, 4.683018, 4.683507, 4.685293** (L − U ≥ 0,006, starr): ausgeschlossen nur bei p = 0,002
  (a bis 1°; 4.683014 auch (0,005; 0,05°)), nie bei p ≥ 0,01. Halbverschobene Boxen: 7/10.
- Exakt (bnb_certify + verify_untied.js, identische ganzzahlige Überschüsse): 8/8 PASS; 16/16 Negativkontrollen FAIL.
- E1-Kontrollen: 8/8 nicht ausgeschlossen. Zeit je LP: 25–35 s (kleine Boxen) bis 106 s (±0,05/±1°).

## 2. Dynamisch (bnb2, NPAR 1, Wurzel ±0,05/±1°, res_pos 0,02, res_deg 0,05)
| Lauf | LP-Knoten | CPU-s | Tiefe | Schnitte (Reduktion) | echte Teilungen | auf dem Pfad ausgeschlossen |
|---|---|---|---|---|---|---|
| Burns | 14 | 2210 | 44 | 34 | 11 (Vorzeichen) | 0 |
| M2 / Cantrell / 4.683014 | 4 / 5 / 4 | je ≈ 565 | 24 / 29 / 32 | 23 / 27 / 31 | 2 / 3 / 2 | 0 |
| 4.683014 fein (±0,01/±0,1°, res_pos 0,004) | 20 | 1247 | 19 | 0 | 20 | 0 |

- Die Reduktionsschnitte sind billig: alle abgeschnittenen Stücke schließen ohne LP (Burns: 19 Bibliothek + 15 leer).
- Jede echte Teilung erzeugt aber **zwei** nicht ausschließbare Kinder (beide enthalten das Becken; Vorzeichenteilungen bei
  θ = 0 sind nutzlos). Bis (0,02; 0,05°) fehlen ≳ 120 echte Teilungen, also ≥ 2^120 Blätter. **Kein Lauf schließt.**
- Der Burns-Teilbaum ist trotzdem exakt nachgespielt (bnb_certify: PASS, 46 Blätter, 34 exakt, 12 Rest).
  Die 12 Restblätter liegen exakt in der g10-Box der Wurzel, siehe 3.

## 3. g10-Kettentest (Kopie der g10-Maschine; Prüfer check_chain.py, exakte Enthaltenseinsprüfung arb + mpmath.iv)
- Knotenbox bei Seite T, zurückskaliert für L ∈ [4,66001; T] (Kleddamag, EXTERN), in eine g10-Box eingeschlossen.
  Danach `chain_certify` mit Ziel U_hi.
- Ergebnis (±0,05; ±1°) zentriert: **15/15 Nicht-E1-Vertreter geschlossen**: Burns + 4 Varianten, L3, M2, Cantrell, S007,
  X000, B012, 4.683014/018/507, 4.685293. E1: 0/6 Größen (muss so sein).
- Halbverschoben (±0,05; ±1°): 7/15 (nur die fernen Niveaus). (±0,05; ±2°): 7/15. (±0,1; ±1°): 7/15. (±0,1; ±2°): 0/15.
- Exakt: 37/37 Knotenzertifikate vom unabhängigen Prüfer angenommen, Enthaltensein 37/37 in beiden Pfaden.
  Negativkontrollen: Ziel T + 0,01 37/37 abgelehnt, L_min = 4,6198 37/37, vergrößerter Knoten 36/36.
  Dazu 80/80 Manipulationstests an festen Zertifikaten.
- Freie Rattler (±0,1; ±10°): Burns, M2, Cantrell, X000, B012 geschlossen. Burns mit beliebigem Rattlerwinkel:
  2 Stücke (84° + 6°), beide geprüft.
- E1-Nachbarzellen (ein Kernquadrat um 0,03–0,05 bzw. 3° verschoben): 7/8 geschlossen, 7/7 vom Prüfer angenommen.

## 4. Empfehlung für 2c
- **Reihenfolge je Knoten:**
  1. leer / Lemma C;
  2. sind alle Klassen n = 1 und die Breiten ≤ (0,1; 2°), dann
     - a3a `check_semi_handover.py --search` (E1/L3, exakt, ms);
     - sonst **g10-Knotentest** (1–10 s; Zertifikat + `g10_contain_exact.py` + `check_chain.py` als neuer Blatttyp);
  3. erst danach Bibliothek und gedeckeltes LP.
  Begründung: Knoten, die ein Becken enthalten, schließt das LP nie (100–186 s verschenkt).
- **res_pos = 0,05, res_deg = 1°** (volle Breiten) im Beckenbereich. Jede Restbox dieser Größe, die einen Vertreter enthält,
  liegt in der geschlossenen zentrierten Box. Nahe E1: res_pos = 0,02, res_deg = 1° für die 13 Kernquadrate;
  2, 4, 9 und 13 nicht lokalisieren.
- **Nicht** weiter als res teilen; **keine Vorzeichenteilung** bei Klassen mit k0 = 0 (θ = 0 in beiden Hälften).
- **Neue offene Typen für B012, X000, 4.683014, 4.683018, 4.683507, 4.685293 sind für 2c nicht nötig.**
  Nötig ist der g10-Blatttyp in `bnb_certify`.

**Offen:** globale Kosten von der E1-Musterwurzel bis zu den Einzelklassen-Knoten; Knotentest an echten 2c-Restknoten;
Rattlerwinkel > 85° (Prüfergrenze 3/2 rad).
