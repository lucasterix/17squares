# Welle 2: universelle topologische und Zweikraftketten-Reduktion

27.09.2026. Arbeitsbericht mit vollständigen Beweisen. Zielbereich 4,66001<L≤U<4,675531; alle 17 Quadrate bleiben im geometrischen Problem. Der neue physische Kontaktsatz aus `phase3-global/global-resolution-20260927/math/PLANAR_CONTACT_COMPLEX.md` wird vorausgesetzt. Die dortige physische Existenzkonstruktion ist unabhängig gegengelesen.

## 1. Neu gegenüber G5

Die Komponentenwahl, Wandpaarung und das Ausschlusslemma für einen einzelnen angrenzenden Körper stehen bereits in G5; sie werden hier nicht als neu verkauft. Neu bzw. zusätzlich aus der physischen Kontaktgeometrie bewiesen werden:

1. Auch ein **Kontaktpunkt** kann keinen belasteten Teil vom Container abtrennen. Nach Wahl eines einzigen Körper-Kraftkomponenten ist der ausgewählte Körper–Kontaktpunkt–Container-Graph somit zweifach zusammenhängend.
2. Ein Quadrat mit genau zwei belasteten Kontaktpunkt-Inzidenzen hat zwei kollineare Gegenkräfte und eine exakte mechanische Länge entweder 1 oder √2. Sein Winkel ist relativ zur Kraftrichtung fest; nur im ersten Fall bleibt ein Transversalparameter.
3. Eine maximale Kette solcher Körper und zweifacher Kontaktpunkte ist geradlinig. Aus der vollständigen Containmentbedingung ihrer Endquadrate folgt im Zielbereich: **höchstens fünf Quadrate pro Kette**. Die reine Containerdiagonale hätte nur sechs geliefert.
4. Daraus folgt eine vollständig zählbare lokale Kettenbibliothek. Die exakte Zählung wird separat in `CHAIN_CATALOG.json` dokumentiert. Eine reine Wand-zu-Wand-Kette scheidet im gesamten Zielintervall aus, einschließlich Eckresultanten.
5. Auch ein Kern mit genau einem Verzweigungskontakt und ohne Verzweigungskörper scheidet universell aus. Die neue gemeinsame Wrench-/Eulerzählung reduziert die allgemeinen Kernobergrenzen auf höchstens 44 Knoten und 84 Kanten.

Diese Aussagen sind notwendige Bedingungen für einen geeigneten physischen Stress. Sie behaupten nicht, alle Packungen seien starr oder alle verbleibenden topologischen Muster seien realisierbar.

## 2. Komponentenwahl und Wandpaarung: G5 korrekt übertragen

Ein physischer Wrench ist eine positive Druckkraft an einem tatsächlichen gemeinsamen Kontaktpunkt, mit ihrem exakten Drehmoment. Für ein Paar i,j lautet der virtuelle Dilatationsbeitrag d=n·(c_i−c_j)=h_i(n)+h_j(n)≥1; für eine Wandlast d=h_i(n_W)≥1/2. Der ursprüngliche Stress erfüllt Σρ_g W_g=e_L und deshalb Σρ_g d_g=L.

Der Körper-Kraftgraph hat die belasteten Quadrate als Knoten und positive Paarlasten als Kanten; Wände werden bei der Komponentenbildung nicht mitgenommen. Für jede Komponente C erzwingt Summation der Kraftgleichgewichte

Λ_L(C)=Λ_R(C), Λ_B(C)=Λ_T(C).

Skalarprodukt der Körpergleichgewichte mit ihren Zentren liefert

Σ_{g∈C}ρ_g d_g = L[Λ_R(C)+Λ_T(C)]>0.

Also κ_C:=Λ_R(C)+Λ_T(C)>0. Mindestens ein Paar gegenüberliegender Wände trägt positive Last. Durch Beschränkung auf C und Division aller Lasten durch κ_C erhält man erneut einen vollständigen normierten Stress für dieselbe gesamte Packung. Andere Quadrate werden **nicht entfernt**: Sie werden nur im Stress unbelastet und müssen im Container weiterhin ohne Überlappung mitgeführt werden.

Dies ist die historische G5-Komponentenregel (`kkt_frameworks.tex`, Proposition `global`). Sie benötigt keine generische Position. Im physischen Modell sind ihre Voraussetzungen unmittelbar erfüllt. Wählt man einen linear unabhängigen positiven Support, kann er ohnehin nicht zwei solche Komponenten haben: Die zwei jeweils normierten Gleichgewichtsidentitäten würden eine lineare Abhängigkeit der Supportspalten liefern. Für s belastete Quadrate gilt daher m≤3s+1≤52 und der Körper-Kraftgraph kann zusammenhängend gewählt werden.

Weil jede Komponente gegenüberliegende Wände verbindet und jeder ihrer s Quadratkörper Durchmesser √2 hat, folgt L≤s√2: Ein einfacher Körperpfad zwischen diesen Wänden besteht aus höchstens s Quadraten, deren zusammenhängende Vereinigung eine Querstrecke von Länge mindestens L überbrückt. Im Zielbereich gilt daher **4≤s≤17**. Die übrigen 17−s Quadrate bleiben echte geometrische Unbekannte.

## 3. Neuer Kontaktpunkt-Artikulationssatz

G ist der ausgewählte einfache bipartite Inzidenzgraph: belastete Körper und ein getaggter Containerknoten W auf der einen Seite, unterschiedliche tatsächliche Lastangriffspunkte auf der anderen. Ein Kontaktpunkt wird mit allen Körpern verbunden, die an dortigen positiven Wrenches beteiligt sind; Wandlasten erzeugen die zusätzliche Inzidenz zu W. Wandseite, Richtung und L-Beitrag bleiben Tags.

**Satz.** Bei Wahl eines einzigen Körper-Kraftkomponenten ist G zweifach zusammenhängend.

**Beweis.** G ist verbunden. W ist kein Artikulationsknoten, denn nach Entfernen von W verbindet der zusammenhängende Körper-Kraftgraph weiterhin sämtliche Körper über ihre Paar-Kontaktpunkte. Reine Wandkontaktpunkte bleiben als Anhängsel ihres Körpers verbunden.

Kein Körper j kann einen Teil S ohne W abtrennen. Alle positiven Lasten, die von S nach außen führen, würden dann zu j führen. Summiere die Kraftgleichgewichte der Körper in S nach Skalarprodukt mit c_i−c_j. Innere Paarlasten leisten ρ[h_i(n)+h_k(n)]>0. Äußere Paarlasten nach j leisten ebenfalls ρ[h_i(n)+h_j(n)]>0. Es gibt keine Wandlast innerhalb dieses abgeschnittenen Teils. Die Summe kann nicht null sein. Dies ist das bereits bekannte G5-Anheftungsargument.

Neu ist derselbe Ausschluss für einen Kontaktpunkt p. Wäre p ein Artikulationsknoten, wähle einen nicht W enthaltenden Teil und dessen nichtleere Körpermenge S. Jede äußere Last an S greift nun am **selben physischen Punkt p** an, gegebenenfalls als Wandlast. Summiere die Kraftgleichgewichte nach Skalarprodukt mit c_i−p. Innere Paarlasten leisten wieder ρ[h_i(n)+h_j(n)]≥ρ. Für eine äußere Last f_i=ρn an p gilt, weil n in den Körper hineindrückt und p sein echter Stützpunkt ist,

f_i·(c_i−p)=ρh_i(n)≥ρ/2.

Jeder vorhandene Summand ist positiv; mindestens einer existiert, da S belastete Körper enthält. Die Summe kann nicht null sein. Das widerspricht Gleichgewicht. Diese Stelle wäre für die alten unphysikalischen G5-Einzelangriffspunkte nicht ohne Weiteres gültig; der neue physische Existenzsatz wird wirklich benötigt. Damit besitzt G keinen Artikulationsknoten. Im vorliegenden Zielbereich gibt es mehr als zwei Knoten. ∎

Es werden nur ausgewählte positive Lasten betrachtet. Zusätzliche geometrische Berührungen und ihre möglichen Mehrfachpunkte dürfen vorhanden sein, ohne im Stressgraphen als Kanten aufzutreten.

## 4. Exakte Klassifikation eines Zweikraftquadrats

Fasse an einem Körperkontaktpunkt alle Kräfte auf denselben Körper zusammen. Ihre Resultante kann nicht verschwinden: Alle Einzelkräfte liegen im inneren Normalenkegel dieses Quadrats an diesem Punkt, einem spitzen Kegel von höchstens 90°; alternativ hat jede positive Kraft strikt positives Skalarprodukt mit c_i−p. Daher hat jeder belastete Körper mindestens zwei verschiedene Kontaktpunkt-Inzidenzen.

Hat ein Körper genau zwei solche Punkte p₀,p₁, sind die Resultanten durch Kraftgleichgewicht entgegengesetzt, F und −F. Drehmomentgleichgewicht ergibt (p₁−p₀)×F=0. Sei f die Einheitsrichtung von p₀ nach p₁. Dann liegen p₀,p₁ auf gegenüberliegenden Stützseiten normal zu f.

Es gibt exakt zwei Fälle, jeweils bis zur Quadrat-Vierteldrehung:

- **A (Seitennormale):** f ist eine Seitennormale. Dann p₁−p₀=f, und das Quadrat hat Zentrum c=(p₀+p₁)/2+τJf mit −1/2≤τ≤1/2 und Seitenrichtungen f,Jf. Die Grenzen τ=±1/2 sind erlaubt; dort liegen die Kraftpunkte an Ecken und die Kraftlinie auf einer Quadratseite.
- **D (Diagonale):** f liegt strikt im Normalenkegel eines Eckpunkts. Die gegenüberliegenden Stützpunkte sind dann eindeutig gegenüberliegende Ecken. Weil ihre Verbindungsgerade parallel f sein muss, ist f eine Körperdiagonale. Somit p₁−p₀=√2 f, c=(p₀+p₁)/2, und die Eckpunkte sind c±f/√2 sowie c±Jf/√2.

Es gibt keine dritte frei rotierbare Zweikraftklasse. Dies schließt keine Slider aus: Gerade Klasse A behält den ausdrücklich beschriebenen Transversalparameter.

## 5. Verlustfreie Kettenkontraktion

Unterdrückt werden maximale Pfade, deren innere Körperknoten Grad zwei und deren innere Kontaktpunktknoten ebenfalls Grad zwei haben. W wird nicht unterdrückt. An einem zweifachen Kontaktpunkt sind die beiden Körperresultanten entgegengesetzt; deshalb bleiben entlang einer solchen Kette Richtung und Betrag der übertragenen Kraft gleich. Alle aufeinanderfolgenden Kraftpunkte liegen auf einer Geraden, und die Abstände addieren sich mit positivem Vorzeichen.

Ein geordnetes Wort w aus A und D mit a A-Körpern und b D-Körpern hat daher mechanische Länge

ℓ=a+b√2,

und seine beiden Endangriffspunkte erfüllen p_+=p_-+ℓf. Für jeden A-Körper wird ein eigener τ∈[−1/2,1/2] gespeichert; D-Körper haben keinen solchen Parameter. Alle Quadrate lassen sich daraus durch die Formeln in Abschnitt 4 exakt rekonstruieren.

Das ist eine echte Variablenreduktion: Die Winkel sämtlicher Kettenkörper sind durch eine gemeinsame Richtung f und das Wort bestimmt; sie sind keine unabhängigen Winkelvariablen mehr. Nicht verloren gehen dürfen jedoch:

- die absolute Lage p_-, die freie Richtung f und die A-Transversalparameter;
- Containment jedes rekonstruierten Quadrats;
- Nichtüberlappung mit sämtlichen anderen belasteten und unbelasteten Quadraten;
- der gesamte Endkontakt einschließlich Kraftvektor, Angriffspunkt, Normalkegel und gegebenenfalls Wandtags.

Die Kettenkörper untereinander haben disjunkte offene Projektionsintervalle in Richtung f und berühren sich in den vorgesehenen Endpunkten, weshalb ihre interne Nichtüberlappung bei der Rekonstruktion automatisch erfüllt ist. Nicht aufgezeichnete zusätzliche Kontakte sind erlaubt.

Umgekehrt liefert jede Rekonstruktion, die alle genannten geometrischen Bedingungen erfüllt, mit einer beliebigen gemeinsamen positiven Kraftmagnitudine einen gültigen Zweikraftketten-Stress zwischen den Endlasten. Die Kontraktion ist damit als Existenzquantifikation über ihre expliziten Restparameter verlustfrei. Bloßes Löschen der Körper oder Ersetzen durch eine Längenkante ohne Kollisionsbedingungen wäre es nicht.

Eine Kettenkante ist außerdem keine zwingend geradlinige **Graphzeichnungskante**: Ihre Kraftlinie kann auf einer Quadratseite liegen, und verschiedene Kraftlinien dürfen auf gemeinsamen Körpergrenzen überlappen. Die planare topologische Einbettung folgt weiterhin aus den ursprünglichen inneren Zentrum–Kontakt-Segmenten. Eine zusätzliche Nichtkreuzungsregel für die Kraftlinien wird nicht vorausgesetzt.

## 6. Neue scharfe Endquadrat-Containmentgrenze

Seien mindestens drei Körper in der Kette, also ℓ≥3. Sei e_A die Anzahl ihrer beiden Endkörper, die vom Typ A sind. Dann gilt notwendig

**L ≥ (ℓ+e_A/2)/√2.**

Die Aussage benutzt die ganzen Endquadrate, nicht nur den Abstand der Endangriffspunkte.

**Beweis.** Durch gemeinsame Dihedraltransformation und gegebenenfalls Umkehr der Kette darf f=(c,s) mit c≥s≥0 und c²+s²=1 angenommen werden. Setze p_-=0, p_+=ℓf; Translation beeinflusst Bounding-Box-Spannen nicht.

Bei zwei A-Enden mit Transversalparametern τ₀,τ₁ enthalten die Bounding-Box-Spannen mindestens

W_x=ℓc+s(1+τ₀−τ₁), W_y=ℓs+c(1+τ₁−τ₀).

Aus W_x,W_y≤L folgt L(c+s)≥cW_x+sW_y=ℓ+2cs. Für t=c+s∈[1,√2] ergibt sich L≥t+(ℓ−1)/t. Diese Funktion ist bei ℓ≥3 auf dem Intervall nicht zunehmend, ihr Minimum daher (ℓ+1)/√2.

Bei einem A- und einem D-Ende darf A zuerst kommen. Der D-Endkörper hat in beiden Containerachsen Halbausdehnung c/√2. Deshalb gelten

W_x=ℓc+s(1/2+τ), W_y=ℓs+(c−s)/√2+c(1/2−τ).

Es folgt L(c+s)≥ℓ+cs+s(c−s)/√2≥ℓ+cs. Mit t=c+s gilt L≥t/2+(ℓ−1/2)/t. Für ℓ≥3 ist auch diese Funktion nicht zunehmend auf [1,√2]; ihr Minimum ist (ℓ+1/2)/√2. Der umgekehrte Endtyp folgt durch Kettenumkehr.

Bei zwei D-Enden liefert bereits der Abstand der beiden im Container liegenden Angriffspunkte ℓ≤√2L. Das ergibt die dritte Variante. ∎

Für eine allein betrachtete Kette ist diese Schranke bei mindestens drei Körpern sogar erreichbar: Wähle f=(1,1)/√2 und alle A-Parameter τ=0. Beginnt die Kette mit A, verschiebe den ersten Kraftpunkt um f/2 gegenüber der unteren Ecke, sonst nicht; ein A-Ende am Schluss erzeugt analog die obere Reserve. Die äußeren Spannen sind genau (ℓ+e_A/2)/√2. Jeder innere Körper hat mindestens die Länge eines vorangehenden und eines folgenden Körpers als Reserve und bleibt innerhalb dieser Spannen. Das ist nur die Realisierbarkeit der isolierten mechanischen Kette; unbekannte Nachbarkörper können sie weiterhin verhindern.

Für einen einzelnen A- oder D-Körper ist die minimale Containerseite 1. Für das Zweierwort AA beträgt sie 2: Die obige AA-Abschätzung liefert t+1/t≥2 und achsenparallele Lage erreicht dies. Die übrigen Zweierwörter erfüllen bereits die angegebene Formel (AD/DA: die monotone Abschätzung gilt für ℓ≥3/2; DD: die Diagonalschranke ist erreichbar). Diese Sonderfälle werden in der exakten Zählung berücksichtigt.

**Folgerung: höchstens fünf Kettenkörper.** Bereits sieben Körper hätten ℓ≥7>√2·4,675531. Bei sechs Körpern lässt die Diagonalschranke nur b=0 oder b=1 zu. Bei b=0 sind beide Enden A, also L≥7/√2>4,675531. Bei b=1 ist mindestens ein Ende A, also L≥(5+√2+1/2)/√2>4,675531. Auch sechs sind daher ausgeschlossen.

## 7. Reine Wandketten einschließlich Containerecken

Wenn nach Wahl eines einzigen Körper-Kraftkomponenten keine Verzweigung außer W verbleibt, ist der gesamte Graph ein Zyklus mit W; geometrisch ist dies eine gerade Kette zwischen zwei Containerkontaktpunkten.

Denn nach Entfernen von W sind die übrigen Knoten weiterhin verbunden; wenn sie alle Grad zwei hatten, können sie deshalb nur einen einzigen Pfad zwischen zwei W-Anschlüssen bilden. Mehrere solche Pfade würden verschiedene Körper-Kraftkomponenten bilden.

Im Inneren einer Containerseite hat die Wandresultante nur die entsprechende Achsrichtung. Dann ist die ganze Kette horizontal oder vertikal und verbindet gegenüberliegende Wände: L=a+b√2.

An einer Containerecke können zwei Wandkomponenten zu einer diagonalen Resultante addiert werden. Ist die Kraftrichtung nicht achsenparallel, müssen beide Endpunkte Ecken sein; eine Gerade zwischen verschiedenen Ecken ist dann eine Containerdiagonale. Folglich √2L=a+b√2, also L=b+a/√2. Der Fall darf bei einem einzigen getaggten W-Knoten nicht vergessen werden. Zwei benachbarte Containerecken liefern dagegen wieder die achsenparallele Variante. Gleiche Endpunkte sind bei positiver Kettenlänge unmöglich.

Die separat registrierte exakte Spektrumprüfung umfasst beide Formen für alle 1≤a+b≤17. Sie findet im Zielintervall keinen Wert. Also muss der kontrahierte Kern mindestens einen Körper- oder Kontaktpunkt-Verzweigungsknoten enthalten; ein reiner W-Zyklus ist global im ganzen Intervall ausgeschlossen.

## 8. Vollständiger Enumeratorvertrag und verbleibende Größe

Ein zulässiger Rootfall enthält s belastete Körper (4≤s≤17), alle 17−s unbelasteten Körper und einen normierten positiven physischen Stress. Die eindeutigen geometrischen Kontaktpunkte werden zusammengelegt. Der einfache bipartite Stützgraph ist planar, zweifach zusammenhängend, hat Körpergrade mindestens zwei und Kontaktpunktgrade zwei bis vier. Mit q_d als Zahl der Kontaktpunkte vom Grad d und einem W gilt weiterhin

q_3+2q_4≤2s−2, m≤3s+1, q≤m, e≤2m.

Nach Unterdrückung der zulässigen Zweikraftketten verbleiben b Körperknoten vom Grad mindestens drei, q_3+q_4 Kontaktpunktknoten und W. Also höchstens b+q_3+q_4+1≤3s−1≤50 Kernknoten. Parallele Kanten bleiben erlaubt und müssen erhalten werden. Die Zyklomatik ist bei zusammenhängendem G g=e−s−q; mit e≤2m und q_3+2q_4≤2s−2 folgt

g=(e+q_3+2q_4)/2−s≤m−1≤3s.

Unterdrückung von Grad-zwei-Knoten erhält g. Der Kern hat daher höchstens 50+51−1=100 Kanten. Diese Grenzen sind beweisbar, aber noch groß.

Jede Kernkante erhält ein vollständiges erlaubtes A/D-Wort einschließlich der leeren Variante, ihre Orientierung sowie die richtige Anschlussart. Eine leere Kante ist nicht automatisch eine metrische Strecke zwischen Körperzentren: Je nach Knotentyp beschreibt sie einen direkten Kontaktpunkt bzw. eine direkte Inzidenz. Ein Knoten ist weiterhin entweder ein Körper oder ein tatsächlicher Kontaktpunkt oder W. Alle Rekonstruktionsparameter, Wrenches, Wandseiten und Nichtüberlappungsbedingungen sind Teil des Realisierungssystems. Vor allem dürfen belastete Körper verschiedener Ketten und die 17−s unbelasteten Körper nicht unabhängig in getrennten Teilproblemen platziert werden.

Die Anschlusszählung ist exakt festzuhalten: Für die ursprüngliche bipartite Seite B (Körper oder W) und C (Kontaktpunkt) enthält eine Kernkante mit r Kettenkörpern bei Anschluss B–B genau r+1 unterdrückte Kontaktpunkte, bei B–C genau r und bei C–C genau r−1. C–C setzt deshalb r≥1 voraus; dort ist das leere Wort verboten. Es gilt b+Σr=s. Die Knotengrade des Kerns, die Rekonstruktionszahlen und die Gesamtzahl der 17 Körper müssen zusammenpassen. An einem hochgradigen Kontaktpunkt ist zudem die tatsächliche Paar-/Wandkraftzerlegung mitzuführen; ein beliebiges kraftbalanciertes Inzidenzsystem ohne physisch zulässige Drucknormalen wäre eine weitere Relaxation.

Kontaktpunkt-Koaleszenzen müssen als eigene Typen vorkommen; ein Enumerator darf weder allgemeine Position noch isolierte algebraische Lösungen voraussetzen. Eine Spiegelung darf nur gemeinsam auf die ganze Packung angewandt werden. Die Umkehr eines Kettenworts ist eine Änderung seiner gewählten Leserichtung, keine selbstständige Spiegelung einzelner Quadrate.

Der Bericht liefert eine endliche lokale Kettenbibliothek und neue notwendige Topologiebedingungen. Die Zahl tatsächlich verbleibender vollständiger planarer Kerntypen wurde damit **noch nicht** bestimmt. Selbst höchstens 50 Knoten und 100 Kanten bedeuten nicht, dass ein Realisierungssolver die vollständige Familie in Wochen abarbeiten kann. Eine ehrliche nächste Kalkulation müsste die vollständigen zulässigen Kerne generieren, ihre Wort-/Label-/Kontaktzuordnungen kontrollieren und die geometrischen Restfälle einschließlich Rattlern messen. Es gibt keinen Server-GO allein aus diesen Größen.

**Zusätzliche unabhängige Größenverschärfung.** Jede positive physische Wrench gehört zu genau einem Angriffspunkt und erzeugt dort höchstens zwei Inzidenzen, auch bei einer Wandlast mit W als Gegenkörper. Ein Kontaktpunkt vom Grad zwei benötigt deshalb mindestens eine, vom Grad drei oder vier mindestens zwei Wrenches. Daraus folgt die stärkere gemeinsame Zählbedingung

q_2+2q_3+2q_4≤m≤3s+1.

Eine Ecke mit zwei verschiedenen Wandlasten verletzt diese Schranke nicht; sie erhöht nur die tatsächliche Zahl der Wrenches. Somit hat der Kern höchstens

b+q_3+q_4+1≤b+floor((3s+1)/2)+1≤44

Knoten. Seine Kantenanzahl ist genau e_core=q_2+3q_3+4q_4−(s−b). Daher

e_core≤m+(q_3+2q_4)−s+b≤4s+b−1≤84.

**44 Knoten und 84 Kanten ersetzen also die obigen ersten 50/100-Obergrenzen.** Die neue gemeinsame Wrenchzählung wurde vom unabhängigen Gegenleser vorgeschlagen und hier gegen beide Wandfälle geprüft. Sie liefert ebenfalls keine Laufzeitgarantie.

**Exakte Barriere gegen eine rein metrische Kettenelimination.** Fixiere die Endpunkte (1,1),(2,1) und Richtung f=(1,0). Das A-Quadrat ist dann [1,2]×[1/2+τ,3/2+τ], −1/2≤τ≤1/2. Alle diese Lagen haben dieselbe Kettenlänge, dieselben Endpunkte und dieselbe übertragene Kraft. Das feste weitere Einheitsquadrat [1,2]×[3/2,5/2] wird bei τ≤0 nicht im Inneren getroffen, bei τ>0 dagegen schon. Alles liegt im Container [0,467/100]². Optional können die beiden festen Anschlussquadrate [0,1]×[1/2,3/2] und [2,3]×[1/2,3/2] ergänzt werden; sie enthalten die vorgesehenen Endkontaktpunkte für alle τ und bleiben untereinander sowie zum Hindernis innen disjunkt. Die zulässigen τ∈[−1/2,0] bilden weiterhin ein echtes Kontinuum. Damit ist bewiesen: Eine endliche Wort-/Längenliste beseitigt weder die geometrische Restdimension noch die externen Kollisionen. Das Beispiel ist ein exakt definiertes Teilsystem, keine Behauptung einer 17er-Packung unter U.

## 9. Ausgeführte exakte Zählung und unabhängige Prüfung

`count_chains.py` vergleicht sämtliche Ausdrücke ausschließlich in Q(√2) mit der rationalen Obergrenze V=4675531/1000000. Es entstehen folgende erlaubte Wortzahlen:

| Anzahl Kettenkörper | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| orientierte A/D-Wörter | 2 | 4 | 8 | 16 | 16 | 0 | 0 |

Das sind **46 nichtleere bzw. 47 einschließlich des leeren Wortes**. Bis auf Umkehr der gewählten Leserichtung bleiben 31 bzw. 32. Es gibt 18 verschiedene positive Längen a+b√2, bzw. 19 einschließlich null. Die Wortreihenfolge bleibt für Kollisionen mit anderen Körpern relevant; gleiche Länge erlaubt daher keine unbedingte Zusammenlegung der Wörter.

Bei fünf Körpern bleiben: ein Wort mit b=0; alle fünf mit b=1; sieben der zehn mit b=2 (die drei AA-Endvarianten scheiden aus); drei mit b=3 (beide Enden müssen D sein). Alle anderen Fünferwörter scheiden bereits durch Containment aus. Dies ist eine vollständige lokale Bibliothek, keine Zahl globaler Packungstypen.

Der zusätzliche Wandtest prüft **340** Fälle, nämlich die beiden Spektren für alle 170 Paare a,b mit 1≤a+b≤17. Kein Wert liegt im Zielintervall. Die nächstliegenden Werte der geprüften Übermenge sind unten 1+5√2/2 und oben 4+√2/2. Nicht jeder Spektralwert ist als reine Wandkette tatsächlich realisierbar; die Übermenge genügt für den Ausschluss des ganzen Intervalls.

Eigene Messung: 0,025263 Prozess-CPU-s und 0,025371 Wall-s, keine Solverabhängigkeit. Der Vorabauftrag und das Skript sind im Ergebnis gehasht. Ein unabhängiger Prüfer hat die Wörter und beide W-Spektren separat mit der sogar weiteren Obergrenze 4,68 und Untergrenze 4,66 nachgerechnet: gleiche Wortzahlen und ebenfalls null W-Spektraltreffer. Sein `INDEPENDENT_COUNT.json` und `independent_count.py` liegen neben den eigenen Artefakten. Er hat außerdem den vollständigen Beweis einschließlich freier Endkörper-Transversalparameter, isolierter Rekonstruktion, Kontaktpunkt-Artikulation und Kernzählgrenzen gegengelesen und keinen tragenden Fehler gefunden. Die abschließende Quellenhash-Review folgt separat.

## 10. Weiterer globaler Schnitt: genau ein Verzweigungskontakt ohne Verzweigungskörper

**Satz.** Im Zielintervall ist ein ausgewählter Stresskern mit b=0 und q_3+q_4=1 unmöglich. Zusammen mit dem reinen Kettenausschluss folgt: Jeder verbleibende Kern besitzt entweder mindestens einen Körper mit wenigstens drei belasteten Kontaktpunkten oder mindestens zwei hochgradige Kontaktpunkte.

**Beweis.** Bezeichne den einzigen hochgradigen Kontaktpunkt mit p. Nach der Kontraktion verbleiben nur p und W. Eine p–p-Schlaufe hätte mindestens einen Zweikraftkörper (C–C verbietet das leere Wort), also eine strikt positive geradlinige Länge zwischen demselben geometrischen Punkt – unmöglich. Eine W–W-Schlaufe wäre ein eigener Körper-Kraftkomponent ohne Verbindung zu den p-Armen; sie ist durch die Wahl genau eines Komponenten ausgeschlossen. Es bleiben daher drei oder vier W–p-Arme, wobei auf einer Containerseite eine direkte W–p-Inzidenz ohne Kettenkörper möglich ist.

An einem Wandendpunkt im Inneren einer Seite ist die Kettenkraft achsenparallel. Enthält das Endquadrat dagegen eine Containerecke, müssen seine beiden dortigen Seiten mit den Containerseiten übereinstimmen: Sein 90°-Innenwinkel muss in den ebenfalls 90° großen Containerwinkel passen. Das Quadrat ist also achsenparallel. Nach der Zweikraftklassifikation ist seine Kraftrichtung dann eine Achs- oder eine 45°-Diagonalenrichtung. Folglich haben alle nichtleeren W–p-Arme Richtungen aus den acht Achs-/Diagonalstrahlen.

Zunächst liege p im Containerinneren. Ein diagonaler Arm zu einer Ecke ist nur möglich, wenn p auf der zugehörigen Containerdiagonalen liegt. Liegt p auf keiner Diagonalen, sind alle Arme achsenparallel. Am Kontaktpunkt summieren sich die positiven, zu den jeweiligen Wandenden gerichteten Kettenkräfte zu null. Daher müssen wenigstens zwei Arme antipodale Achsrichtungen haben. Ihre Längen addieren sich zu L, also L=a+b√2 mit nichtnegativen ganzen a,b.

Liegt p auf genau einer Containerdiagonalen, transformiere gemeinsam zu p=(t,t), t≠L/2. Die verfügbaren Richtungen sind ±e_x, ±e_y und ±(1,1). Ein antipodales Achspaar liefert wieder L als Summe zweier Kettenlängen; ein antipodales Diagonalpaar liefert √2L als solche Summe. Fehlt jedes antipodale Paar, kann eine positive Vektorsumme nur mit den Richtungen {−(1,1),+e_x,+e_y} oder deren gleichzeitigem Negativen verschwinden; gleiche Richtungen dürfen mehrfach vorkommen und ändern das Argument nicht. Dann ist L die Summe einer Achsarmlänge und einer Diagonalarmlänge geteilt durch √2. In allen Fällen gilt

L=A+K/√2 mit nichtnegativen ganzen A,K.

Liegt p im Containerzentrum, führt schon jeder vorhandene diagonale Arm zur Gleichung L=√2ℓ für seine Kettenlänge ℓ; diese hat dieselbe Form. Gibt es keinen diagonalen Arm, gilt der Achspaarfall.

Liegt p im Inneren einer Containerseite, sind höchstens zwei Körper dort möglich; der hochgradige Punkt hat also zusätzlich die direkte W-Inzidenz. Kein Arm von einem solchen Punkt zu einer Containerecke kann 45°-Richtung haben. Alle Kettenarme sind achsenparallel. Die positive Wandnormalkomponente der direkten W-Inzidenz muss durch mindestens einen normal zur gegenüberliegenden Wand verlaufenden Arm ausgeglichen werden. Dessen Länge ist L und hat wieder die genannte Form. Eine Containerecke kann mit einem W und höchstens einem Körper gar kein hochgradiger p sein.

Es bleibt eine rein exakte Spektralfrage. Für 0<L≤V=4,675531 und L=A+K/√2 gilt A+K≤√2L<7; folglich A+K≤6. Alle diese Möglichkeiten sind deshalb im bereits vollständig geprüften Diagonalspektrum der 340 Fälle enthalten, selbst wenn die Umformung von Armlängen zunächst größere Koeffizienten erzeugt hätte. Dort gibt es keinen Wert in (4,66001,V]. Das ist der gesuchte Widerspruch. ∎

Dieser Schnitt schließt eine ganze universell definierte Kernfamilie aus. Er besagt nicht, dass alle übrigen Kerne E1-ähnlich oder endlich starr sind. Insbesondere sind ein Verzweigungskörper oder mehrere Verzweigungskontakte weiterhin nicht klassifiziert.

## Quellenstatus

Übernommen: G5 `kkt_frameworks.tex`, Propositionen `global`, `cut`, `local`, `vertex`, sowie der unabhängig geprüfte neue physische Kontaktsatz. Neu hier vollständig bewiesen: Kontaktpunkt-Artikulationsausschluss, genaue A/D-Kinematik, vollständige Kettenrekonstruktion, Endkörper-Containmentabschätzung und die daraus folgende Fünfergrenze. Die exakte diskrete Zählung wird mit Quellenhash und Messwerten in `RESULT.json` festgehalten.
