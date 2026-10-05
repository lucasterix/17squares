# BEWIESEN: freie Polynomkarte in rational gedrehten Koordinaten

Sei p rational mit 0<p<1/2 und c=(1−p²)/(1+p²), s=2p/(1+p²).
Dann gilt c²+s²=1. Die Abbildung

    X=c(x−T/2)+s(y−T/2), Y=−s(x−T/2)+c(y−T/2)

ist eine gemeinsame Isometrie sämtlicher Zentren. Ihre inverse Darstellung
lautet x=T/2+cX−sY, y=T/2+sX+cY. Für jede ursprüngliche Lagebox wird die
vollständige rationale Intervallhülle ihrer vier Eckbilder verwendet.
Zusätzlich werden die vier ursprünglichen x-/y-Boxbedingungen als lineare
Polynome der neuen Koordinaten erhalten. Damit wird keine zulässige Pose entfernt.

Ein Einheitsquadrat bleibt als Punktmenge unverändert, wenn sein eigener
Winkel um π/2 erhöht wird. Dies ist eine Darstellungsänderung, keine unabhängige
physische Spiegelung oder Änderung einer Quadratpose. Wähle q_i in {0,1} und
schreibe φ=2 atan p. Für den ursprünglichen Halbwinkel t_i gilt nach dieser
Darstellungsänderung und der gemeinsamen Koordinatendrehung:

    q=0: t'_i=(t_i−p)/(1+p t_i),
    q=1: t'_i=(1−p+(1+p)t_i)/(1+p+(p−1)t_i).

Auf den zugelassenen ursprünglichen Halbwinkelintervallen in [−1/2,1/2]
sind beide Nenner strikt positiv; die Ableitungen beider Möbiusabbildungen
sind strikt positiv. Deshalb bilden die exakt berechneten Endpunkte eine
vollständige rationale lokale Winkelhülle. Der Prüfer verlangt darüber hinaus
die neue Winkelhülle in [−1/2,1/2]. Der gewählte q_i-Wert ist gespeichert;
sämtliche Endpunkte und Lageecken werden unabhängig neu berechnet.

Die Paarbedingungen bleiben die acht gerichteten Trennachsen der lokalen
Einheitsquadrate. Eine gemeinsame Isometrie erhält die Paartrennung.
Die Behälterwände werden **mittransformiert**: Für jede der vier lokalen
Quadratecken wird R_φ auf ihren Offset angewandt und die inverse
Zentrumdarstellung eingesetzt. Nach Multiplikation mit 1+(t'_i)²>0 entstehen
die 16 üblichen notwendigen Wandpolynome in den neuen Variablen. Es wird nicht
angenommen, dass der gedrehte Behälter ein achsenparalleles Quadrat ist.

Der Typ `geometric_rotated_poly_farkas_v1` enthält ausschließlich freie
physische Karten, keine Kontakte, Klassenrestriktionen, Kopienordnungen oder
zusätzlichen Winkellemmas. `coordinate_rotation` speichert p, die ursprüngliche
physische Mitte/Radiusfolge und sämtliche q_i. Beide Prüfer verlangen exakt
die unabhängig rekonstruierte lokale Anfangsbox und erzeugen alle
transformierten Wand- und Boxpolynome neu. Für die vollständigen Teilungen und
rationalen Blattobergrenzen gilt die bereits bewiesene Polynomblattsemantik.

Der freie Körper `rotated_poly_cover_v1` bindet die vollständig geschlossene
gedrehte Polynomkarte durch SHA-256 und nennt wieder den ursprünglichen
physischen Kasten. Jede physische Packung darin ergäbe eine lokale Packung in
der vollständig ausgeschlossenen gedrehten Karte. Daher ist der physische
Kasten ausgeschlossen. Nur nach frischem Python- und JS-Replay, mit null
offenen Blättern, darf dieser Körper als freies Produkt- oder D4-Produktblatt
benutzt werden. Eine bloße Drehung oder ein partieller lokaler Baum behauptet
keinen Klassen- oder Wurzelabschluss.
