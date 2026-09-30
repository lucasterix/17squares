# SEMI-Burns: Übergabe (Handover) und Schließungsstand der Burns-Äste — Notiz für die Cloud-Session

Stand: 30. Sep 2026, sb3-handover (Solo-Programm, Teil 3 von SEMI-Burns). Verzeichnis:
`/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb3-handover`.
Statusmarken wie im Programm: BEWIESEN, VERIFIZIERT-EXAKT, FLOAT, VERMUTUNG, WIDERLEGT, OFFEN.
Kein ALERT: nirgends eine Konfiguration unter U gefunden oder berechnet.

## 0. Kurzfassung

- **Neue Blatttypen** (beide exakt, mit unabhängigem Prüfer und Patch für den Zertifizierer):
  - `excluded_semiburns` — ungebundene Knoten (bnb2, Schritt 2c). Zeuge: Überdeckung von [L_min, T] durch
    L-Stücke, je (g ∈ D4, τ ∈ [0,1], Lage X, Beschriftung π der 8 Pocket-Quadrate). Pfad A (Erzeuger,
    Fractions + arb) und Pfad B (`sbh_check.py`, Fractions-Halbebenen + mpmath.iv, eigene D4-Implementierung,
    Referenzwinkel über die Halbwinkelformel) prüfen denselben Zeugen.
  - `excluded_semiburns_tied` — gebundene Knoten (tbnb, Schritte 2a/2b). d1-Bauplan (D4-Bildüberdeckung,
    WLOG-Anker, n2-Nogoods mit exakten Beweisen), jeder Überlebende durch einen ungebundenen SEMI-Burns-Zeugen
    geschlossen (oder kern-zuerst: partielle Überlebende nur auf den Pocket-Klassen). Prüfer `check_tsb.py`
    (= check_tg10 v1.1 + SEMI-Schluss über Pfad B + partielle Überlebende).
- **Burns-Randgeschwister (447 offen: f10_c4 r.0.4 214, f11_c3 r.1 115, f11_c3 r.2 118):**
  - direkt geschlossen: **0/447** (363 strukturell unmöglich: weniger als 8 Quadrate mit Winkelbreite ≤ 8°;
    84 exakt versucht: 36 Überlauf > 500 Überlebende, 48 FAIL);
  - nach reinen Positionsschnitten: **0/279** (195 strukturell, 84 exakt versucht; die Winkel der
    Pocket-Quadrate sind in den Geschwistern ungeteilt, meist [0°, 45°]; die Karte verlangt 1–2°);
  - nach Positions- UND Winkelschnitten auf das Mitglieds-Fenster (alle 17 Quadrate ±0,01 und ±12 t-Zellen
    ≈ ±0,23°; 58–83 gebundene Schnitte): **223 Fenster-Kinder exakt geschlossen** (Geschwister mit
    Zensus-Mitglied/Führung: 279; davon Mitglied in der Karte: 232), 228/228 Zertifikate (inkl. 5 der
    von e3 geschlossenen) von `check_tsb.py` mit Exit 0 akzeptiert;
  - der Rest: alle 447 Geschwister bleiben als Knoten offen (die Komplement-Kinder der Schnitte sind nicht
    SEMI-Gebiet); 168 Geschwister haben kein Familienmitglied unter T+0,03 (e3-Zensus) und sind reine
    LP/g10-Arbeit.
- **Hauptbefund für die Integration (VERIFIZIERT-EXAKT pro Knoten, Statistik aus Stichproben):** Der
  ungebundene Blatttyp braucht nur das Pocket lokalisiert (±0,02–0,03, ±0,5–1°, freie Quadrate beliebig).
  Der reine gebundene SEMI-Blatttyp braucht ALLE 17 Quadrate auf ±0,01/±0,23°, weil sonst falsche
  D4-Bildzuordnungen die n2-Paar-Nogoods überleben (Bild-Mehrdeutigkeit der gebundenen Semantik); mit
  g10-Rückfall schließen die Mitglieds-Kinder bis ±0,05/±2° (ab ±0,03 trägt dort fast nur noch g10).
- **Ehrliches Fazit:** SEMI-Burns ist ein billiger, exakter und integrierter Blatttyp für die Familienkerne; die
  Burns-Äste schließt er nicht auf einen Schlag. Der Aufwand liegt in den Komplementen der Schnitte (LP/Nogoods)
  und in Rand-Beinahe-Packungen außerhalb der zertifizierten Karte (Abschnitte 3, 6).

## 1. Der Satz (Übergabe, ungebunden)

**Satz U (SEMI-Burns-Übergabe für ungebundene Knoten).** Status: BEWIESEN modulo VERIFIZIERT-EXAKT und EXTERN.

Sei N ein ungebundener Knoten (17 Klassen mit n = 1; Klasse k: abgeschlossene Zentrumsbox [x0,x1]×[y0,y1] bei
Seite T = 4675530093604551/10^15 (gestreckte Koordinaten), tan(θ/2) ∈ [k0/6000, min(k1/6000, THI)], THI =
20711/50000, Vorzeichen aus `signs`, θ modulo π/2). Gegeben sei ein Zeuge: L-Stücke [L_a, L_b], die [L_min, T]
lückenlos und überlappungsfrei überdecken, und je Stück (g, τ, X, π) mit

- (P) für jedes Pocket-Label q ∈ K = (3,14,11,10,16,13,9,4) und jede der 8 Ecken (x ∈ {x0,x1}, y ∈ {y0,y1},
  L ∈ {L_a, L_b}) der g-Bildbox der Klasse π(q) erfüllt z' = ξ·L/T + τ(T − L) die Zeilen der Karte C_X
  (sb2-cert Def. 1, an der Ecke (0,0) verankert: 14 längs u, 4 längs v, 16 längs x mit Gleitintervallen
  ±r_p; die übrigen Pocket-Quadrate in [−r_p, r_p]²);
- (A) für Rahmen-Labels q ∈ {3,16,13,9} liegt das Bildwinkelintervall in θ_q^R + [−r_a, r_a] + mπ/2; für
  Block-Labels q ∈ {14,11,10,4} mit Abweichungsintervallen [a_q, b_q] (θ − θ_q^R − m_q π/2) gilt
  b_q − a_q' ≤ 2r_a (q ≠ q'), b_q ≤ β1 + r_a, a_q ≥ β0 − r_a (I_β = [β0, β1] der Lage X).

Dann enthält N keine Packung von 17 Einheitsquadraten mit Seite L ∈ [L_min, T].

*Beweis.*
1. *Transfer (BEWIESEN).* Für eine Packung P mit Seite L ∈ [L_a, L_b] sind ξ = z·T/L die gestreckten Zentren.
   D4 vertauscht mit der Streckung um den Ursprung (g_T(ξ) = (T/L)·g_L(z)). Also sind
   z' = g_T(ξ)·L/T + τ(T−L) die Zentren von g_L(P) + τ(T−L)(1,1); wegen g_L(P) ⊂ [0,L]² und τ ∈ [0,1] ist das
   eine Packung in [0,T]². Die Winkel sind die Bildwinkel (Drehungen erhalten θ mod 90°, Spiegelungen negieren).
2. *Ecken genügen (BEWIESEN).* Die Kartenzeilen sind affin in z', z' ist bilinear in (ξ, L); die Extremwerte
   einer bilinearen Funktion auf einem Quader liegen in den Ecken.
3. *β pro Packung (BEWIESEN).* Für feste Abweichungen d_q existiert β ∈ I_β mit |d_q − β| ≤ r_a (alle
   Blockquadrate) genau dann, wenn max d − r_a ≤ min d + r_a, max d − r_a ≤ β1, min d + r_a ≥ β0. Über dem
   Knoten sind das genau die paarweisen Bedingungen aus (A).
4. Also liegt die Pocket-Unterpackung von g_L(P) + τ(T−L)(1,1) in C_X. Nach **sb2-cert Satz 2 (SEMI-Burns,
   Pocket-Form; BEWIESEN mod VERIFIZIERT-EXAKT)** folgt T > L* = 4675540093604551/10^15 — Widerspruch zu T < L*.

**EXTERN / Eingaben.**
- sb2-cert Satz 2 (Lagen A, B, C, E, F; `data/spec_v{3,5,6,8,9}.json`, SHA-256 gepinnt) mit seinen Eingaben:
  g10 Theorem CHAIN (g10-local-tables, BEWIESEN), `check_chain.py` 747/747, `check_cover.py` Exit 0.
  Lage „EF“ = Vereinigung von E und F (identisch bis auf die aneinanderstoßenden I_β): C_E ∪ C_F =
  C(0,06; 1 DEG; [−3, −0,25] DEG; Familien-Gleitintervalle) — BEWIESEN (Definition).
- Referenz F2 (`burns_F2_exact.json`, SHA-256 c84301ab…, VERIFIZIERT-EXAKT durch le4 und sb1).
- Kleddamag: keine Packung mit L ≤ 466001/100000 (EXTERN; exakt nachgespielt von Cloud und Astra).
  Gebraucht nur, damit die L-Stücke bei L_min beginnen dürfen.
- Knotensemantik FRAMEWORK §0/§5 (Streckung, Klassen-Anspruch).

**Satz G (gebunden).** Status: BEWIESEN modulo VERIFIZIERT-EXAKT und EXTERN (wie Satz U, dazu n2
`check_proof.py`). Ein gebundener tbnb-Knoten (jedes Quadrat der Klasse k hat IRGENDEIN D4-Bild im Stück P_k)
enthält keine Packung mit L ∈ [L_min, T], wenn (1) die Bildliste jeder Klasse ihre 8 Bilder überdeckt,
(2) der Anker WLOG Bild 0 hat (erstes Slot seiner Klasse; Indizes innerhalb einer Klasse nicht fallend),
(3) jede Zuordnung ohne Nogood als Überlebender gelistet ist und (4) jeder Überlebende einen Zeugen nach Satz U
für seinen ungebundenen Knoten trägt — oder (kern-zuerst) jede Zuordnung der Kern-Slots (≥ 8 Quadrate, alle
Pocket-Kandidaten), die nicht durch Nogoods stirbt, einen Zeugen für den Kernknoten allein trägt
(Unterpackungs-Lemma; Satz 2 gilt für n ≥ 8). Da L ≤ U_hi < T, ist damit auch „keine Packung mit L ≤ U_hi“
gezeigt (Format-Ziel wie d1).

## 2. Übergaberegel (was die Cloud einbauen soll)

**Ungebunden (bnb2, 2c) — `excluded_semiburns`.**
- Reihenfolge (B2-Ordnung erweitert): leer/Lemma C → SEMI-E1 → **SEMI-Burns** → g10 → Bibliothek/LP.
- Gate (billig): mindestens 8 Klassen mit Positionsbreite ≤ 0,12 und Winkelbreite ≤ 8° (`C3_SB_MAXPOS`,
  `C3_SB_MAXDEG`). Suche: 10–30 ms bei PASS, ≤ 0,5 s bei FAIL (Float-Vorfilter, jede Entscheidung exakt).
- Zertifikat `cert/ext/sb_<fname(id)>.json`; Bindung per Inhalt (sha256 der kanonischen Klassenliste des
  NACHGESPIELTEN Knotens), Asserts 17 Klassen, n = 1, x0, y0 ≥ 0; Prüfung: Pfad A (`sbh_core.py --verify`)
  UND Pfad B (`sbh_check.py`), beide als Unterprozess im flint-Python.
- Patch: `deliver/leaf_ext_semiburns.patch` gegen c3-adapter `leaf_ext.py` (Status, Hook, Post-hoc-Art
  `--kinds semi,semiburns,g10`), Modul `code/sbh_ext.py` (reines Python). Umgebung: `SB3_HOME`
  (= `code/`), `SB3_CHECK_PY` (Python mit python-flint ≥ 0.9, mpmath), `C3_SEMIBURNS=1` (Standard).

**Gebunden (tbnb, 2a/2b) — `excluded_semiburns_tied`.**
- Gate: alle Klassen ≤ 0,04 breit und ≤ 1° (`TSB_MAXPOS`, `TSB_MAXDEG`); Erzeuger `code/tsb_cli.py`
  (Unterprozess), Prüfer `code/check_tsb.py`, Glue `code/tsb_ext.py`.
- Patch: `deliver/tbnb_certify_ext_semiburns.patch` (auf chainfix v2 + d1-Patch) bzw.
  `deliver/tbnb_certify_ext_semiburns_combined.patch` (direkt gegen `sbx_fix2/tbnb_certify.py`).
  Umgebung: `TSB_HOME`, `TSB_CHECK_PY`, `TSB_TIMEOUT`.
- Anker, Skalentransfer, D4 und Beschriftung exakt wie a3a (Bildkonvention check_geo2/tg10: g = r + 4f,
  r Vierteldrehungen (x,y) → (T−y, x), dann Diagonalspiegelung).

**Gemessene Lokalisierungsanforderung (exakte Urteile pro Knoten).**

| Knotentyp | Fenster | geschlossen |
|---|---|---|
| ungebunden, Familie sb1 (L−T < 0,01), alle Quadrate ±0,01 / ±12 Zellen | | 205/207 |
| ungebunden, Rand-Mitglieder (279), ±0,01 / ±12 | | 208 |
| ungebunden, ±0,02 / ±25 (≈ ±0,5°) | | 168 |
| ungebunden, ±0,03 / ±50 (≈ ±1°) | | 106 |
| gebunden, Mitglieds-Fenster aller 17 Quadrate ±0,01 / ±12 | | 223 |
| gebunden, ±0,02 / ±25 | | 56 |
| gebunden, ±0,03 / ±50 | | 14 |
| gebunden, nur Positionen (±0,02, Winkel ungeteilt) | | 0 |

(Zeilen „Rand-Mitglieder“: von 279 Mitgliedern/Führungen der 447 offenen Geschwister; Pfad A = Pfad B in
jedem Fall.)

**Gebunden mit g10-Rückfall (SEMI zuerst, dann g10-Stückbäume; `code/e3sb.py`, `code/combined_ladder.py`).**
Die zusätzlichen Bild-Überlebenden der breiteren Fenster schließt g10: die 8 f10_c4-Kinder bei ±0,02/±25, an
denen reines SEMI scheiterte, schließen alle (0,6–2,9 CPU-s je Kind; `check_tsb.py` 8/8 Exit 0, 14 g10-Ketten).
Stichprobe 13 f11_c3-Mitglieder: 13/13 schließen bei ±0,02/±25, ±0,03/±50, ±0,05/±50 und ±0,05/±100 Zellen
(≈ ±2°); SEMI-Überlebende nur bei den kleinen Fenstern, bei den großen trägt g10 allein (6–24 Überlebende);
Zertifikate des größten Fensters 13/13 `check_tsb.py` Exit 0 (180 g10-Ketten). Weitere 40 Mitglieder/Führungen
nur beim größten Fenster (±0,05/±100 Zellen; `code/combined_big.py`): 38/40 geschlossen (f10_c4 23/25, r.2 15/15),
dabei 0 SEMI- und 1514 g10-Überlebende (1139 CPU-s) — bei diesem Fenster ist der Blatttyp faktisch ein reiner
gebundener g10-Blatttyp; Stichprobe 8 Zertifikate mit `check_tsb.py` geprüft (Abschnitt 4). Folgerung: die
Mitglieds-Kinder sind nicht der Engpass; der Engpass sind die Komplemente (Abschnitt 3). SEMI trägt nur bei den
kleinen Fenstern (±0,01–0,03) bei.

**SEMI gegen g10 am selben Kind (`code/slide_test.py`, 9 Mitglieder, Quadrat 16 entlang seiner Gleitrichtung
verbreitert).** Breite 0,1: SEMI allein 9/9, g10 allein 9/9 (SEMI 0,2–0,4 CPU-s, g10 0,4–1,3 CPU-s). Breite 0,2:
SEMI allein 2/9 (die Gleitspanne der Karte ist erschöpft), g10 allein 9/9. Ehrliche Einordnung: an
Mitglieds-Kindern ist SEMI die billige erste Stufe, g10 mit Stückbäumen reicht aber in diesen Größen ebenso weit
oder weiter. SEMI-Burns ist inhaltlich ein vorab berechneter g10-Pocket-Beweis über die ganze Karte (sb2: 747
Pocket-Ketten mit Parameterbäumen für Gleitungen und β): ein Knoten, dessen Pocket in der Karte liegt, schließt ohne
neue Kette in ~0,2 s und unabhängig von den 9 freien Quadraten. Das spart Zeit (Faktor 2–4 gegenüber g10 an denselben
gemessenen Kindern), ersetzt aber nicht die Arbeit an den Komplementen.

(Die ungebundenen Zahlen hängen nur vom Pocket ab: freie Quadrate gehen in den Test nicht ein.)

## 3. Schließungsstand der Burns-Äste

| Ast | offen (e3) | direkt | nur Positionsschnitte | Mitglied/Führung < T+0,03 | in der Karte | Fenster-Kind geschlossen | ohne Mitglied |
|---|---|---|---|---|---|---|---|
| f10_c4 r.0.4 | 214 | 0 | 0 | 152 | 131 | 130 | 62 |
| f11_c3 r.1 | 115 | 0 | 0 | 62 | 49 | 45 | 53 |
| f11_c3 r.2 | 118 | 0 | 0 | 65 (Führung) | 52 | 48 | 53 |
| Summe | 447 | 0 | 0 | 279 | 232 | 223 | 168 |

Nach L−T des Mitglieds: < 0,0025: 33/33 Fenster-Kinder geschlossen; < 0,005: 69/69; < 0,01: 58/64;
< 0,03: 63/113 (die fehlenden liegen am Kartenrand, dort schließt auch der ungebundene Test nicht).

- **r.2** wurde exakt rekonstruiert (`code/replay_siblings.py`: tbnb `split_children_tied` wortgleich; die
  r.1-Rekonstruktion reproduziert d1s 131 Geschwister 131/131). Jedes r.2-Geschwister ist das r.1-Geschwister mit
  hugL statt hugR. Das ist KEIN D4-Bild (die gebundene Semantik ist D4-invariant; hugL/hugR unterscheiden das
  Vorzeichen der kanonischen Neigung des Eckzonen-Quadrats) — BEWIESEN. Folge: e3s r.1-Zensusmitglieder liegen
  nicht in r.2 (0/65 passen exakt); als Führung dient das r.1-Mitglied mit achsparallel gesetztem
  Eckzonen-Quadrat (FLOAT-Führung; das Fenster-Kind und sein Zertifikat sind exakt).
- **Ende-zu-Ende im echten Baum** (e3s Lauf f11_c3 r.1, 86 exakte Familienschnitte): unter dem flachen
  Zwillings-Geschwister r.1.0.0 (Mitglied bei T+0,0024) 77 exakte gebundene Schnitte zum Fenster-Kind; der
  gepatchte `tbnb_certify.py --verify --partial` spielt 86 + 77 Schnitte nach und akzeptiert das Blatt (Post-hoc
  und im Baum); Manipulationen (Zeuge, Bindung, falscher Knoten) abgelehnt — 5/5 wie erwartet.

**Was nach dem Fenster übrig bleibt (gemessen an r.1.0.0).** Die 77 Carve-Schnitte erzeugen 124 Komplement-Kinder.
Gebundene Aufzählung (n2-Nogoods, 10 s je Kind): 3 leer (Erzeuger-Urteil, nicht nachgeprüft), 14 aufgezählt aber
SEMI-FAIL, 18 mit > 200 Überlebenden, 89 Zeitüberschreitung (736 CPU-s). Das Fenster schließt also genau ein Kind;
der Rest eines Geschwisters ist LP/g10-Arbeit.

**e3s blockierte Geschwister (SEMI-zuerst-Stückbäume, `code/e3sb.py`).** Für e3s sechs blockierte f11_c3-r.1-
Randgeschwister schließt der Erzeuger die ersten Überlebenden per g10; am blockierenden Überlebenden 5 schließen
SEMI-Blätter jetzt die Nahstücke um gefundene Mitglieder (Pocket-Trims, freie Quadrate ungeschnitten), aber die
Fernstücke enthalten weitere Beinahe-Packungen AUSSERHALB der zertifizierten Karte (8 von 11 gefundenen
Mitgliedern) — dort endet SEMI und g10 schafft es mit dem Budget nicht. Nicht geschlossen (FLOAT-Führung, exakte
Teilurteile).

**Welche Kartenerweiterung fehlt? (VERMUTUNG-Niveau, hypothetische, NICHT zertifizierte Lagen; `code/relax.py`).**
Von den 34 Zensus-Mitgliedern (r.1 + f10_c4) außerhalb der Karte würden aufnehmen: r_a = 2° über ganz
I_β = [−3,5°; 0,25°]: 20; I_β nach unten bis −6°: 12; sb1s SB-rec (0,15; 2°; [−6°, 3°]): 27; r_p = 0,075: 0;
breitere Gleitintervalle: 0. Das deckt sich mit sb2s OFFEN-Liste (r_a 2° bei β ≈ 0 braucht die Kettenquadrate
1, 6, 8; β < −3,5° Richtung E1-Ast).

## 4. Zertifikate, Prüfer, Negativkontrollen

- 228 gebundene Zertifikate (`certs/tri_{f10c4,f11c3r1,f11c3r2}/`): `check_tsb.py` Exit 0 auf 228/228;
  212141 n2-Nogood-Beweise geprüft, 1367 Überlebende mit SEMI-Zeugen (Pfad B), 71943 DFS-Knoten der
  Überdeckungssuche (`runs/checkall_final.jsonl`).
- Ungebundene Testreihe: 623 Knoten, Urteil A = B überall; Familie 205/207, E1/L3 0/9, D4-Invarianz 40/40.
- NCs ungebunden (Zeugen-Manipulation, beide Pfade): 32/32. NCs gebunden (`check_tsb.py`): 21/21
  (u. a. Überlebender entfernt, Zeuge g/Lage/π, Knoten geändert, Paar-Nogoods entfernt, Bild entfernt,
  Ziel, L_min, Anker auf Nicht-Erst-Slot, Nogood auf fernes Paar umgelenkt, Beweis geleert, partielle
  Überlebende). Ende-zu-Ende: bnb_certify 7/7, tbnb_certify 5/5.
- Kombinierte Zertifikate (SEMI + g10-Stücke): g10-Rückfall 8/8, Leiter 13/13, großes Fenster Stichprobe 8/8 (von 38)
  — alle `check_tsb.py` Exit 0 (14 + 180 + 416 g10-Ketten, je `g10_contain_exact.py` + `check_chain.py`).
- Schlussregression mit dem Endstand des Codes (`runs/final_regress.txt`): Testreihe, beide NC-Sätze, beide
  Ende-zu-Ende-Tests und der Bundle-Selbsttest mit Exit 0.

## 5. Grenzen (ehrlich)

- Kein Geschwister ist vollständig geschlossen. Die Komplement-Kinder der Schnitte (pro Geschwister 58–83
  Schnitte, bei gebundenen Klassen mit n > 1 mehrere Kinder pro Schnitt) sind offen.
- Das Fenster deckt die Familie im Geschwister nicht ab: Gleitungen (±0,1), Rotationsband (einige Grad) und bis
  zu 16 Vorzeichen-Zwillinge verlangen im gebundenen Regime viele Fenster.
- Die gebundene Zwei-Pfad-Prüfung stützt sich auf `check_tsb.py` (unabhängig vom Erzeuger) plus Pfad B; die
  n2-Beweise prüft n2 `check_proof.py` (rv-leaves akzeptiert).

## 6. Empfehlung

1. **Ungebundene Übergabe nutzen.** Im ungebundenen Knoten reicht das Pocket (8 Quadrate) auf ±0,02–0,03 und
   ±0,5–1°; die übrigen 9 Quadrate sind beliebig. Ein einziger SEMI-Burns-Zeuge deckt dann Gleitungen und
   Rotationsband der ganzen Familie ab (sie sind Kartenparameter).
2. **Gebunden: kombiniert (SEMI + g10-Rückfall) als Endstufe.** Die gebundene Variante funktioniert, braucht aber alle 17 Quadrate auf
   ±0,01/±0,23° (Bild-Mehrdeutigkeit); mit g10-Rückfall für die falschen Bildzuordnungen schließen die
   Mitglieds-Kinder bis ±0,05/±2°. Für die Burns-Äste daher: Familienlokalisierung wie d1/e3, dann entweder
   kombinierter gebundener Blatttyp oder Übergabe an bnb2 (tg10-Bildaufzählung → ungebundene Überlebende) und dort
   `excluded_semiburns`. Der eigentliche Aufwand liegt in den Komplementen (LP/Nogoods), nicht im Familienkern.
3. **Ferne Geschwister** (168 ohne Mitglied unter T+0,03): nicht SEMI-Gebiet; LP/g10.
4. **Karte erweitern (sb2-Nachfolger).** Die Rand-Beinahe-Packungen außerhalb der Karte liegen überwiegend bei
   relativer Blockwinkel-Streuung bis 2° und β < −3,5° (Abschnitt 3). Eine Lage mit r_a = 2° auf ganz I_β und
   eine Lage β ∈ [−6°, −3,5°] (mit Kettenquadraten 1, 6, 8 bzw. E1-naher Übergabe) würden 20 bzw. 12 der 34
   fehlenden Zensus-Mitglieder aufnehmen; erst dann kann ein SEMI-zuerst-Baum die blockierten Geschwister schließen.

## 7. Dateien

- Code: `code/sbh_core.py` (Pfad A), `code/sbh_check.py` (Pfad B), `code/tsb.py`, `code/check_tsb.py`,
  `code/sbh_ext.py`, `code/tsb_ext.py`, `code/tsb_cli.py`, `code/subnode.py`, `code/run_triage2.py`,
  `code/replay_siblings.py`, Tests `code/test_untied.py`, `code/nc_untied.py`, `code/nc_tied.py`,
  `code/test_e2e_untied.py`, `code/e2e_tied.py`.
- Patches: `deliver/leaf_ext_semiburns.patch`, `deliver/tbnb_certify_ext_semiburns.patch`,
  `deliver/tbnb_certify_ext_semiburns_combined.patch`; gepatchte Kopien unter `deliver/c3_leaf_ext/`,
  `deliver/tbnb/`.
- Läufe: `runs/triage2_*.jsonl`, `runs/triage2_summary.json`, `runs/checkall_final.jsonl`, `runs/nc_*.json`,
  `runs/e2e_*.json`; Hashes in `MANIFEST.json`.
