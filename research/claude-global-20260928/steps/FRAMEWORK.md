# Rahmen-Schritte 1 und 2: mathematischer Rahmen

Stand: in Arbeit. Dieses Dokument fixiert Definitionen, Lemmata und die Semantik der Zertifikate. Die Ergebnisse stehen in `STATUS.md`.

## 0. Setting und Skalierung

- Eine **Packung** in [0, L]² besteht aus 17 abgeschlossenen Einheitsquadraten mit paarweise disjunktem Inneren; Randkontakt ist erlaubt, Drehungen sind frei.
- T = 4675530093604551/10¹⁵ ist U, auf 10⁻¹⁵ aufgerundet.
- Alle Aussagen gelten für jedes L ≤ T: Eine Packung bei L ≤ T wird wie unten auf Seite T gebracht. Kleddamags Satz (keine Packung für L ≤ 4,66001) wird dafür nicht benötigt. Verwendet wird nur sein Site-/Regelsystem als Werkzeug; die Gültigkeit jedes Zertifikats folgt allein aus der exakten Prüfung.

**Skalierung.** Sei λ = T/L ≥ 1. Die Packung wird um den Ursprung mit λ gestreckt, danach wird jedes Quadrat um sein Zentrum auf Seite 1 zurückgeschrumpft. Das Ergebnis ist eine Packung in [0, T]²:

- die Winkel bleiben gleich;
- alle Zentrumskoordinaten werden mit λ multipliziert;
- alle Wandabstände d = min(x, y, T−x, T−y) werden mit λ multipliziert.

**Konvention.** Alle Klassen werden bei Seite T formuliert. Eine Aussage „d < D bei Seite T“ bedeutet für die ursprüngliche Packung „d < D·L/T“.

Schließlich wird alles mit A = (4613/1000)/T auf Kleddamags natives Format skaliert: Container 4613/1000, Elternquadrate der Seite A.

## 1. Rahmen

Sei D = 4/5 bei Seite T.

- Ein Quadrat heißt **nahe an Wand W**, wenn sein Zentrum einen Abstand < D von W hat.
- **Rahmenquadrat:** nahe an mindestens einer Wand.
- **Eckquadrat:** nahe an zwei benachbarten Wänden.
- **Seitenquadrat von W:** nahe an genau der Wand W.
- **Innenquadrat:** alle vier Wandabstände ≥ D.
- f ist die Anzahl der Rahmenquadrate.

**Lemma A (höchstens 4 je Wand).** Sei D ≤ 1,1213. Dann sind höchstens 4 Quadrate einer Packung mit L < 5 nahe an einer festen Wand.

*Beweis.* O. B. d. A. ist W die untere Wand.

1. Sei τ ∈ [0°, 45°] die Neigung des Quadrats, c = cos τ, s = sin τ, h = (c + s)/2.
2. Die horizontale Sehne in Höhe y_c + δ hat die Länge 1/c für |δ| ≤ (c − s)/2. Für (c − s)/2 ≤ |δ| ≤ h hat sie die Länge (h − |δ|)/(sc).
3. Daher ist die Sehne genau dann mindestens 1 lang, wenn |δ| ≤ β(τ) := h − sc.
4. β fällt monoton von 1/2 bei 0° auf √2/2 − 1/2 = 0,2071 bei 45°, denn β′ = (c − s)(1/2 − (c + s)) ≤ 0.
5. g(τ) := h + β = c + s − sc fällt monoton von 1 auf √2 − 1/2 = 0,9142, denn g′ = (c − s)(1 − c − s) ≤ 0.
6. Für jedes Quadrat mit h ≤ y_c < D hat die Linie y = y* mit y* ∈ [D − 0,2071; 0,9142] also eine Sehne ≥ 1. Diese Menge ist für D ≤ 1,1213 nicht leer.
7. Sehnen verschiedener Quadrate sind innen disjunkte Intervalle in [0, L]. Wegen L < 5 gibt es höchstens 4 solcher Quadrate. ∎

**Lemma B (höchstens 1 je Ecke).** Sei D ≤ 1/2 + √2/2. Zwei Quadrate, die beide nahe an denselben zwei Wänden sind, haben Zentren in [1/2, D)². Ihr Abstand ist dann < √2(D − 1/2) ≤ 1. Disjunkte Einheitsquadrate haben aber Zentrenabstand ≥ 1, weil ihre Inkreise disjunkt sind. ∎

Kein Quadrat ist nahe an zwei gegenüberliegenden Wänden, denn L > 2D.

**Rahmenmuster.** Ein Muster besteht aus der Menge der besetzten Ecken und den Seitenzahlen s_W je Wand, mit s_W + #(besetzte Ecken an W) ≤ 4 (Lemma A). Muster werden bis auf die Operation von D4 gezählt (`frame_patterns.py`); die Anzahlen je f von 0 bis 16 sind:

1, 2, 7, 15, 32, 51, 76, 92, 103, 92, 76, 51, 32, 15, 7, 2, 1.

## 2. Zertifikate

**Ladungssystem.** Grundlage ist Kleddamags 4,66001-Site-/Regelsystem (SHA-256 `280af3d4…`) mit neuen nichtnegativen ganzzahligen Gewichten.

- **Gebunden (tied):** Die Gewichte sind D4-invariant, also je Bahn ein Gewicht.
- **Ungebunden (untied):** Jedes physische Site und jedes Regelbild hat ein eigenes Gewicht.

Das Budget M ist Σ Gewicht × Budget der Regel: 1 für Punkte und Gewinnermasken, ⌊Σcoeff/k⌋ für Schwellenregeln. Es gilt für jede Menge disjunkter Kerne.

**Klassen.** Eine Klasse ist eine abgeschlossene Zentrumsbox (oder eine Vereinigung von Boxen) zusammen mit einem Winkelbereich. Je Halbwinkelintervall prüft der Verifier drei Dinge:

- Der Kern liegt strikt im Elternquadrat.
- Die Hülle ist konservativ.
- Das exakte Minimum der ganzzahligen Ladung über die Box ∩ Hülle wird mit Kleddamags Integer-Sweep bestimmt. Einzige Änderung: Das legale Zentrumspolygon ist das gedrehte Rechteck der Klassenbox (`exact_box.py`). Mit der vollen Box reproduziert der Code geometry() exakt.

**Überdeckungsargumente je Klassentyp:**

- **D4-invariante Klasse** (gebundene Gewichte): Ein Repräsentantenstück genügt, weil jede Platzierung der Klasse D4-äquivalent zu einer im Stück ist. Die Begründung steht je Klasse im Feld `coverage`.
- **Ungebundene Klasse:** alle Winkel mod 90°. Dabei wird θ ∈ [0°, 45°] auf der Originalgeometrie gerechnet und θ ∈ [−45°, 0°) auf dem Spiegelbild x ↦ T − x (Sites und Box gespiegelt).

**Aussage eines Zertifikats.** Aus Σ n_k Γ_k > M folgt: Keine Packung enthält paarweise verschiedene Quadrate, von denen n_k in Klasse k liegen (für alle k). Die übrigen Quadrate tragen Ladung ≥ 0, und die disjunkten Kerne trügen mehr als das Budget.

**Muster-Überdeckung.** Ein ungebundenes Gewichtssystem w liefert exakte Minima Γ für die 9 Standardklassen (4 Ecken, 4 Seiten, Innen; `exact_pool.py`).

- Ein Muster P ist ausgeschlossen, wenn für ein D4-Bild g(P) gilt: Σ_k n_k(g(P)) Γ_k > M. Dann kann nämlich keine Packung mit Muster P existieren; sonst hätte ihr Bild unter g das Muster g(P).
- **Monotonie:** Ist Γ_Seite ≥ Γ_Innen, so bleibt ein Muster ausgeschlossen, wenn man Innenquadrate durch Seitenquadrate ersetzt.

**Prüfer:**

- `verify_classprofile.py`: gebundene Gewichte;
- `verify_untied.py` und `verify_untied2.py`: ungebundene Gewichte, letzterer mit Winkelketten je Klasse;
- `exact_pool.py`: Minima der Standardklassen und Musterabdeckung;
- `verify_box.js`: unabhängige JS-Nachrechnung für gebundene Klassenzertifikate (Kleddamags BigInt-Code mit Boxpolygon).

## 3. Ziele

- **Schritt 1:** Kein Muster mit f ≥ 12 ist realisierbar.
- **Schritt 2a:** Kein Muster mit f ≤ 10 ist realisierbar.
- **Schritt 2b:** Kein Muster mit f = 11 außer dem E1-Muster ist realisierbar. Das E1-Muster hat alle 4 Ecken besetzt, Seitenzahlen (2, 2, 2, 1) bis auf D4 und 6 Innenquadrate.
- **Schritt 2c:** Klassifikation des E1-Musters bis in die SEMI-E1-Umgebung (δ ≤ 3/100 für die 13 Kernquadrate) bzw. in explizit gelistete Restboxen um bekannte Konkurrenzbecken (Übergabe an Schritt 3).

## 4. Numerische Suche (nicht Teil der Beweise)

Die LP-Rechnungen finden nur Gewichte; bewiesen wird ausschließlich durch die exakten Prüfer.

- **Gedeckeltes LP.** Das Schnittebenen-LP min c·w − Σ_{k≥1} n_k G_k (Klasse 0 mit Ladung ≥ 1) ist unbeschränkt, sobald die bisher gezogenen Zeilen keine fraktionale Packung der festen Klassen zulassen. Das gilt insbesondere für Muster, deren Rahmenklassen schon allein unmöglich sind. HiGHS liefert dann keinen optimalen Punkt, und die Iteration pendelt. Deshalb wird das Budget gedeckelt (c·w ≤ cap) und jedes Gewicht beschränkt (w ≤ w_max). Jede Lösung ist dann optimal, und der Zielwert wächst monoton.
- **Frühe Vollprüfung.** Alle fünf Iterationen werden die wahren Klassenminima der aktuellen Gewichte auf den vollen Winkelketten berechnet (Float). Sobald Σ n_k min_k > c·w gilt, wird exportiert und exakt geprüft (`capped_lp.py`, `run_untied_cert6.py`, `cover_driver3.py`).

## 5. Klassen-Branch-and-Bound (`bnb.py`, `bnb_certify.py`)

**Klasse.** Eine Klasse besteht aus
- einer abgeschlossenen Zentrumsbox (rational, bei Seite T),
- einem Abschnitt FULL[k0:k1] der festen Halbwinkelkette FULL = make_intervals(0, THI, 1/6000) (2486 Intervalle),
- einer Vorzeichenmenge ⊂ {+1, −1}.

Sie enthält die Quadrate mit Zentrum in der Box und Orientierung θ ∈ (−45°, 45°] mit tan(|θ|/2) im Kettenabschnitt und passendem Vorzeichen. θ = 0 gehört zu beiden Vorzeichen.

**Knotenaussage.** Eine Packung enthält für jede Klasse k genau n_k Quadrate der Klasse k, alle verschieden.

**Teilung.** Eine Klasse wird in zwei abgeschlossene Hälften geteilt: Box bei einem rationalen Schnitt, Kette bei einem Index oder Vorzeichen in + und −. Die Kinder tragen (j, n − j) Quadrate für j = 0 … n. Ein Quadrat auf der gemeinsamen Grenze wird der ersten Hälfte zugeordnet. Die Kinder überdecken also den Knoten. `bnb_certify.py` spielt jede Teilung exakt nach.

**Blätter** (jeder Ausschluss wird exakt geprüft):
- *Gewichte:* ungebundene ganzzahlige Gewichte mit Σ n_k Γ_k > M. Γ_k ist das exakte Minimum über Box und Kettenabschnitt, je Vorzeichen auf der Original- bzw. der gespiegelten Geometrie.
- *Leer:* Eine Klasse mit n ≥ 1 hat für keinen Winkel ein legales Zentrum. Die Box verfehlt [r, T − r]² für den konservativen Hüllradius r des ersten Kettenintervalls. Die Radien wachsen mit dem Winkel, also ist dies der kleinste.
- *Überlappung:* Lemma C.
- *Rest:* Diese Blätter werden ausdrücklich aufgelistet.

**Lemma C (erzwungene Überlappung).**
1. Zwei abgeschlossene Einheitsquadrate haben genau dann disjunktes Inneres, wenn für eine Kantennormale n eines der beiden Quadrate |(c₂ − c₁)·n| ≥ h₁(n) + h₂(n) gilt.
   - Die halbe Breite von Q_i in Richtung n = (cos φ, sin φ) ist h_i(n) = (|cos(φ − θ_i)| + |sin(φ − θ_i)|)/2.
   - Das ist der Trennungssatz für konvexe Polygone: Die Kanten der Minkowski-Differenz sind parallel zu Kanten von Q₁ oder Q₂.
   - Für eine eigene Kantennormale ist h = 1/2.
2. `pair_overlap.py` schätzt für beide Normalenfamilien sup(|d·n| − 1/2 − h_andere) über das ganze Parameterprodukt nach oben ab: Zentrumsboxen und Winkelbereiche beider Klassen, unabhängig voneinander.
   - Gerechnet wird mit exakter rationaler Intervallarithmetik.
   - cos und sin gehen über cos = (1 − t²)/(1 + t²) und sin = 2t/(1 + t²) ein; beide sind auf [0°; 45,0007°] monoton.
   - Außerdem gilt stets |cos| + |sin| ≥ 1.
3. Sind beide Schranken < 0, so überlappen je zwei Quadrate der beiden Klassen. Bei n ≥ 2 gilt dasselbe für zwei Quadrate derselben Klasse. ∎

## 6. Schnelle exakte Geometrie (`exact_box.geometry_box_fast`)

Die Variante unterscheidet sich von `geometry_box` nur in zwei Punkten:
- Koordinaten werden nur für Punkte berechnet, die Gewicht tragen, direkt oder in einer gewichteten Regel. Andere Punkte erzeugen ohnehin kein Rechteck.
- Rechtecke, die die abgeschlossene Bounding-Box des legalen Polygons verfehlen, werden weggelassen.

**Warum das Minimum gleich bleibt.** Solche Rechtecke überdecken keine abgefragte Zelle. Ihre Bruchstellen liegen außerhalb der abgefragten Streifen. Wo sie in y innerhalb liegen, ändert sich über sie hinweg die Überdeckung durch die verbleibenden Rechtecke nicht. Die Zellwerte der Abfrage sind also identisch.

**Validierung.** Zufallsfälle gegen die Originalroutine, siehe `validate_fast.py`, bisher 0 Abweichungen. Endgültige Nachrechnungen werden zusätzlich mit der Originalroutine gefahren (`EXACT_FAST=0`).

## 7. Unabhängige Nachrechnung ungebundener Zertifikate (`verify_untied.js`)

**Warum das Budget allein aus der Kombinatorik folgt.** Die Gültigkeit hängt nicht von der konkreten Lage der Sites ab:
- Ein Site liegt in höchstens einem der disjunkten Kerne. Die Kerne sind strikt im Quadrat, und zwei Quadrate haben disjunktes Inneres.
- Eine Schwellenregel mit Koeffizienten a_i und Schwelle k feuert in höchstens ⌊Σa/k⌋ disjunkten Kernen.
- Eine Regel mit einer paarweise schneidenden Familie von Gewinnermasken feuert in höchstens einem Kern.

**Eingabeformat.** Das Zertifikat beschreibt sich deshalb selbst:
- die Sites mit Koordinaten und Gewicht;
- die Regeln mit Site-Mengen, Koeffizienten, Schwelle bzw. Masken und Gewicht;
- die Klassen mit Box und Winkelketten je Spiegelzustand.

**Rechnung.** `verify_untied.js` berechnet daraus unabhängig vom Python-Code:
- das Budget;
- die Möbius-Entwicklung der Regeln;
- die exakte Geometrie und den Integer-Sweep nach Kleddamags JavaScript-Verifier.

Der Konverter `to_js_untied.py` liest nur die Gewichte und Kleddamags Grundstruktur. Ein Fehler darin würde sich als Abweichung von Budget oder Minima zeigen.

**Abgleich** (`js_pool_check.sh`):
- `u12_none_2244`: Musterzertifikat, identische 5 Klassenminima und identischer Überschuss 1861340923.
- `u12_BLBR_2323`: alle 9 Standardklassen-Minima und das Budget identisch mit `exact_pool.py`.

## 8. Übergabe an SEMI-E1: Skalierung beachten

SEMI-E1 (Astra, EXTERN; `S1/s13-semi/tex/semi_e1.tex`) misst den Kartenabstand δ(P) einer Packung **im eigenen Container, ohne Umskalierung**.
- **Maß:** Sup-Norm über die 13 Kernquadrate {0,1,3,5,6,7,8,10,11,12,14,15,16}. Zentren gehen in Längeneinheiten ein, Winkel mod π/2 im Bogenmaß; minimiert wird über g ∈ D4 und injektive Labellings.
- **Aussage:** Jede Packung mit 0 < δ(P) ≤ 3/100 hat L − U > 0,006·δ(P). Für δ = 0 liegt P in der Gleichheitsfamilie.

Der Klassen-B&B arbeitet dagegen mit der auf Seite T skalierten Packung P_T. Die Zentren werden dabei um die Containermitte mit λ = T/L ≥ 1 gestreckt; die Mitte bleibt fest. Die Umrechnung verläuft so:

1. Für die ursprüngliche Packung P gilt δ(P) ≤ δ(P_T) + (1 − L/T)·max_i |c_i − Mitte|∞.
2. Der zweite Term ist höchstens (1 − L/T)·2,34.
3. Eine Restbox mit δ(P_T) ≤ δ_res erledigt also nur Längen L ≥ T·(1 − (3/100 − δ_res)/2,34).
4. Kleinere L brauchen einen eigenen Ausschluss, z. B. denselben Klassen-B&B bei einer kleineren Zielseite T′ < U, bei der E1 nicht passt.

Diese Bedingung gehört zur Definition des Ziels von Schritt 2c.
