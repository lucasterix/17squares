# Gemeinsamer Abstand zweier Wandquadrate unter einem Innenquadrat

**BEWIESEN.** Der Satz ist eine notwendige geometrische Bedingung dreier
Einheitsquadrate; seine Verwendung auf endlichen Poseboxen setzt deren
gültige Überdeckung separat voraus. Er schließt allein keinen Testknoten.

Man drehe die betrachtete Wand auf y=0 und spiegle gegebenenfalls x. Das
Innenquadrat R habe Halbwinkeltangens u in [0,sqrt(2)-1]. Schreibe
D=1+u², C=1-u², S=2u, U=(C,S), V=(-S,C).
Für die Wandquadrate A und B verwende die entsprechenden Größen D_A,
C_A,S_A bzw. D_B,C_B,S_B. Ihre Winkelintervalle dürfen das Vorzeichen
nicht wechseln; Endpunkt null ist erlaubt. H_A=(C_A+|S_A|)/2 und analog
H_B. Die Wandbedingungen ergeben y_A D_A>=H_A und y_B D_B>=H_B.

**Trennhypothesen.** Durch separate vollständige Tests der acht
Seitennormalen sei nachgewiesen, dass A/R ausschließlich in Richtung -U
von R und B/R ausschließlich in Richtung -V von R getrennt sein können.
Die Richtungen sind unnormierte Normalen; ihre Norm ist D>0. Für jeden
Vertex v_A=(sigma_A(C_A,S_A)+tau_A(-S_A,C_A))/2 gilt dann notwendig

    P_A = D_A [U·(R-A)-D/2] + U·v_A >= 0.

Analog gilt für jeden Vertex von B

    P_B = D_B [V·(R-B)-D/2] + V·v_B >= 0.

Diese vier Bedingungen pro Richtung erfassen, dass das gesamte andere
Quadrat außerhalb der jeweiligen tragenden Geraden liegt. Sie folgen
direkt aus der Trennung konvexer Quadrate durch eine Seitennormale.

Die folgende Summe hat ausschließlich nichtnegative Multiplikatoren:

    K = S D_B P_A + C D_A P_B
        + S² D_B (y_A D_A-H_A)
        + C² D_A (y_B D_B-H_B) >= 0.

Weil S²+C²=D², verschwinden x_R, y_A und y_B identisch. Es bleibt

    K = D_A D_B [D² y_R + SC (x_B-x_A)-D(S+C)/2]
        - S² D_B H_A - C² D_A H_B
        + S D_B U·v_A + C D_A V·v_B.

Somit enthält die Summe die tatsächliche gemeinsame Lagekopplung. Die
Einzelpaarbedingungen erlauben jeweils unterschiedliche Innenzentren;
hier muss dasselbe Innenzentrum beide Kontakte erfüllen.

**Posebox-Test.** Auf den genannten Winkelbereichen sind die
Koeffizienten von y_R und x_B-x_A nichtnegativ. Man darf daher y_R durch
seine obere Boxgrenze und x_B-x_A durch x_B,oben-x_A,unten ersetzen. Für
jedes der 16 Vertexpaare entsteht ein Polynom höchstens vom Grad vier
in u und zwei in u_A,u_B. Seine 45 Tensor-Bernstein-Koeffizienten
begrenzen es nach oben. Ist für ein Vertexpaar ihr Maximum strikt
negativ, widerspricht dies K>=0. Die drei gesamten Poseboxen sind damit
unmöglich. Alle übrigen sieben Trennrichtungen je Wandquadrat sind
separat durch den rationalen Paartest aus
BERNSTEIN_PAARKONFLIKT_BEWEIS.md zu verwerfen; eine numerisch beobachtete
Kontaktfolge genügt nicht.

**Folgerung für ein notwendiges Belegungsmodell.** Für die drei
verschiedenen Posevariablen gilt x_A+x_B+x_R<=2, beziehungsweise die
Boolesche Klausel ¬x_A∨¬x_B∨¬x_R. Die Gültigkeit ist geometrisch und
unabhängig von Ladungsgewichten. Mehrere Verbote können zusammen mit
einer vollständigen Poseüberdeckung benutzt werden. Ein endlicher
NUMERISCHER Pilot oder einzelne exakt geprüfte Verbote sind weiterhin
kein Ganzknotenabschluss.

**Kontrollfall.** Bei achsenparallelen Wandquadraten und θ_R=45° wird
die Bedingung y_R+(x_B-x_A)/2 >= (3+sqrt(2))/2. Dieser Spezialfall dient
nur der Lesbarkeit; implementierte Nachweise verwenden rationale
Halbwinkeltangenten und die vollständige Polynomidentität oben.

## Allgemeine Boxvariante

**BEWIESEN.** A und B dürfen beliebige Quadrat-Posen sein. Anstelle der
Wandzeilen benutze man D_A(y_A-l_A)>=0 und D_B(y_B-l_B)>=0, wobei l_A
und l_B die unteren y-Grenzen ihrer transformierten Poseboxen sind.
Die Multiplikatoren S²D_B und C²D_A bleiben nichtnegativ und die drei
Zentrumskoordinaten verschwinden unverändert. Im reduzierten Polynom
wird deshalb H_A durch l_A D_A und H_B durch l_B D_B ersetzt. Alle
übrigen Trennhypothesen und die 45-Koeffizienten-Prüfung gelten identisch.
Die Zertifikate markieren diesen Zweig ausdrücklich mit box_lower=true;
beide Prüfer rekonstruieren seine Boxfaktoren aus der gebundenen Quelle.
Es wird keine Wand- oder Klassenannahme für diese Variante benötigt.
