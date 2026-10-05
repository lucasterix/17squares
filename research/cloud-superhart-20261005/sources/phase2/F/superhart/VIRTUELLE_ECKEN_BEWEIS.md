# Vier virtuelle Eckanker sperren sämtliche Eckpunkt-Posegebiete

## 1. Eck- und Hug-Trigger — BEWIESEN

Setze D₀=4/5, D₁=6/5 und s=999999999/10⁹<1. Der Wandpotential-
Familiensatz gibt für jede physische Wand und ihre beiden Markerpunkte
s und T−s jeweils Kapazität 1 für

`Wandtiefe≤D₁ und |Tangentialzentrum−Marker|<q_(D₁)(α)`.

Es gibt acht solche Regeln. Außerdem gilt für alle Neigungen α

`q_(D₁)(α)>2/5`, `h(α)+q_(D₁)(α)≥1`.

Die zweite Aussage folgt aus der rationalen Identität

`h+q_D−1=t[15−10D+10t−(15+10D)t²+20t³]/[10(1−t⁴)]`.

Der Faktor ist bei D=5/4 auf dem gesamten gepaddeten Winkelintervall
positiv in Bernsteinform; für kleinere D wächst er. Für den Endpunkt
D=5/4 lauten die Potenzkoeffizienten `[5/2,10,−55/2,20]`.
Damit gilt die Aussage auch bei D₁. Die Nenner sind positiv, t≥0.

Ein tatsächliches Eckquadrat hat beide Zentrumskoordinaten zwischen
h(α) und D₀. An beiden angrenzenden Wänden ist die Tiefe höchstens D₁.
Für die passende tangentiale Entfernung zum Wandende gilt

`s−x≤s−h<1−h≤q_(D₁)`, `x−s≤D₀−s<0`.

Es trifft daher **streng** die beiden Markerregeln seiner Ecke. Die
Wahl s<1 ist wesentlich: Bei s=1 könnte ein achsenparalleles Quadrat
einen offenen Trigger nur am Rand berühren.

Ein Hug-Quadrat besitzt nach einer seiner tatsächlichen D4-Zuordnungen
`x∈[4/5,6/5]`, `y∈[h,4/5]`. Die Wandtiefe an beiden angrenzenden
Wänden ist höchstens D₁. An seiner ursprünglichen Wand ist
`|x−s|≤201/1000<2/5<q_(D₁)`; an der benachbarten Wand gilt derselbe
strenge Eckvergleich für y wie oben. Es trifft somit ebenfalls beide
Markerregeln der zugehörigen Ecke. Die Aussage gilt auch für Hug-R
und sämtliche D4-Bilder; individuelle Faltungen werden nur zur
Zuordnung dieses einen Quadrats benutzt, nicht als gemeinsame
Referenz der ganzen Packung.

## 2. Sättigung — BEWIESEN

Sind c Eckquadrate und h Hug-Quadrate als verschiedene Quadrate
zugewiesen und gilt c+h=4, dann tragen diese vier Anker zusammen
mindestens 8 Trigger. Jede der acht Regeln hat Kapazität 1, also kann
in der gesamten Packung höchstens Gesamtladung 8 entstehen.
Folglich trifft **kein anderes Quadrat** irgendeinen dieser Trigger.
Eine mögliche Mehrfachbelegung eines Markers durch zwei Anker würde
bereits die Packung ausschließen. Es wird deshalb keine unbegründete
Zuordnung „Hugs besetzen verschiedene Ecken“ vorausgesetzt.

Für jeden Nicht-Anker gilt notwendig: Für alle vier physischen Wände
und beide Marker ist entweder seine Tiefe größer als D₁ oder seine
tangentiale Markerentfernung mindestens q_(D₁)(α).

Der Satz gilt für c=4,h=0; c=3,h=1; c=2,h=2. Unter den fünf
Testknoten trifft er deshalb Indizes 0,1,2,4. Index 3 besitzt c+h=3
und erhält **keine** solche vollständige Sättigungsfolgerung.

## 3. Klassenverengung ohne Fallverlust — BEWIESEN

Die Vereinigung aller acht verbotenen Posegebiete ist D4-invariant.
Deshalb darf sie aus jedem kanonischen positiven Nicht-Ankerstück
entfernt werden, ohne eine gemeinsame Bildzuordnung zu behaupten.
Eck- und Hug-Klassen bleiben unverändert.

Für jedes vollständige rationale Winkelintervall [a,b] werde eine
streng verkleinerte rationale Untergrenze q_unten für q_(D₁) verwendet
(Wandpotentialbeweis §5). Das geschlossene Rechteck
`Tiefe≤D₁, |Tangentialzentrum−Marker|≤q_unten` ist dann für jedes
Wirkungswinkelpaar dieser Zelle verboten. Alle entsprechenden x-/y-
Ereignisse zerlegen den ursprünglichen Klassenkasten vollständig.
Man behält nur Zellen, deren offene Mitte außerhalb aller verbotenen
Rechtecke liegt, sowie nötige Randüberapproximationen. Die erhaltenen
geschlossenen Kastenstücke enthalten die gesamte tatsächliche
Restdomäne; zusätzliche verbotene Randpunkte dürfen zur Relaxation
mit erhalten bleiben. Der Ladungsminima-Satz für endliche Stück-
vereinigungen aus `ECKENABSTAND_BEWEIS.md` §5 gilt unverändert.

Alte Platzierungszeilen in entfernten Gebieten sind keine notwendigen
Zeilen des verengten LPs und müssen aus dessen Startmenge entfernt
werden. Numerisch erzeugte neue Gewichte sind erst nach vollständigem
exaktem Minima- und Klassenreplay ein Ausschluss.

Dies ist ein globaler Sättigungs- und Verengungssatz. Ganze Knoten
werden allein durch seine Gültigkeit noch nicht geschlossen.
