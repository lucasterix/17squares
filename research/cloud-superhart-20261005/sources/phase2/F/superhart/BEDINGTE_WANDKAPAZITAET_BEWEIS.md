# Bedingte Kapazität einer physischen Wand

**BEWIESEN, unter den ausdrücklich genannten Domänen- und Konfliktvoraussetzungen.**
Sei W eine endliche Posemenge einer physischen Wand. Jedes tatsächlich dort
zugeordnete Quadrat erhält genau eine Pose aus W. Die Wand hat unabhängig
von den anderen Quadraten Kapazität höchstens zwei, wie im vorhandenen
Wandstreifensatz. Sei j eine Pose außerhalb W. Der Konfliktgraph darf eine
Kante nur enthalten, wenn beide vollständigen kontinuierlichen Posegebiete
keine zwei nicht überlappenden Einheitsquadrate zulassen.

Betrachte die mit j verträglichen Posen C_j={v in W: (j,v) keine Kante}.
Ist C_j leer, setze r_j=0. Sind alle verschiedenen Posen von C_j durch
Konfliktkanten verbunden, setze r_j=1. Anderenfalls wird ausschließlich die
bereits bewiesene grobe Schranke r_j=2 verwendet. Dann gilt notwendig

    Sum_(v in W) x_v + (2-r_j) x_j <= 2.

Beweis: Für x_j=0 gilt die unbedingte Wandkapazität. Für x_j=1 dürfen nur
Posen aus C_j besetzt sein; diese enthalten höchstens r_j Quadrate. Die
beiden Fälle ergeben die angegebene lineare Ungleichung. Dabei sind x_v
ganze Belegungsindikatoren. Dass jede Pose höchstens ein Quadrat enthalten
kann, folgt aus dem bereits verwendeten Inkreis-/Zentrumsdurchmesserlemma.
Es wird keine Kapazität aus der räumlichen Hülle einer beliebigen Gruppe
abgeleitet.

**NUMERISCH bis zum vollständigen Konfliktreplay:** Der Pilot verwendet den
vorhandenen Float-Konfliktgraphen und prüft jede behauptete Clique direkt.
Seine Zeilen sind Suchdaten. Ein exaktes Blatt müsste sowohl die Gültigkeit
aller zugrunde liegenden Domänen als auch die betreffenden Kanten und die
vollständige physische Wandzuordnung prüfen. Keine dieser Voraussetzungen
wird aus einem offenen numerischen Modell als bewiesen angenommen.
