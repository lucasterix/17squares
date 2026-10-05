# BEWIESEN: Wandkontakt-Normalform und explizites Kontakt-Polynomblatt

## Profilvoraussetzung und Existenzerhalt

Betrachtet wird eine ursprüngliche kanonische Eckklasse mit n Quadraten,
Box [l,u]², 0≤l≤1/2≤u≤4/5, unterer Winkelgrenze k0=0. Nur Klassen,
deren ursprünglicher Kasten diese Voraussetzungen erfüllt, werden normalisiert.
Der vorher bewiesene Begradigungssatz ersetzt Neigungen ab tan(|θ|/2)=17/100
zulässig durch das Quadrat mit Zentrum (1/2,1/2) und Neigung null. Der alte
Kasten und sein Winkelintervall enthalten diese Stellung. Die übrige Packung
bleibt erhalten. Für bereits kleinere Winkelintervalle ist dieser Schritt
entbehrlich.

Im Restband |tan(θ/2)|≤17/100 darf das Zentrum diagonal zur Ecke bewegt
werden, bis mindestens ein Wandkontakt erreicht wird. Der bewiesene
Facettenausschluss in ECK_WANDKONTAKT_BEWEIS.md gilt im größeren Restband
bis 9/50 und damit hier. Beide neuen Koordinaten liegen zwischen 1/2 und
ihren alten Werten; sie bleiben deshalb im ursprünglichen Kasten.

Der bewiesene einseitige Ersatz in ECK_CHIRALER_KONTAKT_BEWEIS.md macht
positive lokale Neigung mit linkem Kontakt achsenparallel, negative lokale
Neigung mit unterem Kontakt ebenso. Auch dabei bleiben beide Koordinaten
zwischen 1/2 und u. Diese Operationen werden einzeln auf alle Eckquadrate
angewandt und erhalten die ganze Packung und alle Klassenanzahlen.

## Vollständige Darstellung durch acht physische Bilder

Es genügen die acht D4-Bilder folgender kanonischer Kontaktpose:

0≤t≤min(k1/6000,17/100), y=h(t), 1/2≤x≤u,
h(t)=(1−t²+2t)/(2(1+t²)).

Positive Restneigung mit unterem Kontakt ist die Grundpose. Negative
Restneigung mit linkem Kontakt ist ihr diagonales Spiegelbild. Bei Neigung
null erfasst die Grundpose unteren Kontakt und die Spiegelung linken Kontakt.
Die ursprüngliche Symmetrie des Kastens ist hier wesentlich: Der gespiegelte
freie Wandabstand bleibt in derselben ursprünglichen Klasse. Die übrigen
Ecken werden durch gemeinsame Koordinatenrotationen dargestellt. Dies sind
Darstellungen vorhandener physischer Posen; die Quadrate einer Packung werden
nicht unabhängig voneinander gespiegelt.

Weil h auf [0,17/100] monoton wächst, darf der kanonische y-Kasten bis h(k1/6000)
verengt werden. Die Ableitung hat das Vorzeichen von 1−2t−t², dessen Minimum
im Intervall positiv ist. Der freie x-Kasten bleibt unverändert.

Bei einer physischen Pose wird der Kontakt durch axis∈{0,1}, m∈{0,T},
kappa∈{1,−1}, sigma∈{1,−1} beschrieben. Unterer Kontakt verlangt m=0,
kappa=1, oberer Kontakt m=T,kappa=−1. sigma bezeichnet das feste Vorzeichen
der physischen Halbwinkelvariablen. Die Kontaktgleichung ist

(z_axis−m)(1+t²)−kappa(1−t²+2 sigma t)/2=0.

Der unabhängige Klassenprüfer rekonstruiert diese Daten für jedes der acht
Bilder. Eine Kontaktkarte ist nur für ihre ausdrücklich gespeicherten Kontakte
gültig; diese müssen mit den normalisierten Klassenbildern übereinstimmen.

## Zertifikatsemantik

Der Typ geometric_contact_poly_farkas_v1 schließt die Menge der Packungen aus,
die zugleich im gespeicherten rationalen Koordinatenkasten liegen und sämtliche
gespeicherten wall_contacts erfüllen. Er behauptet keinen Ausschluss des
uneingeschränkten Kastens. Zwei notwendige Polynomzeilen P≥0 und −P≥0 kodieren
jede Kontaktgleichung. Der Nenner 1+t² ist überall positiv.

Optional contact_substitution=true eliminiert die Kontaktkoordinate direkt.
Für ein Polynom mit maximaler Koordinatenpotenz e wird nach der rationalen
Substitution mit (1+t²)^e multipliziert. Im Kontaktgebiet stimmt das neue
Polynom mit einem positiven Vielfachen des alten überein; sein Vorzeichen ist
daher gleich. Exakt gemeinsame Faktoren 1+t² dürfen anschließend dividiert
werden. Für mehrere Kontaktkoordinaten wird dies nacheinander getan. Diese
Operation ist keine Folgerung allein aus einem äußeren Rechteck.

Python und JS rekonstruieren Polynome, Substitution, positive Divisionen,
Taylor- oder Monomhüllen, alle Trennoptionen und rationalen Farkas-Multiplikatoren
unabhängig. Die Trennachsenüberdeckung und Koordinatenteilung sind die bereits
bewiesenen lokalen Polynomregeln. Ein Kontaktblatt wird erst nach beiden
Replays als VERIFIZIERT-EXAKT geführt. Ein Ganzknotenabschluss verlangt zusätzlich
die vollständige endliche Bildüberdeckung und die vorangestellte Profilnormalisierung.

## Prüfkontrollen

Ein geometrisch realisierbares Kontakt-Einzelquadrat bleibt offen. Ein Kasten,
der die verlangte Kontaktgleichung nicht erfüllen kann, schließt. Beide Prüfer
weisen sieben gezielte unzulässige Änderungen zurück, darunter Entfernen der
Hypothese, Vertauschen zum uneingeschränkten Typ und Verschieben des Zentrums
in einen realisierbaren Kontakt. Protokoll: data/contact_scope_controls.json.

Das alte tbnb_certify kennt diese neue Blattsemantik noch nicht. Ein vollständiger
Baumanschluss muss explizit ergänzt und replayt werden; ein lokaler Replay wird
nicht als alter Baum-Replay ausgegeben.
