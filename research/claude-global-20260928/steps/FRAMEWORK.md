# Rahmen-Schritte 1 und 2: mathematischer Rahmen

Stand: in Arbeit. Dieses Dokument fixiert Definitionen, Lemmata und die Semantik der Zertifikate. Die Ergebnisse stehen in `STATUS.md`.

## 0. Setting und Skalierung

- Eine **Packung** in [0, L]² besteht aus 17 abgeschlossenen Einheitsquadraten mit paarweise disjunktem Inneren; Randkontakt ist erlaubt, Drehungen sind frei.
- T = 4675530093604551/10¹⁵ ist U, auf 10⁻¹⁵ aufgerundet.
- Nach Kleddamag existiert für L ≤ 4,66001 keine Packung. Alle Aussagen betreffen daher 4,66001 < L ≤ T.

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
