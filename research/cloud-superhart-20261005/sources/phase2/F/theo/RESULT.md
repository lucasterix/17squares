# theo: Lässt sich die Gesamtrechnung strukturell um 90 % senken? (01.10.2026, Stand 00:44 laut `date`)

Agent „theo“ der Fork-Sitzung „Kalkulation“. Nur gelesen und kleine Auswertungen gerechnet (zusammen < 3 CPU-min, nice 15).
Datengrundlage: Live-Events `…/claude-global-20260928/steps/local/tbnb_*/events.jsonl` (17 Familien, Stand 01.10. 00:05),
Fork-Ergebnisse `F/*/RESULT.md`, `F/BEWERTUNG_2026-09-30.md`, G0, B1, n3, g9, FOURTILT-Notiz, Speicher-Chronik.
Evidenzstufen: BEWIESEN, VERIFIZIERT-EXAKT, NUMERISCH, VERMUTUNG, OFFEN.

## 0. Kurzurteil

1. **Mit dem vorhandenen Satzbestand: nein.** Jeder global bewiesene Satz ist entweder schon eingebaut
   (FT4, MT23, TT14 als Blatt und Bibliotheksvektor) oder trifft an der heutigen Front **0 offene Knoten** (§1).
   Hebel ≈ 1×.
2. **Organisatorisch-strukturelle Hebel** zusammen **3–10×** (VERMUTUNG), also 67–90 %:
   - **CG-Schwelle anheben** (Hebel C, billigster und am besten belegter Hebel, §5.1). 75 % aller Teilungen der CG-Ära
     (1105 von 1483) liefen ohne jede CG-Runde, 942 davon mit Lücke 0,12–0,20, knapp über CG_GAP = 0,12. Direkt unter
     der Schwelle schließt CG 89 % der Knoten; das gilt nicht in den entarteten Familien f10_c2, f6_c4, f9_c4.
   - Schwellen-Duplikate abbauen: Wurzelfälle zusammenlegen oder K2-Eckregion (Hebel B);
   - Joker-Replay c → c+1 (Hebel D);
   - Rechentechnik, Rest (Hebel E).
3. **Ein Faktor ≥ 10 ist nur mit einer stärkeren Knotenrelaxation plausibel** (Hebel A). Gemeint ist ein geometrisches
   Voll-Orakel oder Level-2, das den großen geometrischen Abstand der harten Knoten ausnutzt (Zensus: nichts unter
   L = 4,82 gefunden, heuristisch). Das ist
   unbelegt; das B1-Orakel ist ein Gegenindiz. Ein Pilot mit 1–2 Tagen Code und ≤ 2 CPU-h entscheidet.
4. **Größenordnung** (NUMERISCH, eigene Schätzung, §5):
   - bisher 1160 CPU-h in den 17 lokalen Familien;
   - Rest dieser Familien zwischen **2,2·10³ CPU-h** (untere Schätzung) und **2,0·10⁴ CPU-h** (obere Schätzung);
   - dazu 12 Familien ohne lokale Daten (f6_c1/c2, f7_c0–c2, f8_c0–c4, f9_c1, f11_c1).
   - **f = 10 trägt 54–79 % des Rests.**
   - Ursache der Spanne: Tiefensuche. Je Familie ist meist nur 1 von bis zu 15 Wurzelfällen ausgerollt. Beispiele: f10_c1
     steckt 232 von 234 CPU-h in r.5; in f10_c0 sind 12 von 15 Wurzelfällen unberührt, in f9_c0 11 von 15.
   - Außerhalb von 2a/2b kommen dazu: 2c etwa 10³ CPU-h (Spanne 10²–10⁴, C1) und die Burns-Äste 10³–2·10³ CPU-h
     (g10-Projektion). **Diese Posten senkt keiner der Hebel unten.**
5. **f ≤ 8 auf einen Schlag: kein Argument bekannt** (§2). Selbst ein vollständiger Satz spart nur ≈ 5–25 % des lokal
   geschätzten Rests, weil f = 10 dominiert.
6. **Gesamtrechnung des Beweises** (Überschlag, VERMUTUNG):
   - Annahmen: Rest 2a/2b 2,2·10³–2·10⁴ CPU-h plus ≈ 30 % für die Familien ohne Daten, 2c ≈ 10³, Burns-Äste ≈ 1,5·10³.
   - Gesamt heute: ≈ 5·10³–3·10⁴ CPU-h.
   - Mit 3–10× auf 2a/2b fällt das auf ≈ 3·10³–10⁴, also **40–80 %**.
   - **90 % gesamt** gibt es nur, wenn der Rest groß ist, Hebel A greift und auch 2c und die Burns-Äste billiger werden.
   - Für die Burns-Schatten hilft kein Relaxationshebel: L = T + 0,002 lässt sich nur mit exakten lokalen Sätzen
     schließen (SEMI-Burns).
   - Nach dem Hebel wird der Endspiel-Posten zum Engpass.

### Priorisierte Hebel (Faktor bezogen auf den Rest von 2a/2b)

| # | Hebel | Faktor | Evidenz | Aufwand | Risiko |
|---|---|---|---|---|---|
| A | **Geometrisches Voll-Orakel als Blatttest an flachen Knoten** (M − Bedarf ≤ 0,3), Aufbau unten | 10–100×, falls Teilbäume 4–9 Ebenen früher schließen; sonst ≈ 1× | VERMUTUNG. Dafür: Zensus (heuristisch, NUMERISCH) fand an allen 9 Hartknoten nichts unter L = 4,82, an den Familienwurzeln f10_c0–c2 nichts unter T + 0,089; n1: SMT mit 10³–10⁴× weniger Konflikten als LP-B&B. Dagegen: B1-Orakel 0/12 (Tiefe 15–26, 240 s) | Pilot 1–2 Tage Code + ≤ 2 CPU-h; Produktion ≈ 1 Woche | hoch (P ≈ 0,25) |
| B | **Schwellen-Duplikate abbauen**: Wurzelfälle (hL, hR) nach h = hL + hR zusammenlegen oder ganz lazy teilen; alternativ K2-Eckregion [0, 6/5]² als Klasse | 1,3–2× (35 → 15 bzw. 5 Wurzelprobleme je f) | K2 und Eckzonen-Lemma BEWIESEN; Wirkung VERMUTUNG. Wurzel-LP-Lücken bei gleichem h fast gleich, an den Ring/Kern-Kindern trennt die Chiralität aber bis 0,14 (§3c) | 1–2 Tage (Wurzelgenerator, Fallregel im Baum und in `tbnb_certify`); Test ≈ 3 CPU-h | mittel (Klassenminima schwächer, Bäume tiefer) |
| C | **CG-Schwelle anheben**: CG_GAP 0,12 → 0,20 in den nicht entarteten Familien; dort, wo heute 0,06 gilt (f10_c2, f6_c4), bleibt es dabei; zweite Runde bei Restlücke ≤ 0,05 | 2–3× auf die heutige Arbeitsweise | NUMERISCH (§5.1): P(zu \| CG) = 0,89 bei Lücke 0,09–0,12, in f10_c0/c1/c3, f11_c2, f7_c3, f9_c0/c3 sogar 0,84–1,00; in den entarteten Familien f10_c2, f6_c4, f9_c4 nur 0–0,34; Gewinn der ersten Runde wächst mit der Lücke (Median 0,086 → 0,130 → 0,146), p90 0,187. Unter den 85 obersten Teilungen ohne CG (Lücke 0,12–0,20) liegt fast die ganze CPU der CG-Ära (277 h) und 494 offene Knoten. Übertrag auf Lücken > 0,12: VERMUTUNG | nur Umgebungsschalter; A/B ≤ 3 CPU-h | gering bis mittel (CG-Knoten 342 s statt 89 s, 2–4 GB RAM) |
| D | **Joker-Replay c → c+1 systematisch** (Basisfamilie zuerst fertig, Ziel nur rechnen, wo Übertrag scheitert) | 1–2,5× | NUMERISCH (lib-joker): an Wurzeln 0 %, in tiefen Teilbäumen 29/30 bzw. 3–4/4. Überlappt mit B | Werkzeug `libjoker/code/joker_replay.py` existiert | mittel (serielle Abhängigkeit, Raten schwanken) |
| E | Rechentechnik, Rest | ≈ 1,3–1,5× | LP nur 16–20 % der Knoten-CPU normaler Knoten (grb); v2_perf/LP_TUNE schon drin | – | gering |
| F | Vorhandene globale Sätze | ≈ 1× | Messung §1 | – | – |
| G | Satz „f ≤ 8 unmöglich“ | ≤ 1,1–1,3× selbst bei Erfolg | §2 | offen | – |

Die Hebel B·C·D·E überlappen; zusammen **3–10×**.

**Reihenfolge:**
1. C sofort: nur ein Schalter, am besten belegt.
2. A als Pilot parallel: einziger Weg zu sicher ≥ 10×; auch der einzige Ansatz für die entarteten Familien (f10_c2,
   f6_c4, f9_c4, f7_c4).
3. B und D danach, wenn P2 positiv ist.

**Nächste Schritte:** Pilots P1–P4 in §6, zusammen ≤ 20 CPU-h. Danach entscheiden.

## 1. Frage 1: global bewiesene Sätze und ihre Wirkung an den heutigen Bäumen

### 1.1 Messung an der Front (NUMERISCH, Skripte `tiltladder.py`, `thmhits.py`, `angprof.py`, `forcedtilt.py`)

- **An der Front feuern Kippungssätze nicht.**
  - Kein offener Knoten hat ≥ 14 Quadrate in Klassen mit k1 ≤ 261 (≤ 4,98°).
  - In 13 der 16 Familien mit offenen oder geteilten Knoten hat jeder solche Knoten alle 17 Quadrate mit k1 > 261.
  - Winkelteilungen gibt es, aber ihre Schnitte liegen heute meist bei k = 1243 (≈ 23,4°), 621 (≈ 11,8°) oder
    1865 (≈ 34,5°); unter k = 310 (≈ 5,9°) wird kaum geteilt.
  - Klassen mit k1 ≤ 261 gibt es nur in Alt-Teilen von f10_c1/c2/c4 und an 2 Knoten in f9_c4, dort fast alle
    geschlossen.
  - Offen bleiben Knoten mit unbeschränkten oder nach unten beschränkten Winkeln (k0 > 0; bis zu 11 Quadrate
    „zwangsgekippt“).
- Hypothetische Ladder-Sätze (FIVE-/SIX-TILT, jeweils Neigung > 5°) hätten 53,7 CPU-h (4,6 %) bzw. 60,8 CPU-h (5,2 %)
  gespart. Die Ersparnis läge ausschließlich in fertigen Alt-Teilbäumen von f10_c1/c2 vor dem Kettenfix; offene Knoten
  schließen sie 0. „≥ 5 > 3°“: 50,6 CPU-h, ebenfalls 0 offen.
- **Obergrenzen für gekippte Quadrate** (neue Richtung) lohnen nicht.
  - E1 hat 7 Quadrate mit 36,6–39,8° (Nr. 0, 3, 4, 5, 7, 8, 13) und 10 achsparallele. Jeder gültige Satz der Form
    „höchstens k gekippt“ braucht daher k ≥ 7.
  - Potenzial „≤ 7 Quadrate ≥ 10°“: 15 % der bisherigen CPU, 3 % der offenen Knoten.
  - „≤ 7 ≥ 20°“: 2 % bzw. 0 %.

### 1.2 Inventar

| Satz | Aussage | Evidenz | Fundstelle | Wirkung heute |
|---|---|---|---|---|
| FOUR-TILT(8727/10⁵ rad; V = 11689/2500) | Jede Packung mit L ≤ V hat ≥ 4 Quadrate mit Neigung > 5,0002° | VERIFIZIERT-EXAKT (2 Pfade), Review rv-fourtilt: accept | `an_cloud/an_cloud/FOURTILT_LEAF_FUER_CLOUD.md`, Zertifikat `fourtilt_5deg_V.json` | als FT4-Blatt eingebaut: 3 Blätter (f10_c1), Front 0 |
| MT23 / TT14 | ≥ 1 Quadrat > 2·atan(1220/6000) ≈ 23,0°; ≥ 2 Quadrate > 2·atan(736/6000) ≈ 14,0° (L ≤ T) | VERIFIZIERT-EXAKT (Nachprüfung B1) | `an_cloud/an_cloud/THEOREM_LEAVES_FUER_CLOUD.md`, `phase2/B/b1-geo-oracle/RESULT.md` | Blatt und Bibliotheksvektor an jedem Knoten; 529 Schließungen per Satzvektor (f10_c1 354, f10_c2 151, f10_c4 24), alle in Alt-Teilbäumen. Das volle Knoten-LP auf demselben Orbitsystem dominiert jeden festen Vektor (bis auf LP-Abbruch und Grobkette), daher heute nur Zeitersparnis |
| Klassenzählsätze A–G (g9) | z. B. G: ≤ 14 Quadrate mit Neigung in [0°, 5°]; E: ≤ 15 in [34°, 45°]; A, C, D, F: ≤ 16 je Klasse | VERIFIZIERT-EXAKT | `phase2/G/g9-charge-bundles/RESULT.md` §1 | 0 Treffer |
| CENTRAL-FAR(20°, 1/10; V), CENTRAL-FAR(45°, 1/20; V), AOF-count(10°, 1/2; 7; V) | kein achsnahes Zentrum bzw. gar kein Zentrum nahe der Mitte; ≤ 6 Quadrate mit Neigung ≤ 10° und allen Wandlücken ≥ 1/2 | VERIFIZIERT-EXAKT | `phase2/N/n3-ringcore/RESULT.md` §2 | 0 Treffer |
| RING-C(ORE): AOF(10°, 1/2), CF(10°, 1,6), CENTRE-STEEP(35°) | Klassenminimum U + 0,0316 (FLOAT) | OFFEN; per Level-1-Ladung exakt obstruiert (λ = 0,973–0,989); universelle Kappe 69/68·M BEWIESEN | n3 §2–4, g3 | – |
| SIX-TILT / FIVE-TILT(1/64 rad) | ≥ 6 bzw. ≥ 5 gekippte Quadrate | SIX-TILT exakt falsch ab 25,5°; beide per Ladung obstruiert (λ ≤ 0,981 bzw. 0,989) | g2, FOURTILT-Notiz §6 | an der Front ohnehin 0 (§1.1) |
| Lemma A / Lemma B / Eckzonen-Lemma | ≤ 4 Zentren mit Wandabstand < D an einer Wand; ≤ 1 je Ecke; in den zwei Zonen der Breite 2/5 je Ecke zusammen ≤ 1, an besetzter Ecke 0 | BEWIESEN (Autorbeweis; rv-frame: kein fataler Fehler) | `steps/FRAMEWORK.md` §1, `steps/ANALYSE_3333.md` §4 | Grundlage der Familien und Wurzelfälle, voll genutzt |
| Schritt 1 | f ≤ 11, 57/57 Muster | VERIFIZIERT-EXAKT (Zertifikate, JS), Review rv-frame | `steps/SCHRITT1.md` | erledigt |
| K1 Wandreihe | ≤ 4 Zentren mit Neigung ≤ 2,998° und Wandabstand < 1,4477 je Wand | BEWIESEN | `F/fa-lemma/RESULT.md` §3 | von keiner Dualen verletzt, ≈ 1× |
| K2 Eckregion | ≤ 1 Zentrum in [0, 6/5]² je Ecke | BEWIESEN (Durchmesser 0,7·√2 < 1) | ebd. | ≈ 1× als LP-Zeile; strukturell nutzbar (Hebel B) |
| K3 Gitterpunkte | f + #(Innenquadrate mit Neigung ≤ 3,82°) ≤ 16; Korollar f ≤ 12 elementar | Zählteil BEWIESEN, Bindung VERIFIZIERT-EXAKT | ebd. | Duale 14,6–15,6 ≤ 16, ≈ 1× |
| Monotonie Γ_Innen ≥ Γ_Rahmen | im Aggregat | im Zertifikat f ≤ 4 geprüft | `steps/SCHRITT2.md` | trägt nur bis f = 5; an Blättern Seite→Innen 0 % (fa-family) |
| SEMI-E1, E1-Slot, Kettenlemma, SEMI-Burns-Tasche (sb2), Burns-offen (S4.2) | Endspiel-Sätze | BEWIESEN / VERIFIZIERT-EXAKT; sb2 noch ohne Review | Speicher-Chronik, `phase2/F2/` | betreffen nur 2c, Schritt 3 und die geparkten Burns-Äste |

**Urteil Frage 1 (NUMERISCH für die Wirkung):**
- Keiner der Sätze schneidet an den heutigen Bäumen ganze Familien oder nennenswerte offene Teilbäume ab.
- Der frühere große Nutzen der Satzblätter (77 % von f10 am 29.09.) war fast ganz ein Symptom des Kettenfehlers:
  achsnahe Stagnationsketten, die das LP heute selbst schließt.

## 2. Frage 2: Müssen niedrige f überhaupt gerechnet werden?

**Befund: Es ist kein Argument bekannt, das f ≤ 8 oder f ≤ 9 auf einmal ausschließt.** Ich habe ergebnisoffen kombiniert; es
reicht nicht.

(a) **Level-1-Aggregate** (gebunden, vor CG, aus CONTEXT §1):
- Lücken: f = 6 +0,155, f = 7 +0,289, f = 8 +0,379, f = 9 +0,432; f ≤ 5 geschlossen.
- Ein einzelner Ladungssatz „≥ 9 Zentren mit Wandabstand < 4/5“ ist höchstens so stark wie das f=8-Aggregat, denn
  9·Γ_Innen + 8·Γ_alle ≤ 9·Γ_Innen + 8·Γ_Rahmen. Er scheitert also um ≈ 0,38.
- CG hebt je Runde ≈ 0,12 und sättigt global bei λ ≈ 0,98 (n3). Damit ist f = 6 vielleicht erreichbar, f = 7/8 kaum
  (VERMUTUNG).

(b) **Geometrie** (Zensus von fa-nearpack). Je Familie gibt es eine beste gefundene Anordnung; sie ist eine exakt
  geprüfte obere Schranke für das minimale L. Dass darunter nichts liegt, ist nur NUMERISCH (heuristische Suche).
- Für alle Familien mit f ≤ 8 wurde nichts unter T + 0,064 gefunden (f8_c4), meist nichts unter T + 0,09 … +0,30.
- Die Kosten folgen dem Abstand aber nicht:
  - f6_c4 (+0,118): 105 CPU-h, 24 offen;
  - f7_c4 (+0,106): 75 CPU-h, entartet und pausiert.
- Das LP ist dort schwach, nicht die Geometrie.

(c) **Einfache Argumente** (eigene Überschlagsrechnung):
- Randband der Breite 1/2:
  - Fläche 2T − 1 = 8,35.
  - 4 Ecken, 4 Seiten und 9 Innenquadrate decken davon höchstens ≈ 4·0,75 + 4·0,5 + 9·0,2 = 6,8.
  - Der Verlust ist also ≥ 1,55, deutlich unter der Freifläche 4,86.
- Innenkapazität: 16 achsparallele Zentren passen in [4/5, T−4/5]² (Gitter 0,8 / 1,8 / 2,8 / 3,8). Der Kern
  [3/2, T−3/2]² fasst 5 Quadrate als 45°-Diamant (Ecken plus Mitte, Abstand im gedrehten Rahmen 1,185 ≥ 1).
- K3 liefert nur f + #(achsnahe Innenquadrate) ≤ 16.
- Joker Seite→Innen gelingt zu 0 % (fa-family): Familie f folgt nicht aus f + 1.
- Keines dieser Argumente kommt in die Nähe von f ≥ 9.

(d) **Kostenanteil** (§5): lokal tragen f ≤ 8 (f6_c3/c4, f7_c3/c4) 5–25 % des geschätzten Rests, f = 10 dagegen 54–79 %.
Ein vollständiger Satz f ≥ 9 spart ≈ 1,1–1,3×, f ≥ 10 bis ≈ 1,5×.

**Billige Rechnungen, die sich trotzdem lohnen könnten:**
- P4 (§6): Aggregat-LP je (6, c)-Wurzel mit 3–5 CG-Runden. Schließt es f = 6 ganz, entfallen f6_c1…c4 (kleiner Posten).
- Die wandblockierte Normalform (§3d) als Zusatzbedingung für ein Geometrie-Orakel.

**Vorschlag 20 bleibt bei „nein“.**

## 3. Frage 3: andere Strukturen statt Familien

### 3a. Zweistufig: lokale Lemmata, global per LP kombiniert
- **Machbarkeit:** Mathematisch sauber nur als Konfigurations-LP (Dantzig–Wolfe).
  - Variablen sind exakt zulässige Lokalkonfigurationen je Region (Wandreihe, Ecke, Innenblock) mit ihrem
    Ladungsverbrauch. Das globale LP mischt ganze Konfigurationen statt einzelner Quadrate.
  - Reine Zählschranken reichen nachweislich nicht: K1–K4 werden von keiner Dualen verletzt (fa-lemma §3b). Die Lücke
    steckt in Mischungen einzeln zulässiger Lagen (fraktionaler E1-Rahmen, „Stapeln bei dy = 1“), nicht in Kapazitäten.
- **Aufwand:** 2–4 Wochen. Die Kopplung über Quadrate an Regionengrenzen und das Zertifikatformat sind neu.
- **Hebel:** unbekannt, potenziell groß (Level-2-artig).
- **Risiko:** hoch. Test mit 1 Tag Code: an 3 Hartknoten das Knoten-LP um exakt enumerierte Wandreihen-Konfigurationen
  erweitern und prüfen, ob M fällt.

### 3b. Zerlegung nach dem Innenblock statt nach dem Rahmen
- Der Innenblock allein ist nicht obstruiert (16 Zentren passen, siehe §2c). Ohne den Rahmen schneidet eine
  Innenblock-Zerlegung nichts ab.
- Die Ring/Kern-Teilung ist bereits die erste Teilung jedes Baums.
- Rahmenunabhängige Kapazitätsvektoren („Kern ≤ 6“) übertragen sich schon heute über alle Familien (lib-joker: 40/241
  flache Kinder). Die harten ringlastigen Kinder (Kern 0–4) trifft das nicht.
- **Hebel ≈ 1×, nicht empfohlen.**

### 3c. Kachelung des Parameterraums mit Monotonie
- Der Klassen-B&B **ist** bereits eine monotone Kachelung. Weitere Monotonien:
  - in L: nutzlos;
  - Zählmonotonie: an Blättern Seite→Innen 0 %;
  - Neigungsprofil-Karte: g9 schließt 22 von 1140 Klassenvektoren aus;
  - alle drei schwach.
- **Nutzbar ist die Schwellen-Monotonie (Hebel B).**
  - Die scharfe Schwelle D = 4/5 und die Eckzonen erzeugen Duplikate. Familien mit c < 4 enthalten Beinahe-Kopien der
    c=4-Rahmen, deren Eckquadrate knapp über D geschoben sind (fa-lemma §4).
  - Die Wurzelfälle (hL, hR) unterscheiden nur die Chiralität der Zonenquadrate relativ zur Ecke (fa-family 7.1).
  - Wurzelfälle je f: c = 0: 15, c = 1: 10, c = 2: 6, c = 3: 3, c = 4: 1, zusammen 35; über alle Familien 209 (ohne
    f11_c4). Ausgerollt sind bisher meist 1–3 je Familie.
- **Stütze** (NUMERISCH, Wurzel-LPs aus den Events): Die LP-Lücken der Wurzelfälle mit gleichem h stimmen auf ±0,03
  überein.
  - f10_c1: h = 2: +0,251 / +0,261 / +0,275; h = 3: +0,257 … +0,269; h = 1: +0,255 / +0,280.
  - f10_c2: h = 2: +0,271 … +0,326.
  - Das Wurzel-LP nutzt die Chiralität also kaum.
- **Umsetzung, zwei Varianten:**
  - (i) ein hug-Stück mit `signs` [1, −1] (enthält hugR per Spiegelung), Wurzelfälle nach h ≤ 4 − c;
  - (ii) ganz lazy: eine Seitenklasse, dazu eine Baumregel „Zahl der sicher in Zonenstücken liegenden Quadrate ≤ 4 − c“
    in `evaluate` und `tbnb_certify`.
- Alternative Umparametrisierung über K2: eine Klasse „Eckregion [0, 6/5]²“ mit c′ ≤ 4. Sie verschmilzt Ecke, Zone und
  eckennahe Ringstücke.
- **Gegenbefund an den Kindern** (NUMERISCH): An den Ring/Kern-Kindern R7K0 (7 Ring, 0 Kern) trennt die Chiralität
  deutlicher.
  - f10_c1, h = 1: hugR −0,046 (geschlossen), hugL +0,097 (offen).
  - h = 2: +0,103 / +0,152 / +0,161.
  - h = 3: +0,051 … +0,100.
  - hugR-Fälle sind durchweg leichter.
  - Zusammenlegen erbt am Kind die schwerere Chiralität. Es spart nur dort, wo beide Chiralitäten ähnlich schwer sind.
- **Faktor 1,3–2× (VERMUTUNG).** Die Bäume unter den zusammengelegten Wurzeln können tiefer werden; P2 misst das.

### 3d. Wandblockierte Normalform (neue Beobachtung)
- **Satz (BEWIESEN, elementar; Skizze):** Zu jeder Packung mit Seite T gibt es eine Packung derselben Seite, in der kein
  Quadrat allein in Richtung seiner nächsten Wand verschoben werden kann. Dabei nehmen f und c nicht ab.
- **Beweis:**
  - Jedes Quadrat i darf nur senkrecht auf seine fest gewählte nächste Wand W_i zu verschoben werden, um s_i ≥ 0.
  - Die zulässigen s ∈ ℝ¹⁷ bilden eine kompakte Menge, und ein Minimierer von −Σ s_i ist blockiert.
  - Der Abstand zu W_i fällt, die Abstände zu den Nachbarwänden bleiben, der zur Gegenwand steigt. Also bleibt W_i die
    nächste Wand, und Rahmen- und Eckeigenschaft bleiben erhalten. ∎
- **Folgerung:** Es genügt, blockierte Packungen auszuschließen. In kanonischer Lage (nächste Wand unten) liegt jedes
  Quadrat auf der Wand oder auf einem Quadrat darunter auf. Ein achsparalleles Innenquadrat mit Wandabstand < 1,8 muss
  auf einem Rahmenquadrat aufliegen: Der Blocker liegt im Schatten von i zur Wand hin, also d_j ≤ d_i − 1 < 4/5.
- **Nutzen:**
  - Kontakte senken die Dimension; das hilft einem Geometrie-Orakel (Hebel A).
  - Im Ladungs-LP ist die Normalform nicht direkt ausdrückbar. Die fraktionalen Duale stapeln ohnehin bei dy = 1, dort
    also ≈ 1× (VERMUTUNG).
- Mit D4-Kanonisierung verträglich: Die Wahl der nächsten Wand ist gerade die kanonische Lage.

### 3e. Lernen über Familien hinweg
- Geometrische No-goods sind familienunabhängig: B1 lernt Stück-Multimengen, die sich auf andere Knoten heben lassen.
  Ein gemeinsamer Speicher über alle 209 Wurzelprobleme würde jede Teilobstruktion nur einmal beweisen.
- Ladungszertifikate taugen dafür nur, wenn sie dünn besetzt sind. Beispiel „Kern ≤ 6“: Γ = 0 außer auf Kernstücken.
  Knoten-LP-Duale sind dagegen voll besetzt.
- Hebel unbekannt; gehört in den Pilot zu Hebel A.

### 3f. Hebel A im Detail (Geometrisches Voll-Orakel)
- **Aufbau:**
  - Knoten = Klassen-Multimenge. Je Quadrat: Mittelpunkt als LRA-Variable im Stückkasten, das D4-Bild als Boolesche Wahl
    (Ankerklasse fest).
  - Je Winkelintervall ein eingeschriebenes Polygon: der Schnitt aller Drehlagen, bei kleiner Winkelbreite fast das
    ganze Quadrat, Verlust nur an den Ecken ≈ Breite/2.
  - Paarweise Trennachsen-Disjunktionen; exakte Farkas-Blätter wie bei B1/n2; unabhängiger Prüfer `check_geo2.py`
    vorhanden.
- **Unterschied zu B1:**
  - B1 prüft lokal (neues Quadrat plus ≤ 6 Nachbarn) und nutzt CEGAR-Kastenteilungen.
  - Das Voll-Orakel löst den ganzen Knoten gemeinsam. Damit sieht es Ketten über die volle Seite, etwa „5 achsnahe in
    einer Reihe > T“.
  - Optional kommt die Normalform aus 3d dazu.
- **Größtes Risiko:** Viele offene Knoten haben Klassen mit vollem Winkelbereich (f10_c1: 174 von 327 offenen Knoten
  ohne obere Winkelschranke in irgendeiner Klasse). Dort muss das Orakel selbst Winkel teilen; nach n2 genügen beim Schluss typischerweise
  ~22°-Intervalle, und 4 Quadrate tragen die Widerlegung.

## 4. Frage 4: Literatur (nur was ich sicher weiß; Unsicheres markiert)

- **Bewiesene Werte:**
  - s(n) für n ≤ 10:
    - s(5) = 2 + 1/√2 (Göbel 1979);
    - s(6) = 3 (Kearney und Shiu 2002);
    - s(10) = 3 + 1/√2 (Stromquist 2003).
  - s(k² − 1) = s(k² − 2) = k für alle k (Nagamochi 2005).
  - s(11) ist offen; beste bekannte Packung ≈ 3,8771. Den Urheber Walter Trump nenne ich aus Erinnerung, das Jahr ist
    unsicher.
- **s(17):**
  - Die beste bekannte Packung hat Seite ≈ 4,6756; sie wird nach meiner Erinnerung J. Bidwell (1997) zugeschrieben, im
    Survey von E. Friedman („Packing Unit Squares in Squares“, Electron. J. Combin., Dynamic Survey DS7). Autor und Jahr
    bitte am Survey prüfen.
  - Eine nichttriviale Untergrenze nahe 4,6 kenne ich aus referierter Literatur nicht (VERMUTUNG, nicht geprüft).
  - 4,640020 und 4,66001 (Kleddamag) sowie 4,66044 (Guzhou, beansprucht) stammen aus den Frontchecks dieses Projekts
    (GitHub, 2026), nicht aus Zeitschriften.
- **Techniken:**
  - elementare Geometrie plus Fallunterscheidung (Göbel, Stromquist, Kearney–Shiu);
  - Linien- und Streifenargumente über die Zahl der Quadrate, die eine Gerade schneiden (Nagamochi);
  - Verschnitt-Asymptotik nach Erdős–Graham 1975 (obere Seite) und Roth–Vaughan 1978 (untere Seite ≳ √(s(s − ⌊s⌋)),
    Form und Konstante aus Erinnerung). Für n = 17 ist das wertlos.
- **Verwandte rechnergestützte Beweise:**
  - Kreise im Quadrat: Intervall-B&B für n = 28–30 (Markót und Csendes, um 2005). Muster: lokalisieren, dann
    zertifizieren; der globale Teil kostet > 90 % (vgl. g7).
  - Kepler/Flyspeck (Hales): LP-Relaxationen, Intervallarithmetik, formale Prüfung.
  - SAT mit Beweislogs: Schur-Zahl 5 (Heule 2017), Keller Dimension 7 (Brakensiek, Heule, Mackey, Narváez 2020), leeres
    Sechseck (Heule und Scheucher 2024).
  - s(32) = 6 mit Lean (evand) nur laut Projekt-Frontcheck, nicht selbst geprüft.
- **Mir bekannt:** kein Beweis eines Wertes s(n) mit n ≥ 11 außer n = k² − 1 und n = k² − 2 (Stand meines Wissens).

## 5. Methoden, Zahlen, Dateien (alle unter `F/theo/`)

| Skript | Inhalt |
|---|---|
| `est.py` | Baumstatistik je Familie: CG-Ära-Knotenkosten (160–1326 s/Knoten, Schließrate 0,29–0,78), offene Knoten je Tiefe, Status der Wurzelfälle |
| `est2.py` | Restschätzung; Ausgabe siehe unten |
| `thmhits.py` | Satzvektor- und Satzblatt-Treffer; Zahl der Quadrate mit k1 > 261 an geteilten und offenen Knoten |
| `angprof.py` | Winkelprofil offener Knoten, Teilungsarten |
| `forcedtilt.py`, `tiltladder.py` | Potenzial von Neigungs-Ober- und -Untergrenzen |

**Restschätzung (`est2.py`):** Rest = Σ über offene Knoten einer mittleren Teilbaum-CPU bei derselben Tiefe in
derselben Familie.
- **Untere Schätzung** (Mittel nur vollständig geschlossener Teilbäume): Survivorship-Bias nach unten.
- **Obere Schätzung** (Mittel aller ausgewerteten Knoten, Teilbäume inklusive offener Teile): enthält die schweren
  Tiefensuch-Äste und Altcode-Kosten vor Kettenfix und CG, daher nach oben verzerrt.

Ergebnis in CPU-h, unten/oben:

| Familie | unten | oben |
|---|---:|---:|
| f10_c0 | 174 | 2410 |
| f10_c1 | 382 | 7426 |
| f10_c2 | 372 | 4498 |
| f10_c3 | 281 | 476 |
| f10_c4 | 6 | 1295 |
| f9_c0 | 146 | 445 |
| f9_c3 | 60 | 983 |
| f9_c4 | 87 | 993 |
| f11_c2 | 166 | 670 |
| f7_c4 | 449 | 703 |
| f7_c3 | 29 | 335 |
| f6_c4 | 72 | 70 |
| **Summe (17 Familien)** | **2234** | **20357** |

Die geparkten Burns-Äste (f10_c4 r.0.4, f11_c3 r.1/r.2) stecken nur mit dem generischen Tiefenmittel darin. Ihr
echter Aufwand (g10-Projektion 10³–2·10³ CPU-h) ist in §0 getrennt aufgeführt.

**Tiefe-Faktor:** Die CPU geschlossener Teilbäume fällt je Ebene um 1,3–1,8×; so lässt sich ein früherer Schluss in
eine Ersparnis umrechnen.
- f10_c1: Tiefe 9 → 12 → 15: 16,1 → 5,1 → 2,6 h.
- f9_c4: Tiefe 5 → 8 → 11: 12,9 → 4,3 → 0,8 h.
- f10_c2: Tiefe 6 → 9 → 12: 13,6 → 5,2 → 1,5 h.
- **Faktor 10 entspricht also 4–9 Ebenen früher.**

### 5.1 CG-Schwelle (`cggap.py` und Inline-Auswertung; NUMERISCH, 3824 Ergebnisse der CG-Ära)

| Lücke vor CG | Knoten | mit CG | P(zu \| CG) | Median-Gewinn 1. Runde | Teilungen ohne CG |
|---|---:|---:|---:|---:|---:|
| (0; 0,03] | 314 | 314 | 0,91 | 0,093 | 0 |
| (0,03; 0,06] | 288 | 288 | 0,94 | 0,086 | 0 |
| (0,06; 0,09] | 810 | 671 | 0,82 | 0,130 | 139 (Familien mit CG_GAP = 0,06) |
| (0,09; 0,12] | 1251 | 1227 | 0,89 | 0,146 | 24 |
| (0,12; 0,15] | 801 | 0 | – | – | 801 |
| (0,15; 0,20] | 121 | 0 | – | – | 121 |
| > 0,20 | 20 | 0 | – | – | 20 |

- Teilungen ohne CG-Runde: 1105 von 1483.
- Gewinn der ersten Runde über alle CG-Knoten: Median 0,129, Quartile 0,084 / 0,161, p90 0,187.
- CPU je Knoten: mit CG 342 s, ohne 89 s.
- Die obersten Teilungen ohne CG mit Lücke 0,12–0,20 sind 85 Knoten. Ihre Teilbäume umfassen im Median 23 Knoten
  (Mittel 75) und darunter 277 CPU-h. Das ist fast die ganze CPU der CG-Ära (286 h, Ergebnisse mit CG-Code);
  dort liegen außerdem 494 von 1864 offenen Knoten.
- **Je Familie** (P(zu | CG) bei Lücke 0,06–0,09 bzw. 0,09–0,12):
  - f10_c1: 1,00 / 1,00 (161 bzw. 256 Knoten);
  - f11_c2: 1,00 / 0,98;
  - f7_c3: 1,00 / 1,00;
  - f9_c0: 1,00 / 0,98;
  - f10_c0: 1,00 / 0,94;
  - f9_c3: 0,96 / 0,84;
  - f10_c3: 1,00 / 0,85;
  - f10_c4: 0,94 / 0,80.
  - Ausnahmen sind die entarteten Familien: f10_c2 0,24 / 0,07, f6_c4 1,00 (8) / 0,00 (7), f9_c4 0,34 / –.
  - Die Env-Notiz „CG oberhalb 0,06 hier meist erfolglos“ (M9) gilt also nur dort.
- **Herkunft der Schwelle:** CG_GAP = 0,12 stammt aus Einzeltests von cg-impl (`F/cg/RESULT.md`).
  - Dort schloss eine Runde jede getestete Lücke ≤ 0,07.
  - Die Lücke 0,187 (f7c3 r.0.9.3) blieb nach 2 Runden bei +0,018 offen; der Gewinn betrug zusammen 0,169.
  - Eine dritte Runde oder die Produktionsstatistik oben spricht für einen Versuch bei 0,12–0,20.
- **Schluss:** Die Bäume wachsen heute fast nur durch Knoten knapp über der CG-Schwelle. Schließt CG dort mit
  P ≈ 0,5–0,7 (Extrapolation aus dem Nachbarbin, VERMUTUNG), fallen 50–70 % dieser Teilbäume weg: Faktor 2–3 in den nicht entarteten Familien (f10_c0/c1, f9, f11_c2, also im
  Großteil des Rests). Die entarteten Familien brauchen eine andere Relaxation (vererbte CG-Orbits, Hebel A).

## 6. Empfohlene Pilots (zusammen ≤ 20 CPU-h, keiner blockiert die Produktion)

- **P1 (Hebel A, entscheidend):** Voll-Orakel an 20 Knoten.
  - 10 offene Hartknoten der Tiefe 3–8 aus f10_c0/c1/c2 (M − Bedarf 0,05–0,3), 5 Gruppe-C-Knoten von B1 und 5
    Kontrollen (E1-Knoten und Burns-Schatten f10_c4 r.0.4 müssen offen bleiben).
  - 5 min je Knoten, ≤ 2 CPU-h.
  - GO, wenn ≥ 50 % der Hartknoten schließen, Zertifikate PASS.
- **P2 (Hebel B):** zusammengelegte Wurzeln (h statt (hL, hR); Variante lazy) für f10_c1 und f9_c0.
  - LP-Werte der Wurzel und der Ring/Kern-Kinder gegen die getrennten Fälle vergleichen, dann 2 Kinder ausrollen.
  - ≤ 3 CPU-h.
- **P3 (Hebel C, zuerst):** 30 offene oder zuletzt geteilte Knoten mit Lücke 0,12–0,20 mit CG_GAP = 0,20 nachrechnen,
  gegen Produktion.
  - Maß: Schließrate und Teilbaumgröße der Geschwister.
  - ≤ 3 CPU-h.
  - Ab Schließrate ≥ 0,5 in der Produktion einschalten.
- **P4 (Frage 2):** Aggregat-LP je (6, c)-Wurzelfall mit 3–5 CG-Runden; ≤ 5 CPU-h.
