# Gemeinsame Zweierbelegung einer physischen Wand

**BEWIESEN unter der gültigen Poseüberdeckung und gültigen Konfliktkanten.**
In einem ausdrücklich festgelegten Wandzahlfall liegen genau zwei
Mid-Quadrate an einer Wand W. Jede Pose kann höchstens ein Quadrat enthalten.
Die beiden Quadrate erhalten daher verschiedene Posen u,v in W. Sie dürfen
keine Konfliktkante bilden. Die vollständige Menge E aller verschiedenen
nicht verbotenen Posepaare enthält also die Posezuordnung jeder Packung.
E darf zusätzlich geometrisch unmögliche Paare enthalten; dies ist eine
Relaxation und kann keinen ungültigen Ausschluss erzeugen.

Für jedes Paar e in E führe man eine binäre Variable y_e ein, welche das
einzige gewählte Paar bezeichnet. Dann sind notwendig

    Sum_(e in E) y_e = 1,
    x_v = Sum_(e in E, v in e) y_e       (v in W).

Sei j eine Pose außerhalb W. Ein Paar ist mit j nur dann kompatibel, wenn
beide seiner Posen keine Konfliktkante mit j bilden. Für die kompatible
Teilmenge C_j und ihr Komplement B_j sind daher notwendig

    x_j <= Sum_(e in C_j) y_e,
    x_j + Sum_(e in B_j) y_e <= 1.

Beweis: Die beiden Formen sind wegen Sum y=1 äquivalent. Für x_j=0 folgt
die erste aus y>=0. Für x_j=1 muss das tatsächlich gewählte Paar in C_j
liegen, da beide Wandquadrate mit dem j-Quadrat nicht überlappen dürfen.
Es wird immer dieselbe gemeinsame Paarwahl benutzt, unabhängig davon,
welches andere Quadrat betrachtet wird. Alle Formeln gelten somit für
jede Packung. Ihre kontinuierliche Relaxation x,y in [0,1] ist notwendig.
Unterschiedliche Zweierwände dürfen jeweils eine solche Wahl besitzen;
die x-Variablen koppeln alle Wand- und übrigen Quadratbedingungen.

**Abgrenzung.** Dies ist keine Paarklasse mit einer additiven konstanten
Ladung Γ=2. Die neuen Variablen tragen hier überhaupt keine eigene Ladung.
Sie erzwingen die Korrelation der bisherigen Einzelpose-Ladungen und
Konflikte. Alle zwei Quadrate an der Wand bleiben im ursprünglichen
Klasseninventar genau zweimal gezählt.

**Zertifikatsanforderung:** Vollständige Poseüberdeckung, Kapazität eins
je Pose, physisches Wandzahlprofil und genaue verbotene Kanten sind
Voraussetzungen. Eine numerische Instanz ist NUMERISCH. Ein späterer
exakter Farkas-Schluss braucht nur die endlichen Paarlisten, die verwendeten
Kompatibilitätszeilen und ihre rationalen Ursprungsnachweise. Alle bei der
Erzeugung ausgelassenen Paarverbote müssen einzeln gültig sein; ein bloßes
Float-Feasibility- oder Solver-Interrupt-Ergebnis ersetzt keine Prüfung.
