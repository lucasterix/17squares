# Unabhängiges Review: physischer planarer Kontaktstützkomplex

Prüfdatum: 27.09.2026. **Abgeschlossen: Kein mathematischer Fehler im vollständig gelesenen Reduktionssatz gefunden.** Bestätigt wird ein notwendiger physischer planarer Kontaktstützkomplex an jedem lokalen, damit auch jedem globalen Minimierer. Maßgebliche Quelle: `PLANAR_CONTACT_COMPLEX.md`, SHA-256 `1a3ab7326c701c2c5b9745a614d51eed6918b65055d34cf8631da544e75c2a60`. Der Autor hat diesen Stand als stabil bestätigt; der Hash wurde unabhängig nachgelesen. Die folgende Herleitung wurde zunächst unabhängig von seinem Text entwickelt und anschließend einschließlich seiner Endpunkt-/Normalenzerlegung und beider Wandkodierungen gegengeprüft. Herstellerdateien bleiben unverändert.

## Lift und vollständige Anwendbarkeit

Schreibe jeden Quadratvertex als vᵢₖ=cᵢ+wᵢₖ(θᵢ), mit unveränderter Seitenlänge eins. Für jedes Paar i<j führe eine frei wählbare gerichtete Trennlinie n(βᵢⱼ)·x=hᵢⱼ ein. Die acht glatten Bedingungen lauten

h−n·vᵢₖ≥0 und n·vⱼₖ−h≥0, jeweils k=1,…,4.

Zusammen mit den vier physikalischen Containerbedingungen für jeden Vertex beschreiben diese endlich vielen glatten Ungleichungen eine Erweiterung des originalen Packungsproblems. Zwei volle konvexe Quadrate mit disjunkten Innenräumen sind schwach separierbar; deshalb besitzt jede tatsächliche Packung einen solchen Lift. Umgekehrt verbietet jede gültige Trennlinie Innenüberlappung. Kanten- und Vertexkontakte sind durch nichtstrikte Ungleichungen enthalten. Die β-Variablen und h sind frei; Winkel werden lokal in offenen reellen Charts betrachtet. Künstliche Suchboxwände dürfen hier nicht hinzugefügt werden.

Ein globaler Minimierer der Originalaufgabe besitzt einen Lift mit demselben L und ist dort ebenfalls global, insbesondere lokal minimal. Kompaktheit wird nur für die Originalaufgabe benötigt; die unbeschränkten reellen Liftkoordinaten sind für die lokale KKT-Anwendung kein Hindernis. Der Satz behauptet nicht, dass jede beliebige lokale Optimallösung eines festgehaltenen Liftstücks schon lokal optimal im Originalproblem wäre; diese Umkehrung wird nicht benötigt.

## Explizite strikte zulässige Richtung

Wähle die Bewegungsrichtung δcᵢ=cᵢ, δL=L, δh=h sowie δθᵢ=δβ=0. Dies dilatiert Zentren und Trennlinien, **nicht die Einheitsquadrate**. An einer aktiven i-seitigen Paarzeile gilt

δg=h−n·cᵢ=maxₖ n·wᵢₖ=hᵢ(n)≥1/2.

Die Gleichheit mit dem Maximum folgt daraus, dass sämtliche i-Vertices auf derselben erlaubten Halbseite liegen und die betrachtete Zeile aktiv ist. Entsprechend gilt auf der j-Seite δg=n·cⱼ−h=hⱼ(−n)≥1/2. Für aktive linke/untere Wandzeilen ist die Ableitung die jeweilige Quadrat-Halbausdehnung; für aktive rechte/obere Zeilen ergibt sich δL−δc ebenfalls als diese Halbausdehnung. Alle sind mindestens 1/2.

Damit erfüllt diese eine Richtung gleichzeitig sämtliche aktiven Ungleichungen streng. MFCQ gilt ohne Annahme linear unabhängiger Kontakte oder isolierter Minimierer. Insbesondere sind degenerierte Kontakte, mehrere aktive Vertices und Slider kein Ausnahmefall. Die Richtung erhöht L; das widerspricht der Minimalität nicht, sondern liefert lediglich die Constraint Qualification.

## Lift-KKT wird zu physischen Kräften

Für g≥0 lautet die Stationarität bei Minimierung von L: e_L=Σλ∇g, λ≥0; in den Liftkoordinaten ist die linke Seite null. Sei für ein Paar αₖ die Multiplikatormenge auf der i-Seite und γₖ jene auf der j-Seite.

Stationarität in h ergibt μ=Σαₖ=Σγₖ. Bei μ=0 verschwindet der Paarbeitrag vollständig. Bei μ>0 seien a=(Σαₖvᵢₖ)/μ und b=(Σγₖvⱼₖ)/μ. Komplementarität liefert n·a=n·b=h. Stationarität in β ergibt

Jn·(b−a)=0.

Da n und Jn eine Basis der Ebene bilden, folgt **a=b=p**. Beide Baryzentren gehören zur konvexen Hülle ihrer jeweiligen aktiven Vertices, also liegt p tatsächlich in Qᵢ∩Qⱼ auf beiden Trägerflächen. Der Paarbeitrag ist somit ein physischer Kontakt-Wrench: auf Körper i Kraft −μn und Drehmoment −μ n·J(p−cᵢ), auf Körper j die entgegengesetzte Kraft mit Drehmoment μ n·J(p−cⱼ).

Hier liegt der entscheidende Unterschied zum unmittelbaren Interpretieren einzelner SAT-Vertexzeilen. Ein einzelner aktiver Vertex kann auf der unendlich verlängerten Trägerlinie liegen, ohne in der gegenüberliegenden Kante zu liegen. Erst die h- und β-Gleichungen erzwingen die gemeinsame physische Kontaktlage. Rohmultiplikatoren einzelner Liftzeilen werden deshalb nicht eins zu eins als eigenständige physische Kontakte ausgegeben.

Für jede Körper-Wand-Kombination werden ihre aktiven Vertexmultiplikatoren analog zu einem Baryzentrum p auf der wirklichen Wandkontaktfläche aggregiert. Linke/untere Wandbeiträge haben L-Komponente null, rechte/obere L-Komponente eins pro Einheitsmultiplikator. Diese L-Komponente darf beim Erstellen der Wrenches nicht verloren gehen. Nach Aggregation gilt weiterhin e_L=Σμ_r w_r in den 52 ursprünglichen Koordinaten (17 Zentren, 17 Winkel, L).

## Sparsifizierung und geometrische Planarität

Konische Carathéodory in R^52 liefert eine Darstellung von e_L durch höchstens 52 der vorhandenen physischen Wrenches mit nichtnegativen neu gewählten Gewichten. Wände müssen in diese gemeinsame Auswahl eingeschlossen sein. Die Auswahl geschieht **nach** der physischen Aggregation und Projektion; eine Sparsifizierung von 52 rohen Liftzeilen wäre durch dieses Argument nicht gerechtfertigt. Die neuen Gewichte müssen nicht mit den alten Multiplikatoren übereinstimmen.

Fasse geometrisch identische ausgewählte Kontaktpunkte zu einem Knoten zusammen. Verbinde jeden beteiligten Körpermittelpunkt durch die gerade Strecke mit seinem Kontaktpunkt. Das offene Streckenstück liegt im Inneren des konvexen Quadrats. Strecken verschiedener Körper können sich daher nicht in ihrem Inneren kreuzen. Innerhalb eines Körpers schneiden sich verschiedene solche Radien nur im gemeinsamen Mittelpunkt: Ein Strahl aus einem inneren Punkt hat genau einen Randpunkt. Identische Inzidenzen werden zusammengefasst. Kontaktpunkte können nicht im Inneren eines anderen beteiligten vollen Quadrats liegen, weil dies bei einem weiteren anliegenden Quadrat Innenüberlappung erzeugen würde.

Damit entsteht ein geometrisch planarer bipartiter Inzidenzgraph. An einem gemeinsamen Randpunkt besetzt jedes anliegende Quadrat lokal einen Sektor von mindestens π/2; die Sektorinneren sind disjunkt. Es können folglich höchstens vier Körper an einem Punkt liegen. Wandkontakte liegen tatsächlich auf dem entsprechenden Containersegment; gemeinsame Ecken können mehrere Wandnormalen tragen. Eine optionale Randkurve kann außerhalb beziehungsweise entlang der Containergrenze hinzugefügt werden, ohne die im Containerinneren verlaufenden Speichen zu kreuzen.

Der betrachtete Graph ist ein **ausgewählter Kraft-/Kontaktstützkomplex**. Er ist nicht die Menge sämtlicher physischer Kontakte: Kante-auf-Kante-Kontakt kann ein ganzes Segment bilden. Der Komplex benötigt neben seinen Inzidenzen die betreffenden Paar-/Wandtypen, Normalen und Kraft-/Momentgleichungen. Ein unbeschrifteter planarer Graph allein ist kein vollständiges geometrisches Packungsmodell.

## Logische Reichweite

Bestätigt wird eine notwendige universelle Struktur an jedem globalen Minimierer: Er besitzt einen planaren physischen Kontaktstützkomplex mit höchstens 52 ausgewählten Wrenches und höchstens vier Körpern pro Kontaktpunkt. Die Positionen, Normalen, Winkel und Kräfte bleiben kontinuierliche Variablen. Die Reduktion liefert weder eine kleine Zahl von kombinatorischen Fällen noch eine gemessene Entscheidungszeit noch einen Optimalitätsbeweis für E1. Eine Gleichgewichtslösung ist ebenfalls kein hinreichender Beweis lokaler oder globaler Optimalität.

Der Satz setzt keine Annahme voraus, dass sämtliche Körper mechanisch starr sind oder positive Kräfte tragen. Körper mit keinem ausgewählten Wrench bleiben als isolierte Körperknoten zulässig. Deren Geometrie darf in einer späteren vollständigen Enumeration nicht ohne zusätzlichen Beweis verschwinden. Mehrfachkontakte, parallele Kanten und freie Körper müssen in der anschließenden semialgebraischen Restaufgabe weiterhin enthalten sein.

## Abschließender Abgleich des vollständigen Autorentextes

Der Autorentext wählt n in der Gegenrichtung zur Orientierung meiner obigen Herleitung; die Paarzeilen und Kraftvorzeichen sind entsprechend vertauscht. Dies ist konsistent. Seine Begründung erfasst sogar **jeden lokalen Minimierer**: Liegt die Originalpose lokal minimal, projiziert jede hinreichend nahe zulässige Liftpose auf eine hinreichend nahe zulässige Originalpose. Jede Wahl gültiger Trennlinien liefert deshalb eine lokale Liftminimalität. Der globale Spezialfall ist nicht notwendig.

**Endpunktzerlegung:** Bei einem nichttrivialen gemeinsamen Kontaktsegment können Kraft und Momente wegen ihrer affinen Abhängigkeit vom Angriffspunkt auf dessen beide echten Endpunkte verteilt werden. Diese liegen jeweils an einem tatsächlichen Vertex mindestens eines der Quadrate. Bei einem punktförmigen Kontakt ist der gemeinsame trennende Normalenkegel für Quadrate ein Strahl oder ein spitzer Kegel mit höchstens zwei extremalen Strahlen. Jeder Randstrahl stammt von einer Kantenstützgeraden eines der Körper. Die Kraftzerlegung in diese Strahlen erhält sämtliche Momente, da der Angriffspunkt dabei fest bleibt. Wandsegmente erlauben dieselbe Endpunktzerlegung. Erst danach wird konisch sparsifiziert. Diese zusätzliche Verschärfung des Satzes ist korrekt.

**Verbindung zu G5:** Am Endpunkt mit einer extremalen Trennnormalen kann ein wirklicher Vertex des einen Körpers gegen die passende Kantenstützgerade des anderen verwendet werden. Der betreffende G5-Gradient ist dann genau der physische Wrench. Beim punktförmigen Kontakt mit nur einem Vertex und einem Kanteninneren ist die Normale durch diese Kante festgelegt; bei zwei Vertices stammt jeder extreme Normalenstrahl von mindestens einer der beiden Kantenstrukturen. Bei einem Kontaktsegment können dessen beide Endpunkte von verschiedenen Körpern stammen. Deshalb ist der ausdrückliche Hinweis des Autors nötig und richtig: Ein physischer Stress darf Zeilen aus verschiedenen gleichzeitig gültigen SAT-Stücken desselben Paars verwenden. Das ist keine Aufforderung, beliebige unphysische G5-Zeilen wieder aufzunehmen.

**Normalisierung:** Durch die L-Stationarität bleibt die Summe rechter und oberer Wandlastmagnituden genau eins. Die eindimensionale Normalisierung ist Teil des Wrenchvektors und bleibt unter Carathéodory erhalten. Ein ausgewählter reiner Paarstress ohne Wandlasten kann e_L nicht darstellen. Der Containerknoten ist kein zusätzlicher frei beweglicher Körper, an dem neue KKT-Gleichungen aufgestellt würden.

**Ein Containerknoten:** Der zusammengefasste äußere Knoten W trägt Wandtags; die äußerlichen Bögen sind topologisch planar, nicht notwendig gerade. Für s belastete Körper und q Kontaktpunkte gilt v=s+q+1, e≤2m und q≤m≤52. Jede ausgewählte Paar- oder Wandlast liefert höchstens zwei Inzidenzen; Zusammenlegungen können diese Zahl nur verringern. Der einfache bipartite planare Graph liefert e≤2v−4. Mit e=2q+q₃+2q₄ folgt q₃+2q₄≤2s−2≤32. Das bleibt bei mehreren Komponenten gültig. Die vorhandene L-Normalisierung verhindert den leeren Sonderfall.

**Vier Wandknoten:** Alternativ lassen sich die vier Wandsterne in disjunkten äußeren Seitenstreifen zeichnen; gemeinsame Eckpunkte werden als ein Kontaktknoten benutzt. Nun v≤17+4+52=73 und weiterhin e≤104. An einer Containerecke kann der Kontaktgrad drei sein: ein Körper plus zwei Wandknoten. Die entsprechende Eulerrechnung ergibt q₃+2q₄≤2s+4≤38. Diese Alternative ist korrekt; die 32er-Schranke darf nicht auf diese andere Kodierung übertragen werden.

**Degenerationen:** Das Argument benötigt weder eindeutige Trennlinien noch isolierte Kontakte, positive Multiplikatoren auf jedem Körper oder eine nichtsinguläre Kontaktmatrix. Gleichgewichtslasten dürfen verschwinden, mehrere Wrenches dürfen denselben Punkt treffen, und ein Körper darf in der sparsifizierten Stütze isoliert bleiben. Ein ursprünglicher edge–edge-Slider wird durch Endpunktkräfte beschrieben, aber dadurch nicht geometrisch fixiert. Der zugehörige kontinuierliche Realisierungsraum bleibt Teil einer späteren vollständigen Untersuchung.

**Phantomzeilenbeispiel:** Das im Autorentext angegebene Beispiel A=[0,1]², B=[1,2]×[1/2,3/2], L=2 ist algebraisch konsistent. Die Paargewichte 1/4 und 3/4 an (1,0),(1,1) ergeben den echten resultierenden Angriffspunkt (1,3/4). Entsprechende linke und rechte Wandlasten beseitigen die Kräfte und Momente beider Körper; die rechte Last ist eins. Die positive Einzelzeile bei (1,0) bleibt dennoch unphysisch. Der gelesene `PLANAR_CONTACT_EXAMPLE.json` stimmt mit dieser direkten Handrechnung überein. Er ist ein Konsistenzbeispiel, kein separater Beweis des universellen Satzes.

## Freigabeumfang

Der Satz ist als **vollständig hergeleitete notwendige universelle Kontaktstützreduktion** intern verwendbar, unter den ausdrücklich beschriebenen originalen glatten Posevariablen und physikalischen Constraints. Ein zukünftiger Enumerator muss unter anderem Wandtags, gleiche geometrische Kontaktpunkte, zulässige Drucknormalen und sämtliche unbeanspruchten Körper korrekt realisieren. Aus dem Beweis allein folgt kein kleiner Katalog, keine bereits berechnete Anzahl von Typen und kein globaler Abschluss s₁₇=U. Eine Literatur-Neuheitsbehauptung wurde in diesem Review nicht untersucht. Eine neue Untergrenze wird nicht behauptet.
