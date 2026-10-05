# BEWIESEN: neigungsabhängiger polygonaler Hohlraumausschluss

## Festes Polygon im gesamten Neigungsband

Ein Einheitsquadrat mit Zentrum null und Halbwinkel t∈[a,b]⊂(−1/2,1/2)
enthält einen festen rationalen konvexen Polygonkern. Setze t₀=(a+b)/2,
e=max(|(a−t₀)/(1+a t₀)|, |(b−t₀)/(1+b t₀)|) und
r=1/[2(1+2e)]. Das um 2 arctan(t₀) gedrehte Quadrat [−r,r]² liegt
in jedem Quadrat dieses Neigungsbands: Die Halbwinkel-Subtraktionsformel und
die Monotonie von (t−t₀)/(1+t t₀) begrenzen die relative Neigung durch e.
Ihre Stützkomponentensumme ist höchstens |cos δ|+|sin δ|≤1+2e.
Der gewählte Radius ergibt deshalb in jeder tatsächlichen Seitenrichtung
Stützweite höchstens 1/2. Alle Drehkoordinaten sind rational,
cos θ₀=(1−t₀²)/(1+t₀²), sin θ₀=2t₀/(1+t₀²).

Zusätzlich enthält jedes Einheitsquadrat die Kreisscheibe vom Radius 1/2.
Die Punkte (±1/2,0), (0,±1/2), (±3/10,±4/10) und
(±4/10,±3/10) liegen in dieser Scheibe. Die konvexe Hülle dieser Punkte
und der vier gedrehten Quadratkernecken ist damit in jedem Quadrat des
vollständigen Neigungsbands enthalten. Die Kernkonstruktion ist ausdrücklich
neigungsabhängig; es wird kein positionsabhängiges Kapazitätsgitter benutzt.

## Garantierte Überschneidungsregion

Seien A und B verschiedene Quadratkopien mit solchen zentralsymmetrischen
Kernen K_A,K_B. Ihre Minkowski-Summe K_A+K_B ist ein rationales konvexes
Polygon. Schreibe seine Facetten als l_j(z)≤v_j. Ist die Zentrendifferenz
in seinem Inneren, überlappen die Inneren der Kerne und daher die der Quadrate.
Dies folgt aus int(K_A+K_B)=int(K_A)+int(K_B) für volle konvexe Körper
und der Zentralsymmetrie. Beide Kerne enthalten offene zweidimensionale Mengen.

Liegt das Zentrum q von B in seiner Lagebox C, so genügt für eine garantierte
Überschneidung an jeder Facette

    l_j(p) ≤ v_j + min_{q∈C} l_j(q) − ε (|l_{jx}|+|l_{jy}|),  ε>0.

Der Boxminimumwert wird an der entsprechenden Ecke exakt berechnet. Für jedes
tatsächliche q∈C folgt l_j(p−q)<v_j, weil die Facettennormalen nicht null sind.
Die so definierte geschlossene Region R_B ist vollständig verboten. Sie gilt
für sämtliche unabhängigen Winkel innerhalb der beiden Neigungsbänder und
sämtliche Zentren von B in C; es werden keine Mittelpunkte als tatsächliche
Quadratstellungen festgehalten.

## Vollständige rationale Lageüberdeckung

Der gesamte Lagekasten von A wird als konvexes Polygon begonnen. Von jedem
noch offenen konvexen Stück P wird R_B abgezogen. Jede Stellung in P\R_B
verletzt eine erste Facettenungleichung strikt. Sie liegt deshalb in einem
Stück mit den vorherigen Facettenungleichungen und der umgekehrten aktuellen
Ungleichung. Für diese Stücke genügen geschlossene äußere Hüllen. Ein Stück
mit lediglich Gleichheit an der verletzten Facette ist für die strikte
Verletzung leer und braucht nicht übernommen zu werden.

Alle Schnittpunkte sind rationale Gerade-Gerade-Schnitte. Die konvexe Hülle
erhält auch Punkte und Strecken. Nach jedem Schritt bleibt jede noch mögliche
Stellung in der Vereinigung der verbleibenden Stücke. Bleibt nach den übrigen
Quadraten kein Stück, existiert kein Zentrum von A und damit keine Packung.
Die Reihenfolge der Nachbarn beeinflusst nur den Umfang des Belegs.

## Zertifikatssemantik

`tilt_core_cavity_v1` enthält n verschiedene Quadratzeilen, T, ihre rationalen
Lage-/Halbwinkelkästen, die Zielzeile, ε>0 und die vollständigen Schnittstufen.
Beide Prüfer rekonstruieren sämtliche Kerne, Minkowski-Hüllen, Facetten,
Boxminima und Schnittpolygone aus den Anfangskästen. Ein Abschluss verlangt
eine leere Restvereinigung; bloße Restflächen- oder Stichprobenwerte genügen nicht.

`tilt_core_angle_cover_v1` zerlegt das Halbwinkelintervall einer Zielzeile
lückenlos in geschlossene rationale Teilintervalle. Ein als ausgeschlossen
markiertes Intervall braucht einen vollständigen Hohlraumausschluss für dieses
Intervall bei den unveränderten übrigen Kästen. Andere Intervalle bleiben offen.
Die Hülle sämtlicher offener Intervalle ist daher eine bewiesene notwendige
Winkelgrenze. Ein partieller Winkelbeleg ist ausdrücklich kein Klassenabschluss.

Zur Zusammensetzung `core_angle_poly_cover_v1` gehören der gebundene
Winkelbeleg und eine vollständig ausgeschlossene Polynomkarte. Deren Kästen
müssen sämtliche ursprünglichen Kästen mit dem verkleinerten Zielwinkel
enthalten. Kontakte dürfen nur als ausdrücklich gespeicherte, exakt identische
Hypothesen zwischen der Elternkarte und der Polynomkarte verwendet werden.
Die Winkelbelege brauchen diese Kontakte nicht und gelten sogar für die freie
Elternbox. Beide Teilprüfungen und ihre SHA-Bindungen sind erforderlich.
Die ersten Winkelzellen sind ausgeschlossen; jede übrige Stellung liegt in
der ausgeschlossenen Polynomkarte. Das beweist die ganze physische Elternkarte.
Für den gebundenen Klassenknoten fehlt weiterhin die endliche D4-Überdeckung.

## Notwendige Lagegrenzen und ihre Zusammensetzung

Der Schnittbeleg darf auch eine nichtleere Restvereinigung liefern. Jede noch
mögliche Stellung des Zielzentrums liegt dann in dieser Vereinigung und damit
in ihrem kleinsten achsenparallelen Außenkasten. Die Koordinatenminima und
-maxima werden über sämtliche rationalen Polygonecken berechnet. Minima dürfen
nach unten, Maxima nach oben auf das Raster mit Nenner 2²⁴ gerundet werden;
der gerundete Kasten wird mit dem bisherigen Kasten geschnitten. Ein solches
Raster dient ausschließlich zur äußeren Darstellung bereits bewiesener
Schranken, nicht als geometrische Kapazitätsannahme.

Diese notwendige Kontraktion darf nacheinander für beliebige Zielquadrate
wiederholt werden. Induktiv enthält der jeweilige Kasten jede hypothetische
Packung im ursprünglichen Kartenkasten: Der vorherige Schritt hat keine solche
Packung entfernt, und der neue Schritt gilt für alle übrigen Quadratstellungen
in ihren aktuellen äußeren Kästen. Eine leere Restvereinigung an irgendeinem
Schritt schließt daher den ganzen ursprünglichen Kasten aus. Eine lediglich
kleinere nichtleere Vereinigung bleibt ein partieller Beleg.

`tilt_core_box_propagation_v1` speichert die ursprünglichen Lage-/Winkelkästen
und eine endliche Liste solcher Schritte. Beide Prüfer rekonstruieren für jeden
Schritt die komplette Polygonrechnung und den gerundeten Außenkasten. Es
werden keine Winkel als tatsächliche Mittelwerte fixiert. Das letzte Feld
`remaining_boxes` muss mit den rekonstruierten Kästen genau übereinstimmen.

`core_box_poly_cover_v1` bindet einen solchen partiellen Lagebeleg und eine
vollständig ausgeschlossene Polynomkarte, deren Anfangsbox alle verbleibenden
Kästen enthält. Die Elternbox des Lagebelegs muss exakt mit der behaupteten
ursprünglichen Karte übereinstimmen. Explizite Kontaktannahmen zwischen Eltern-
und Polynomkarte müssen identisch sein. Die Lagekontraktion selbst verwendet
keine Kontakte und ist daher auch unter diesen Zusatzannahmen gültig. Jede
hypothetische Elternpackung läge nach dem Lagebeleg in der ausgeschlossenen
Polynomkarte; das beweist den vollständigen ursprünglichen Kartenausschluss.
Für ganze Klassenprofile ist danach weiterhin die endliche Bildüberdeckung
erforderlich.
