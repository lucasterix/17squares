# Neigungsabhängige Kapazität eines Wandstreifens

**BEWIESEN.** Sei L≤T=4675530093604551/10^15. Betrachte Einheitsquadrate,
deren Mittelpunkte im unteren Wandstreifen y≤4/5 liegen. Ihre gefalteten
Halbwinkelparameter erfüllen entweder |t|≤1/100 (Typ N) oder
2/5≤|t|≤21/50 (Typ H). Dann gilt

**2 n_N + 3 n_H ≤ 9.**

Dies gilt durch gemeinsame D4-Abbildung ebenso für jede andere Wand. Quadrate
mit mittleren Neigungen werden in dieser Ungleichung nicht gezählt.
Die Aussage setzt keine gemeinsame Neigung, Wandkontakte, Lageordnung oder
Nähe zu einer Referenzkonfiguration voraus.

## Stützabstände

Eine Trennachse zweier nicht überlappender Einheitsquadrate kann als Einheits-
normalenvektor w einer ihrer Kanten gewählt werden. Mit δ als Unterschied der
Mittelpunkte gilt w·δ≥1: Das eigene Quadrat hat Halbstützbreite 1/2; die andere
Halbstützbreite ist mindestens 1/2. Für ein N/H-Paar gilt sogar w·δ≥6/5.

Für die letzte Aussage ist der absolute relative Halbwinkelparameter zwischen
1950/5021 und 2150/4979, also zwischen 1/3 und 1/2. Dort gilt
(cos δ+|sin δ|)/2≥7/10, denn nach positivem Nennermultiplikation ist
−2(3t−1)(2t−1)≥0. Daher ist die Summe der Halbstützbreiten mindestens
1/2+7/10=6/5.

Typ N hat Halbhöhe mindestens 1/2; eine nahezu horizontale Kantennormale hat
|w_y|≤1/50. Die andere, nahezu vertikale Normale hat |w_x|≤1/50. Sie kann
für L<5 kein Paar im Wandstreifen trennen, weil
w·δ≤L/50+3/10<2/5<1.

Typ H hat Halbhöhe mindestens 41/58, und beide Komponenten jeder Kantennormale
haben Betrag höchstens 21/29. Die Halbhöhenabschätzung ist äquivalent zu
−2(5t−2)(7t−3)≥0 auf [2/5,21/50]. Die Kosinusabschätzung folgt aus
50t²−8≥0. Für den Sinus genügen t≤21/50 und t²≥4/25, denn
58t≤609/25=21(1+4/25). Vorzeichen ändern diese Betragsaussagen nicht.

Ordne die Mittelpunkte nach x. Für benachbarte Quadrate ergeben sich folgende
untere x-Abstände, unabhängig von der gewählten möglichen Trennachse:

- N/N: mindestens 1−(1/50)(3/10)=497/500.
- N/H: mindestens 6/5−(1/50)(3/10)=597/500 für eine N-Normale;
  eine H-Normale ergibt sogar (6/5)(29/21)−3/10=19/14.
- H/H: mindestens 29/21−(4/5−41/58)=7843/6090.

Die Behälterwände liefern zusätzlich links und rechts die jeweiligen
Halbhöhen als x-Abstand: mindestens 1/2 für N, mindestens 41/58 für H.
Bei L≥5 wären alle folgenden unteren Schranken ohnehin erfüllt.

## Vier Quadrate mit mindestens zwei hohen Neigungen sind unmöglich

Für die sechs möglichen Folgen von zwei N und zwei H ergibt die kleinste
untere L-Schranke die Folge N,H,H,N:

L≥1+2(597/500)+7843/6090 > T.

Die anderen Folgen N,N,H,H / H,H,N,N, N,H,N,H / H,N,H,N und H,N,N,H
haben größere Schranken. Für drei H und ein N genügt die kleinere der beiden
Folgenklassen N,H,H,H und H,N,H,H; auch sie ist strikt größer als T.
Vier H benötigen mindestens 2(41/58)+3(7843/6090)>T.
Alle Vergleiche sind rationale Vergleiche, keine gerundeten Winkelauswertungen.

## Insgesamt höchstens vier ausgewählte Wandquadrate

Jedes Einheitsquadrat enthält eine offene Kreisscheibe vom Radius 1/2.
Nichtüberlappung gibt daher Mittelpunktabstand ≥1. Im Wandstreifen liegen alle
Mittelpunkte zwischen y=1/2 und y=4/5; ihr y-Abstand ist höchstens 3/10.
Der x-Abstand benachbarter Mittelpunkte ist daher mindestens sqrt(91/100),
strikt größer als 19/20. Fünf Quadrate erfordern folglich
L>1+4(19/20)=24/5>T. Also n_N+n_H≤4.

Wenn n_H≤1, folgt 2n_N+3n_H=2(n_N+n_H)+n_H≤9.
Wenn n_H≥2, sind wegen des Vierer-Ausschlusses höchstens drei ausgewählte
Quadrate möglich; daher 2n_N+3n_H≤3(n_N+n_H)≤9.

## Zertifikat und Geltungsbereich

`wall_mixed_tilt_constants_v1` rekonstruiert die rationalen Stütz- und
Abstandskonstanten sowie jede Folge von vier Typen mit mindestens zwei H.
`wall_mixed_tilt_capacity_v1` ist ein freies geometrisches Ausschlussblatt:
Die vollständigen rationalen Poseboxen ausgewählter Quadrate müssen im selben
Wandstreifen liegen und ihre ganzen Winkelintervalle in N beziehungsweise H.
Nur wenn ihr exakt rekonstruierter gewichteter Zählwert strikt größer als 9
ist, ist der Unterkasten ausgeschlossen. Beide Sprachen prüfen alle Eingänge,
SHA-Bindungen, Typgrenzen, Wandzuordnungen und rationale Vergleichswerte frisch.
Das ist zunächst ein lokales Blatt beziehungsweise eine bewiesene LP-Zeile;
ein ganzer Klassenknoten benötigt weiterhin seine vollständige Überdeckung.
