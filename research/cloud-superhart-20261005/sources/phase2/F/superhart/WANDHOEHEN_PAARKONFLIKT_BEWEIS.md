# Paar-Ausschluss mit gekoppelten Behälter- und Winkelbedingungen

**BEWIESEN.** Alle Voraussetzungen sind äußere Poseboxen, volle
Einheitsquadrate und Behältereinschluss in [0,T]^2.

Für eine gerichtete Seitennormale N=(N_x,N_y) des Besitzerquadrats o
muss für jeden Vertex v des anderen Quadrats a notwendig gelten

    P = [N_x(x_a−x_o)+N_y(y_a−y_o)−D_o/2]D_a + N dot v >= 0.

Die unnormierten Winkelfunktionen sind D=1+t², C=1−t², S=2t. Die
anderen Vertexzähler enthalten C_a,S_a und den Faktor 1/2.
Auf einem fest vorzeichenbehafteten Winkelintervall mit |t|<1/2 haben
die beiden Normalenkomponenten festes Vorzeichen (Null ist erlaubt).
Daher ersetzen geeignete obere bzw. untere Zentrumsgrenzen die
Zentrumskoordinaten durch eine obere Schranke für P.

Neben den konstanten Posegrenzen gelten für beide Koordinaten die
winkelabhängigen Grenzen h(t) und T−h(t), mit
h(t)=H(t)/D(t), H=(C+|S|)/2. Jede einzelne gewählte Grenze ist gültig.
Eine numerische Auswahl des voraussichtlich schärferen Grenztyps ist
keine Beweisvoraussetzung; der Prüfer setzt den gespeicherten Grenztyp
neu ein.

Schreibe jede verwendete Grenze als m+k H/D, k=0,+1 oder −1. Nach
Multiplikation mit D_o>0 entsteht das Polynom

    -D_o² D_a/2 + D_o N dot v
    + D_o N_x D_a (m_xa−m_xo)
    + D_o N_y D_a (m_ya−m_yo)
    + D_o (k_xa N_x+k_ya N_y) H_a
    - D_a (k_xo N_x+k_yo N_y) H_o.

Es hat Grad höchstens vier im Besitzerwinkel und zwei im anderen
Winkel. Sind seine 15 Tensor-Bernstein-Koeffizienten strikt negativ,
ist P<0 im ganzen Winkelrechteck. Die geprüfte Richtung kann die
Quadrate also nicht trennen. Dies wird separat für sämtliche acht
gerichteten Seitennormalen durchgeführt, pro Richtung genügt ein
Vertex. Somit ist kein Paar getrennter Quadrate in den zwei ganzen
Poseboxen vorhanden: Die beiden Posen dürfen nicht gemeinsam
besetzt sein.

Zertifikatstyp `unit_wall_tensor_pair_conflicts_v1`: T, Domänenpfad
mit SHA-256, Paarindizes, pro Richtung Nummer, Vertex, vier gewählte
Grenztypen (Besitzer-x, anderer-x, Besitzer-y, anderer-y) und die
strikt negative rationale Bernstein-Obergrenze. Der Float-Vorfilter
bestätigt diese Bedingung nicht exakt. Erst die vollständige rationale
Prüfung aller acht Richtungen erlaubt den geometrischen Ausschluss.

Ein solches Paarlemma ist ein lokaler geometrischer Ausschluss.
Globale Poseüberdeckung, vollständige endliche Ausschlussüberdeckung
und Baum-Replay bleiben gesonderte Beweisaufgaben.
