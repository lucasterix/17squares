# BEWIESEN: stark geneigte Eckquadrate begradigen

## Aussage und Geltungsbereich

Sei ein Einheitsquadrat Q in einem achsenparallelen Quadrat [0,T]² mit T≥1
enthalten. Nach einer gemeinsamen Symmetrie der Behälterecke liege sein Zentrum
in [0,4/5]² und seine kanonische Neigung sei θ∈[0,π/4]. Ist
tan(θ/2)≥9/50, kann Q durch Q₀=[0,1]² ersetzt werden, ohne die Innenräume
anderer Einheitsquadrate einer Packung zu treffen. Andere Quadrate werden dabei
nicht verändert. Die Aussage gilt ebenso für negative Neigungen durch Spiegelung
an der Eckdiagonalen, und an allen vier Ecken durch D4-Symmetrie.

Folglich besitzt jede Packung mit solchen Eckklassen eine Packung mit denselben
Klassenanzahlen, deren Eckquadrate alle tan(|θ|/2)≤9/50 erfüllen. Voraussetzung
für diese Profil-Normalisierung: Die jeweilige Eckklasse enthält die Stellung
mit Zentrum (1/2,1/2), Neigung null, und die übrigen Profilklassen bleiben unter
dem Ersatz unverändert. Insbesondere gilt das für die fünf ursprünglichen
Testprofile mit vollständiger Klasse [0,4/5]² und vollständigem Winkelbereich.
Für enger geteilte Eckklassen ist diese Folgerung nicht automatisch zulässig.

Dies ist eine Existenzaussage nach einer geometrischen Veränderung. Sie sagt
nicht, dass das ursprüngliche geneigte Quadrat selbst im engeren Winkelband lag.

## Reduktion auf acht Trennrichtungen

Ein anderes Einheitsquadrat R habe Neigung φ∈[−π/4,π/4] und Zentrum z. Setze
C=cos θ, S=sin θ, c=cos|φ|, s=sin|φ|,
α=(C+S−1)/2 und β=z_Q−(1/2,1/2). Aus Wandeinschluss folgt
β_x,β_y∈[α,3/10]. Für R folgt z_x,z_y≥(c+s)/2.

Angenommen, R trifft Q₀. Mit d=z−(1/2,1/2),
g=(c+s−1)/2 und H₀=(1+c+s)/2 sind notwendig
g≤d_x,d_y≤H₀. Bei φ≥0 gilt zusätzlich c d_x+s d_y≤H₀;
bei φ≤0 gilt s d_x+c d_y≤H₀. Diese Bedingungen sind äußere
Einschlüsse: Weitere Trennachsen können nur verkleinern, nicht vergrößern.

Für φ≥0 liefert dieses abgeschnittene Rechteck bei positiven Normalen seine
beiden möglichen oberen Stützpunkte (H₀,Y) und (X,H₀), wobei
mit r=tan(|φ|/2)

H₀=(1+r)/(1+r²), X=(1−r)/(1+r²),
Y=r(1+r)/(1+r²), g=r(1−r)/(1+r²).

Bei φ≤0 werden die beiden Koordinaten vertauscht. Bei r=0 fallen die
Formeln korrekt auf das Rechteck zurück. Bei gemischten Vorzeichen genügt
der äußere Rechteckstützwert; eine zusätzliche Annahme über seine Erreichbarkeit
wird nicht benötigt.

Für die vier undirektionalen Quadratnormalen lautet die gemeinsame
Minkowski-Halbstützweite

H=(1+|cos(θ−φ)|+|sin(θ−φ)|)/2.

Die sieben folgenden oberen Projektionsschranken müssen strikt kleiner als H
sein. Die ersten beiden benutzen bei φ≥0 die genannten Stützpunkte:

1. C H₀+S Y−α(C+S),
2. C X+S H₀−α(C+S).

Bei φ≤0 lauten sie stattdessen C Y+S H₀−α(C+S) und
C H₀+S X−α(C+S). Die weiteren fünf Schranken gelten bei beiden Vorzeichen:

3. C(H₀−α)+S(3/10−g),
4. S(H₀−α)+C(3/10−g),
5. H₀−α(c+s),
6. c(H₀−α)+s(3/10−g),
7. s(H₀−α)+c(3/10−g).

Die ersten zwei kontrollieren dieselbe positive Normale von Q mit ihren zwei
Stützpunkten. 3–4 kontrollieren die beiden gerichteten gemischten Normalen
von Q. 5 kontrolliert die positive Normale von R. 6–7 kontrollieren die beiden
gerichteten gemischten Normalen von R. Die verbleibenden zwei negativen
Normalen haben Projektion höchstens (3/10−g)(C+S) beziehungsweise
(3/10−g)(c+s), also höchstens 9/20<1≤H. Damit sind sämtliche acht gerichteten
Trennachsen kontrolliert. Strikte Unterschreitung bedeutet Innenüberlappung von
Q und R nach dem Trennachsensatz für konvexe Polygone.

## Exakte Positivitätsprüfung

Setze u=tan(θ/2), r=tan(|φ|/2),
C=(1−u²)/(1+u²), S=2u/(1+u²), und analog c,s.
Alle sieben Differenzen H−Projektionsschranke werden mit dem strikt positiven
D=(1+u²)²(1+r²)² multipliziert.

Bei φ≥0 werden die beiden Bereiche r≤u und r≥u getrennt, sodass das
Vorzeichen von sin(θ−φ) bekannt ist. Ihre vollständigen parametrisierten
Rechtecke sind r=u v und r=u+(h−u)v mit u∈[9/50,h], v∈[0,1].
Hier h=20711/50000>√2−1. Bei φ≤0 genügt das Rechteck
u∈[9/50,h], r∈[0,h]. Dort wird für cos(θ+|φ|) der vorzeichenbehaftete
Wert als Untergrenze für seinen Absolutwert verwendet. Das vergrößerte rationale
Winkelrechteck bleibt daher gültig, auch wenn seine äußerste Ecke geringfügig
über π/2 liegt. sin(θ+|φ|) ist im ganzen Rechteck nichtnegativ.

`tools/corner_straighten_cert.py` rekonstruiert die 21 rationalen Polynome und
prüft deren Bernstein-Koeffizienten auf diesen drei vollständigen Rechtecken.
Alle Koeffizienten sind strikt positiv; es sind keine Teilungen erforderlich.
Die Konvexhülleneigenschaft der Bernstein-Basis beweist damit die strikten
Ungleichungen auf dem gesamten Bereich.

**VERIFIZIERT-EXAKT:** `data/corner_straighten_018.json`, SHA-256
`346ea22dd03365a09c7eb6700b3d046eba395c073e6129f2137734dec39bc10c`,
besteht Python und den unabhängigen BigInt-Replay
`tools/verify_corner_straighten.js`. Beide rekonstruieren alle Polynome und alle
rationalen Bernstein-Koeffizienten. Drei geschlossene Vollbereichsblätter,
kein offenes Blatt. Dieser geometrische Abschluss ist kein Ganzknotenabschluss.

## Ersatz und Profilkomposition

Würde R das neu eingesetzte Q₀ treffen, dann träfe es nach den bewiesenen
Ungleichungen den Innenraum des alten Q. Das widerspricht der ursprünglichen
Packung. Deshalb ist der Ersatz zulässig. Er bleibt im Behälter und in derselben
Eckklasse. Man ersetzt nacheinander alle Eckquadrate über der Winkelschwelle.
Die universelle Aussage gilt auch für bereits ersetzte andere Quadrate; jeder
Schritt erhält daher die Packung und die Profilanzahlen.

Ein Ladungsabschluss des normalisierten Profils schließt folglich auch das
ursprüngliche Profil aus. Für ein neues Zertifikat des ursprünglichen Knotens
muss diese Normalisierung als expliziter, beweisgebundener vorgeschalteter
Schritt gespeichert und geprüft werden. Das unveränderte alte Baum-Replay
bestätigt eine solche neue Semantik noch nicht.


## Stärkere Grenze, vollständig geprüft

**BEWIESEN / VERIFIZIERT-EXAKT:** Derselbe vollständige Stützpolynombeweis gilt bereits ab tan(|θ|/2)=17/100. `data/corner_straighten_017.json`, SHA-256 `2474c72e48853345e3b7d722c7b23b9e33f8b4851c8d26b63c30ebd42e603883`, besitzt drei geschlossene Vollbereichsblätter und besteht Python sowie unabhängigen BigInt-Replay. Erzeugung 0,160 / Python-Replay 0,151 Prozess-CPU-s. Die früheren Kontakt- und chiralen Ersatzsätze gelten für das größere Intervall bis 9/50, somit auch für die neue kleinere Restneigung.

Vollbereichspiloten ab 3/20, 1/8 und 4/25 schließen mit demselben hinreichenden Schrankenansatz und begrenzter Teilbaumgröße nicht. Ihre offenen Blätter werden weder als geometrische Gegenbeispiele noch als bewiesene zusätzliche Normalform ausgegeben. Ein numerischer Randtest zeigt tatsächlich negative Werte einzelner verwendeter hinreichender Stützschranken. Ohne verbessertes Argument werden diese drei Verstärkungen nicht verwendet.

Bei der Übertragung auf schon normalisierte Posen ist der Existenzerhalt erneut anzuwenden: Die ganze Packung wird bei Bedarf noch einmal verändert. Ein bestimmtes ursprüngliches Posemuster bleibt dabei nicht zwingend erhalten. Die resultierende Packung erfüllt weiterhin sämtliche gültigen globalen Ladungs- und Klassenvoraussetzungen. Erst dann darf die vollständige Vereinigungsdomäne auf |tan(θ/2)|≤17/100 eingeschränkt werden.
