# Universeller planarer physischer Kontaktkomplex

27.09.2026. Neuer mathematischer Satz mit vollständigem Beweis; keine Solverrechnung, keine globale Untergrenze und keine Laufzeitzusage. Ausgangspunkt: echte lokale Minimierer frei rotierbarer geschlossener Einheitsquadrate in [0,L]², Berührung erlaubt. Für 17 Quadrate und L>4,66001 bestehen keine Sonderfälle eines Nullcontainers.

## Ergebnis und notwendige Korrekturen

**Ja: Jeder lokale Minimierer besitzt einen physisch realisierbaren Gleichgewichtsstress mit höchstens 3n+1 positiven Kontaktwrenches. Dessen Körper–Kontaktpunkt-Inzidenzgraph einschließlich eines äußeren Containerknotens ist planar.** Für n=17 genügen also höchstens 52 positive Wrenches, höchstens 52 verschiedene Kontaktpunkte, höchstens 70 Knoten und höchstens 104 Inzidenzkanten. Ein Wrench bezeichnet hier die zusammengehörige Kraft und ihr Drehmoment auf den beteiligten Körpern.

Zwei Korrekturen sind wesentlich:

1. Nicht jede vorgegebene positive G5-KKT-Zeile greift an einem echten gemeinsamen Kontaktpunkt an. Der neue Satz beweist die Existenz eines geeigneten physischen Stresses; er bildet nicht beliebige alte Multiplikatoren zeilenweise ab.
2. Liegt ein Kontaktpunkt im Inneren **einer** Quadratkante, können dort insgesamt **drei** Quadrate zusammentreffen: ein Winkel von 180° und zwei von 90°. Nur wenn der Punkt im Kanteninneren **zweier** Quadrate liegt, sind höchstens zwei Quadrate möglich. Insgesamt gilt stets die Schranke vier.

Der planare Komplex ist eine neue sounde notwendige Struktur. Er umfasst nur die ausgewählten positiven Lasten, nicht sämtliche geometrischen Kontakte; ein Kantenkontakt enthält als Menge schließlich ein Kontinuum von Punkten. Er ist noch kein bewiesener kleiner Enumerator und beseitigt weder freie Winkel noch Rattler oder positive Dimensionen der Realisierungsräume.

## 1. Warum die unmittelbare G5-Zeilenabbildung falsch wäre

Die ausgewählte G5-Paarzeile lautet g=ν_b·(p_a−c_b)−1/2. Aktivität besagt, dass der Eckpunkt p_a auf der **Trägergeraden** einer Kante von Q_b liegt; nicht, dass er auf dem Kantensegment liegt.

Exaktes Beispiel: A=[0,1]² und B=[1,2]×[1/2,3/2]. Im Stück „A links von B“ sind beide rechten A-Eckpunkte aktiv. Der Eckpunkt (1,0) liegt aber außerhalb B; der tatsächliche Kontakt ist {1}×[1/2,1]. Eine Kante vom B-Zentrum zu (1,0) wäre keine innerhalb B verlaufende Kontaktinzidenz.

Sogar ein positiver Gleichgewichtsstress kann eine solche Zeile enthalten. Im Container L=2 wähle horizontale Kräfte auf der Höhe 3/4. Repräsentiere die Paarlast durch Gewichte 1/4 am A-Eckpunkt (1,0) und 3/4 am A-Eckpunkt (1,1). Die linke Wandlast von A erhält dieselben Gewichte an (0,0),(0,1). Die rechte Wandlast von B erhält Gewichte 3/4 an (2,1/2) und 1/4 an (2,3/2). Alle Gewichte sind positiv. Beide resultierenden horizontalen Kräfte greifen an Höhe 3/4 an; Kräfte und Drehmomente beider Quadrate verschwinden, die rechte Wandlast summiert sich zu 1. Dies ist exakt eine G5-Gleichgewichtsidentität mit einer positiv belasteten unphysikalischen Einzelzeile. Der resultierende Paarangriffspunkt (1,3/4) ist hingegen physisch. Der Beweis unten garantiert allgemein einen physischen Ersatz, ohne zu behaupten, jede alte Einzelzeile sei physisch.

## 2. Physischer Stress aus freien Trennlinien

### Satz A

Für jeden lokalen Minimierer einer Packung von n Einheitsquadraten existiert ein nichtnegatives Gleichgewicht aus:

- Paarlasten ±ρn an Punkten p∈Q_i∩Q_j, wobei n eine gemeinsame trennende Einheitsnormale ist und ρ>0;
- Wandlasten ρn_W an Punkten p∈Q_i∩W, mit der jeweiligen nach innen gerichteten Wandnormalen;

so dass auf jedem Quadrat Kraft und Drehmoment verschwinden und die Summe der rechten plus oberen Wandlastmagnituden 1 ist. Alle Lasten lassen sich auf höchstens 3n+1 positive Wrenches reduzieren. Die positiven Angriffspunkte können als tatsächliche Endpunkte von Kontaktsegmenten bzw. punktförmige Kontakte gewählt werden; freie Lastangriffspunkte in Kantenintervallen sind nicht erforderlich.

### Beweis: exakte Liftgeometrie

Führe für jedes ungeordnete Paar i,j eine eigene Trennlinie mit Einheitsnormaler n=(cos β,sin β) und Offset h ein. Orientiere n von j nach i. Die acht glatten Ungleichungen sind

n·p_{i,k}−h≥0 und h−n·p_{j,k}≥0, k=0,…,3.

Zusammen mit allen Wandzeilen beschreiben sie in den zusätzlichen Variablen (β,h) ausschließlich echte Packungen. Umgekehrt besitzt jedes Paar einer echten Packung eine solche Trennlinie. An nichtberührenden Paaren kann eine strikt trennende Linie gewählt werden. Es genügt, lokale reelle Winkelkoordinaten β zu verwenden; deren Periodizität erzeugt keine Grenze.

Wähle an dem betrachteten lokalen Minimierer irgendeine gültige Linie je Paar. Jeder zulässige Punkt des gehobenen Problems projiziert auf eine echte Packung. Daher ist der gehobene Punkt ebenfalls ein lokaler Minimierer der unveränderten Zielfunktion L.

### Beweis: Regularität ohne Generizität

Betrachte die gemeinsame Dilationsrichtung: Zentren c_i werden mit Geschwindigkeit c_i, Containerseite L mit Geschwindigkeit L und jeder Linienoffset h mit Geschwindigkeit h verändert; alle Quadratwinkel und Liniennormalen bleiben zunächst fest.

An einer aktiven ersten Paarungleichung ist

d(n·p_{i,k}−h)=n·c_i−h=−n·(p_{i,k}−c_i)=h_i(n)≥1/2,

weil der Eckpunkt ein minimaler Stützpunkt von Q_i in Richtung n ist. An einer aktiven zweiten Ungleichung ist analog h−n·c_j=h_j(n)≥1/2. An aktiven Wandzeilen beträgt die Ableitung ebenfalls die entsprechende Quadrathalbausdehnung ≥1/2.

Damit verbessern sich **alle** aktiven Ungleichungen strikt. Aus demselben elementaren Kegeltrennungsargument wie in REPORT.md, Satz 1, folgen nichtnegative KKT-Multiplikatoren für sämtliche aktiven Lift- und Wandzeilen. Es wird weder eine generische Kontaktlage noch eine unbewiesene Constraint Qualification angenommen.

### Beweis: Eliminierung von h und β macht die Kräfte physisch

Für ein Paar seien α_k die Multiplikatoren der i-Seite und γ_k diejenigen der j-Seite, inaktive Zeilen mit Multiplikator null. Die h-Gleichgewichtskoordinate lautet

Σα_k=Σγ_k=:ρ.

Ist ρ=0, so verschwinden wegen Nichtnegativität alle Lasten dieses Paars. Für ρ>0 definiere

p_i=(Σα_k p_{i,k})/ρ und p_j=(Σγ_k p_{j,k})/ρ.

Aktivität ergibt n·p_i=n·p_j=h. Die β-Gleichgewichtskoordinate ist

(Jn)·(Σα_k p_{i,k}−Σγ_k p_{j,k})=0,

also (Jn)·(p_i−p_j)=0. Da n und Jn eine Basis der Ebene bilden, folgt p_i=p_j=:p. Dieser Punkt liegt als konvexe Kombination von aktiven Stützpunkten gleichzeitig in Q_i und Q_j. Er ist also ein **echter gemeinsamer Kontaktpunkt**, auch wenn einzelne aktive Eckpunkte außerhalb des anderen Körpers liegen.

Die resultierende Kraft auf i ist ρn, auf j −ρn. Die Drehmomente sind wegen Linearität

ρ(p−c_i)×n beziehungsweise ρ(p−c_j)×(−n).

Das ist genau die Wirkung einer physisch am gemeinsamen Punkt p angreifenden Druckkraft. Für Wandlasten liefert die analoge Baryzentrumsbildung einen Punkt im tatsächlichen Wandkontaktsegment. Die stationären Körperkoordinaten ergeben Kräfte- und Drehmomentgleichgewicht. Nur rechte und obere Wandzeilen enthalten L mit Ableitung 1; daher gilt Σρ_R+Σρ_T=1. Freie Trennlinien haben keine L-Koordinate und erzeugen keinen versteckten Containerbeitrag.

### Beweis: endliche Kontaktmerkmale und Supportgröße

Bei einem nichttrivialen Kontaktsegment ist die Trennnormale eindeutig bis zur gewählten Orientierung. Die Kraft und sämtliche Drehmomente hängen affin vom Angriffspunkt auf diesem Segment ab. Eine Last im Segmentinneren kann daher als nichtnegative Kombination derselben Last an den beiden echten Segmentendpunkten ersetzt werden.

Bei einem punktförmigen Kontakt p bilden die zulässigen Kraftnormalen den polyedrischen Kegel N_{Q_j}(p)∩(−N_{Q_i}(p)). Für Quadrate ist er ein Strahl oder ein spitzer Winkelkegel mit höchstens zwei Extremalstrahlen. Seine Extremalstrahlen stammen von Kantenstützgeraden der beteiligten Quadrate. Jede zulässige Kraft ist eine nichtnegative Kombination dieser Extremalkräfte. Wrenchkoordinaten sind linear im Kraftvektor; die Zerlegung erhält deshalb auch alle Drehmomente. Wandkontaktsegmente werden ebenfalls auf ihre Endpunkte reduziert.

Nach diesen Zerlegungen liegt e_L im endlich erzeugten Kegel physischer Kontaktwrenches des ursprünglichen 3n+1-dimensionalen Körper-/L-Raums. Durch Eliminieren linear abhängiger positiver Generatoren bleibt eine Darstellung mit höchstens 3n+1 positiven Wrenches. Alle übrig gebliebenen Generatoren haben echte Kontaktpunkte, gültige Drucknormalen und die richtigen Drehmomente. Für jeden gilt in der Körperdilatationsrichtung ein Wert ≥1/2; insbesondere ist der resultierende Stress nicht null. ∎

**Wichtiger Enumeratorscope:** Die physischen Endpunkt-/Extremalwrenches lassen sich als aktive G5-Zeilengradienten darstellen. Eine solche Darstellung darf jedoch Zeilen verschiedener gültiger Separationsstücke **desselben Paars** benutzen. Bei einem teilweise überlappenden Kantenkontakt kann der eine echte Kontaktsegmentendpunkt von Quadrat i, der andere von Quadrat j stammen. Eine Regel „genau eine ausgewählte G5-Stückfamilie je Paar für den ganzen physischen Stress“ darf deshalb nicht zusätzlich auferlegt werden. Der Satz liefert einen physischen Stress, nicht die Umformung eines vorab fixierten einzelnen SAT-Zweigs unter Beibehaltung aller seiner Zeilentags.

## 3. Der planare Inzidenzgraph

### Satz B

Sei ein physischer Stress nach Satz A mit m positiven Wrenches gegeben. Fasse identische geometrische Angriffspunkte zusammen. Erzeuge je belastetem Quadrat einen Körperknoten c_i, je verschiedener Angriffsstelle einen Kontaktknoten p und einen äußeren Containerknoten W. Verbinde p mit jedem Körper, der an einem dortigen positiven Wrench beteiligt ist; bei Wandlasten zusätzlich mit W. Mehrere Lastkomponenten derselben Inzidenz werden als Tags an einer einzigen Graphkante gespeichert. Dann ist der so erhaltene **einfache bipartite Graph planar**. Jeder innere Kontaktknoten hat Grad höchstens vier, jeder Kontaktknoten im Inneren einer Containerseite einschließlich W Grad höchstens drei, jeder Container-Eckkontakt einschließlich W Grad höchstens zwei.

### Beweis

Für eine Körperinzidenz zeichne die Strecke [c_i,p]. Ihr Inneres liegt im Inneren des konvexen Quadrats Q_i; p liegt auf dessen Rand. Strecken verschiedener Quadrate können sich daher nur an ihren gemeinsamen Randendpunkten treffen. Innerhalb eines Quadrats treffen sich Strecken zu verschiedenen Randpunkten nur im Zentrum: Auf einem festen Strahl vom inneren Zentrum gibt es genau einen Randpunkt. Identische Endpunkte sind bereits zu einem Kontaktknoten zusammengefasst. Kein Kontaktpunkt kann im Inneren eines anderen gepackten Quadrats oder mit einem anderen Körperzentrum zusammenfallen, weil das positive Flächenüberlappung erzwingen würde.

Der Außenbereich des Containers einschließlich des Punktes im Unendlichen ist topologisch eine geschlossene Scheibe. W kann in ihrem Inneren platziert werden. Zu den verschiedenen belasteten Container-Randpunkten lassen sich dort sternförmige, paarweise nur in W zusammentreffende Bögen zeichnen. Diese liegen außerhalb der Körperstrecken. Unterschiedliche Wandkomponenten am selben geometrischen Punkt benutzen dieselbe Inzidenz, ihre Wandtags bleiben erhalten. So entsteht eine kreuzungsfreie Einbettung.

An einem geometrischen Kontaktpunkt nimmt jedes beteiligte Quadrat lokal einen Innenwinkel von mindestens π/2 ein. Die offenen Winkelsektoren verschiedener Quadrate sind disjunkt. Im Containerinneren stehen insgesamt 2π zur Verfügung, also höchstens vier Quadrate. Im Inneren einer Containerseite stehen π zur Verfügung, also höchstens zwei Quadrate zusätzlich zu W. An einer Containerecke steht π/2 zur Verfügung, also höchstens ein Quadrat zusätzlich zu W. Ein Quadrat, dessen Kanteninneres den Punkt enthält, nimmt π ein; zusammen mit zwei weiteren π/2-Ecken ergibt sich der zulässige Dreifachfall. Liegen zwei Kanteninneren dort, ist bereits 2π verbraucht. ∎

**Knotenmechanik.** Für einen Paarwrench liegen am Kontaktknoten die beiden entgegengesetzten Kraftbeiträge ±ρn; für eine Wandlast wird die entgegengesetzte Reaktion am W-Anschluss gespeichert. Daher ist die Kraftsumme am Kontaktknoten automatisch null. Die Inzidenzstrecke vom Zentrum nach p ist nur eine Zeichnungskante: Die Kraft braucht nicht entlang dieser Strecke zu wirken. Ihr exakter Vektor und das Moment (p−c_i)×f_i müssen mitgeführt werden. Wer jede Inzidenz als zentral gerichteten Zug-/Druckstab interpretiert, würde den Satz falsch verschärfen.

Der Rahmen bzw. W ist kein zusätzlich frei beweglicher Körper des Optimierungsproblems. Die L-Normalisierung und die Unterscheidung links/rechts/oben/unten bleiben ausdrücklich Teil der Mechanik; der Graph allein speichert sie nicht.

## 4. Was sich kombinatorisch wirklich verbessert

Es seien s≤n die tatsächlich belasteten Quadrate, q die verschiedenen Kontaktpunkte und e die Inzidenzkanten. Mit W gilt

q≤m≤3n+1, v=s+q+1, e≤2m.

Für n=17 folgt q≤52, v≤70, e≤104. Unterschiedliche Wrenches am selben Punkt oder auf derselben Inzidenz erhöhen nicht die Zahl einfacher Graphkanten.

Weil der Graph einfach, planar und bipartit ist, gilt für v≥3 außerdem e≤2v−4. Jeder Kontaktknoten hat mindestens Grad zwei. Bezeichne mit q_d die Zahl der Kontaktknoten vom Grad d, d=2,3,4; bei Wandpunkten zählt W mit. Dann

e=2q+q_3+2q_4 ≤ 2(s+q+1)−4,

also die zusätzliche bewiesene Schranke

**q_3+2q_4≤2s−2≤32.**

Dies beschränkt insbesondere die gleichzeitige Zahl hochgradiger geometrischer Kontaktpunkte. Ohne Containerknoten, für einen reinen inneren Teilgraphen, ergibt sich entsprechend die passende bipartite Eulerabschätzung mit dessen tatsächlicher Knotenzahl. Nicht verwendet wird die falsche Planarität des ursprünglichen Körperkontaktgraphen: Werden an einem Vierfachpunkt alle Körper paarweise durch Kanten verbunden, verliert man genau die hier entscheidende Kontaktpunktinformation.

**Alternative mit vier getrennten Wandknoten.** Wer Wandtags durch getrennte Knoten ausdrücken möchte, kann je Containerseite einen äußeren Wandknoten setzen und dessen Inzidenzen in einem äußeren Seitenstreifen auffächern. Die vier offenen Seitenstreifen sind disjunkt; gemeinsame Eckendpunkte werden zusammengefasst. Dies bleibt planar. Nun sind höchstens 17+4+52=73 Knoten und weiterhin höchstens 104 Inzidenzkanten erforderlich. Ein Punkt im Seiteninneren hat höchstens zwei Körper plus eine Wand als Nachbarn; eine Containerecke höchstens einen Körper plus zwei Wände. Wieder ist jeder Kontaktgrad höchstens vier. Die Eulerrechnung lautet in dieser Variante q_3+2q_4≤2s+4≤38. Die 32er- und 38er-Schranken beziehen sich auf die jeweils unterschiedliche Wandkodierung und dürfen nicht vermischt werden.

Allerdings ist e≤2v−4 bei q nahe 52 schwächer als e≤2m≤104. Bei lauter Zweifachkontakten liefert die neue Eulerformel keine zusätzliche Schranke für q. Nach Unterdrückung der Kontaktknoten vom Grad zwei kann zudem ein **planarer Multigraph** entstehen; parallele Kontakte an unterschiedlichen Punkten dürfen nicht stillschweigend entfernt oder mit der einfachen Eulerformel für Dreiecksgraphen behandelt werden.

Ein vollständiger Enumerator könnte nun planare bipartite Einbettungen mit den genannten Grad-, Größen- und Wandrandbedingungen aufzählen und danach Quadrate, echte Kontaktmerkmale, Lastnormalen und Gleichgewichte realisieren. Dies schließt nur Strukturen aus, deren Nichtrealisierbarkeit aus dem bewiesenen Satz folgt. Aber:

- Die tatsächliche Anzahl der verbleibenden topologischen Typen wurde hier nicht berechnet; es gibt keinen belegten Prunefaktor gegenüber G5.
- Die diskreten Kontaktmerkmale und möglichen Vielfachpunkte müssen vollständig zugeordnet werden. Ein planarer Graph ist bei weitem kein realisierter Quadratverband.
- Zentrumkoordinaten, Winkel, Kräfte, Gleichgewichte, sämtliche Nichtüberlappungen und eventuell die übrigen unbeanspruchten Quadrate bleiben gekoppelte algebraische Bedingungen.
- Ein statisch zulässiger physischer Stress ist nur notwendig. Starrheit, lokale Minimalität und globale Optimalität folgen nicht daraus.
- Die 52er-Schranke kontrolliert die Anzahl der positiven Wrenches, nicht die Dimension der Realisierungsvarietäten. Rattler und Slider bleiben zulässig.

**Fazit für die Forschungsentscheidung:** Der planare physische Kontaktkomplex ist ein sounder neuer universeller Strukturbaustein. Er rettet eine Form von Planarität, die der unverfeinerte Kontaktgraph nicht besitzt. Ob er eine kleine vollständige Typaufzählung ermöglicht, ist eine offene, quantitativ zu prüfende Frage. Aus diesem Satz allein folgt weder ein kalkulierbarer Wochen-/Monatsbeweis noch ein Server-GO.

## Quellen und Prüfbarkeit

Die ursprünglichen G5-Zeilen, Dilations- und Stressdefinitionen stehen in `baseline-solo/phase2/G/g5-kkt-enum/tex/kkt_frameworks.tex`. Der vorliegende freie-Trennlinien-Lift, seine physische Baryzentrumseliminierung und der anschließende planare Inzidenzbeweis sind hier vollständig ausgeführt. Es wurde kein neuer großer Solverlauf und keine Quellenänderung vorgenommen. Ein unabhängiger Gegenleser prüft insbesondere Liftregularität, h-/β-Eliminierung, L-Normalisierung und Mehrfachkontaktgeometrie.
