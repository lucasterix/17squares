# BEWIESEN: einseitige Eckrotation und chirale Kontakt-Normalform

## Der gültige einseitige Rotationssatz

Ein Eckquadrat Q liege in der linken unteren Ecke mit Zentrum
(h(θ),y), h(θ)≤y≤4/5, und **positiver** Neigung θ,
0≤u=tan(θ/2)≤9/50. Dann darf es durch ein achsenparalleles Einheitsquadrat
mit Zentrum (1/2,y−α) ersetzt werden, wobei α=h(θ)−1/2.
Die anderen Einheitsquadrate einer Packung bleiben unverändert. Das neue
Quadrat liegt weiter im Behälter und in derselben Eckklasse, denn
1/2≤y−α≤4/5.

Die Voraussetzung der positiven Neigung mit linkem Wandkontakt ist wesentlich.
Der Satz wird nicht für negative Neigung mit linkem Kontakt behauptet.
Diagonale Koordinatenspiegelung liefert den äquivalenten gültigen Fall
negativer Neigung mit unterem Wandkontakt.

## Äußeres Gebiet eines möglichen neuen Treffers

Ein anderes Quadrat R habe Neigung φ∈[−π/4,π/4], Zentrum z, und sei im
Behälter enthalten. Setze C=cos θ, S=sin θ, c=cos|φ|, s=sin|φ|,
H₀=(1+c+s)/2, g=(c+s−1)/2. Wenn R den Innenraum des neuen Achsenquadrats
trifft, liegt d=z−(1/2,y−α) im Inneren des Minkowski-Polygons aus
Achsenquadrat und R. Insbesondere |d_x|,|d_y|<H₀ und jede gerichtete
R-Normale projiziert strikt unter H₀. Wandeinschluss liefert außerdem
d_x≥g und d_y≥g−3/10+α. Die Zentrendifferenz zum alten Q ist
e=d−α(1,1).

Die gemeinsame Halbstützweite alter Quadratnormalen ist
H=(1+|cos(θ−φ)|+|sin(θ−φ)|)/2≥1.
Es genügt, alle acht gerichteten Normalen des alten Q und R strikt unter
diese Stützweite einzuschließen.

## Positive Normalen und negative Quadranten

Der obere rechte Eckpunkt des neuen Achsenkörpers, aus Sicht des alten
Zentrums, ist p=(1/2−α,1/2−α). Für θ>0 liegt er strikt im alten Q:

u_Q·p=(C+S)(1/2−α)=1/2−2α²<1/2,
|v_Q·p|≤(C+S)(1/2−α)<1/2.

Deshalb ist für jede Normale mit zwei nichtnegativen Komponenten die
Stützweite des verschobenen Achsenkörpers kleiner als diejenige von Q.
Addiert man den R-Körper, erhält man sofort die strikte Unterschreitung der
alten Minkowski-Stützweite. Dies behandelt die positive Q-Normale und die
positive R-Normale. Bei θ=0 ist der Ersatz identisch und bedarf keines
weiteren Arguments.

Negative Quadrantnormalen projizieren höchstens 9/20<1, weil e_x,e_y≥−3/10
aus den ursprünglichen Behälter- und Eckkoordinaten folgt.

## Die gemischten Q-Normalen

Für (−S,C) gilt

(−S,C)·e < C(H₀−α)+S(α−g) ≤ H.

Die erste Ungleichung ist wegen d_y<H₀ und C>0 strikt, auch wenn die
zweite nur nichtstreng ist. Die letzte Ungleichung wird durch die rationalen
Winkelpolynome vollständig bewiesen: bei φ≥0 getrennt nach
tan(|φ|/2)≤u und ≥u; bei φ<0 auf dem ganzen Rechteck.

Für (S,−C) gilt durch die untere Wandkoordinate

(S,−C)·e < S(H₀−α)+C(3/10−g)
             ≤ (7/20)(5/4)+3/10 = 59/80 < 1 ≤ H.

Hier S≤7/20, H₀≤5/4, α,g≥0 und C≤1. Die S-Schranke folgt exakt aus
7+7u²−40u>0 auf u∈[0,9/50].

## Die gemischten R-Normalen

**φ≥0:** Die Normale (−s,c) hat die obere Schranke
c(H₀−α)+s(α−g)≤H. Auch diese Differenz wird auf den zwei vollständigen
Winkelrechtecken rational bewiesen. Wegen d_y<H₀ ist die tatsächliche
Projektion strikt kleiner. Für (s,−c) genügt die einvariable Schranke
sH₀+c(3/10−g)≤19/20<1≤H.

**φ<0:** Für (c,−s) wird r=tan(|φ|/2) bei r₀=44/125 getrennt.
Bei r≤r₀ benutzt man die tatsächliche Minkowski-Normale des neuen Körpers:

(c,−s)·e < H₀−α(c−s) ≤ H.

Die zweite Ungleichung hat die exakte Differenz
H−[H₀−α(c−s)] = S[c(1−u)−s].
Nach Multiplikation mit 1+r² ist der zweite Faktor mindestens
(1−r₀²)(1−9/50)−2r₀=11249/781250>0. Bei θ>0 ist S>0.
Bei r≥r₀ verwendet man stattdessen die Rechteckschranke

(c,−s)·e < c(H₀−α)+s(3/10−g)
              ≤ cH₀+s(3/10−g) ≤ 1 ≤ H.

Diese einvariable Ungleichung wird auf [44/125,20711/50000] exakt geprüft.
Die verbleibende Normale (−c,s) hat die Schranke

(−c,s)·e < s(H₀−α)+c(α−g)
              = sH₀−cg+(c−s)α ≤ 3/4+3/20=9/10<1.

Hier sH₀−cg≤3/4 ist die dritte rationale einvariable Prüfung;
α≤u−u²≤(9/50)(41/50)<3/20 und c−s≤1.

Damit sind sämtliche acht alten Trennachsen ausgeschlossen. R würde also
den Innenraum des alten Q treffen, im Widerspruch zur ursprünglichen Packung.
Der einseitige Ersatz ist zulässig.

## Exakter Rechenanteil

Die fünf zweivariablen Differenzen werden mit
(1+u²)²(1+r²)²>0 multipliziert. Die drei einvariablen Differenzen werden mit
(1+r²)²>0 multipliziert. Alle Bernsteinkoeffizienten sind nichtnegativ auf
den vollständigen parametrisierten Rechtecken. Die strikten tatsächlichen
Ungleichungen stammen aus der angenommenen Innenüberlappung, wie oben
ausgewiesen; eine rein nichtstrenge Koeffizientenprüfung genügt daher.

**VERIFIZIERT-EXAKT:** `data/corner_good_roll.json`, SHA-256
`e6d39a74832589348a2ac97340ee6e458b2b6d6a1464997a5bcd8f13c9d3dc8e`,
besteht Python und unabhängigen BigInt-Replay. Sechs Vollbereichsblätter,
keine Teilung, kein offenes Blatt. Werkzeuge:
`corner_good_roll_cert.py`, `verify_corner_good_roll.js`.

## Vollständige chirale Eck-Normalform

Nach den zuvor bewiesenen Begradigungs- und Wandkontaktoperationen liegt
jede Ecke im kleinen Winkelband und berührt mindestens eine Wand. Man
wendet den gültigen einseitigen Rotationssatz an jedem günstigen Kontakt an:
positive lokale Neigung mit linker Wand oder negative lokale Neigung mit
unterer Wand. Danach sind nur folgende Stellungen erforderlich:

- lokale positive Neigung: unterer Wandkontakt;
- lokale negative Neigung: linker Wandkontakt;
- Neigung null: mindestens einer der beiden Wandkontakte.

Die jeweils günstigen geneigten Stellungen wurden in Achsenstellungen
derselben Ecke verwandelt. Jede Operation erhält die übrige Packung und
die Profilanzahlen. Eine universelle Drehung des ungünstigen Kontakts wird
nicht verwendet.

Für andere physische Ecken definiert man lokale Koordinaten durch die beiden
Abstände zu ihren Eckwänden. In der rechts unteren und links oberen Ecke
kehrt diese Spiegelung das tatsächliche Winkelvorzeichen um; rechts oben
bleibt es erhalten. Dieses Vorzeichen ist gemeinsam mit der physischen
Eckrolle zu speichern. Unabhängiges Umfalten einer Eckpose in einem gemeinsamen
Konfliktmodell würde die chirale Information verlieren und ist unzulässig.

Die Normalform verlangt in einem neuen Baumblatt ausdrücklich den vollständigen
vorgeschalteten Existenzerhalt des ursprünglichen Profils. Die einzelnen
Polynomzertifikate sind geometrische Komponenten, keine Ganztbaumzertifikate.
