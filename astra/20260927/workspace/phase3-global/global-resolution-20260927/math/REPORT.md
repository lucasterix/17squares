# Globale Reduktion: was bewiesen funktioniert und was weiterhin fehlt

27.09.2026. Unabhängige Mathematikprüfung; Originalquellen unverändert. Die vorausgesetzte Front ist 4,66001 < s₁₇ ≤ U, U ≈ 4,675530093604550951634. Keine neue globale Untergrenze und kein globaler Optimalitätsbeweis in diesem Bericht.

## Ergebnis

**Eine vollständige endliche algebraische Reduktion existiert bereits auf Satzebene. Eine kleine, innerhalb von Wochen oder wenigen Monaten abarbeitbare Reduktion folgt daraus nicht.** G5 beweist notwendige Kontaktkräfte für jeden tatsächlich gültigen Separationszweig und die Endlichkeit der kritischen Seitenlängen. Unten stehen ein vollständiger eigenständiger Beweis, eine saubere algebraische Größenrechnung und ein daraus folgendender theoretischer Ein-Schwellen-Satz. Keiner dieser Sätze behauptet Katalogvollständigkeit, starre Minimierer oder generische KKT-Punkte.

Der konkret nachgeforderte zweite Minimiererpilot wurde durchgeführt: **0/9 ganze Unter-U-Boxen, 0/154 vollständig untersuchte Kontaktzweige geschlossen**. Die ursprünglichen neun Dualhindernisse benutzen sämtlich mehr als ein Separationsstück auf mindestens einem Paar; sie sind also kein Beweis gegen eine getrennte Behandlung. Aber das vollständige Trennen genau dieser problematischen Paare verbessert den vorliegenden Filter hier nicht. Die kleinen Zweigzahlen waren beherrschbar; die unveränderte Intervallüberabschätzung und der begrenzte Vektorentwurf liefern weiterhin keinen Abschluss. Welche weitere Verstärkung genügt, ist nicht bewiesen. Alle 154 Ergebnisse sind OPEN, keine geometrischen Ausschlüsse.

Ein uniformer positiver Abstand zum Ziel außerhalb der Endspiele lässt sich aus Kompaktheit gewinnen, **wenn** alle relevanten stationären Packungen bei L≤U bereits universell in diesen Endspielen liegen. Dieser Deckungssatz fehlt. Die Voraussetzung durch Kompaktheit oder durch einen Basinkatalog zu ersetzen wäre ein Zirkelschluss.

## 1. Vollständiger Reduktionssatz ohne Regularitätsannahme

Es seien n geschlossene Einheitsquadrate mit disjunkten Inneren im Container [0,L]². Berührung ist erlaubt. Quadrat i hat Zentrum cᵢ und Orientierung θᵢ; wᵢₖ bezeichnet einen seiner vier Eckvektoren relativ zum Zentrum. Die äußeren Einheitsnormalen des Quadrats b seien νᵦⱼ, j=0,…,3.

Wandzeilen sind die Koordinaten der Eckpunkte bzw. L minus diese Koordinaten. Für ein Paar a,b und eine gewählte Kante von b ist ein Separationsstück durch die vier Ungleichungen

gₐₖ;ᵦⱼ = νᵦⱼ · (cₐ − cᵦ + wₐₖ) − 1/2 ≥ 0, k=0,…,3,

gegeben. Je Paar stehen acht Stücke zur Auswahl: vier Kanten bei jeder der beiden Rollenverteilungen. Der Separationsachsensatz für konvexe Polygone besagt genau, dass die Vereinigung dieser acht Stücke die Nichtüberlappung beschreibt. Ein gültiger Zweig σ wählt für jedes Paar ein tatsächlich erfülltes Stück. Alle Wandzeilen gelten zusätzlich.

**Satz 1.** Jeder lokale Minimierer von L und jede dort gültige Auswahl σ besitzen nichtnegative Multiplikatoren λ auf den aktiven Zeilen mit

e_L = Σ λ_g ∇g.

Es gibt eine solche Darstellung mit höchstens 3n+1 positiven Multiplikatoren. Außerdem gilt Σλ_g≤2L und insbesondere 0≤λ_g≤2L. Für n=17 genügen daher höchstens 52 aktive Zeilen. Die Aussage gilt auch für Kantenkontakte, Mehrfachkontakte, Slider und Rattler.

**Beweis.** Wir rechnen zunächst in lokalen Koordinaten (c₁,…,cₙ,θ₁,…,θₙ,L); eine periodische Winkelrepräsentation erzeugt keine physische Randbedingung. Sei v die gemeinsame Dilatation aller Zentren und des Containers, bei festgehaltenen Winkeln: v=(c₁,…,cₙ,0,…,0,L).

Für eine aktive Wandzeile ist ∇g·v die Halbausdehnung hᵢ in Wandnormalenrichtung. Für ein Einheitsquadrat gilt 1/2≤hᵢ≤√2/2. Für eine aktive Zeile eines **gültigen** Paarstücks ist der berührende Eckpunkt der extremale Eckpunkt in der Normalenrichtung. Daher gilt ∇g·v=1/2+hₐ(νᵦⱼ)≥1. Diese Aussage setzt die Gültigkeit des ganzen Stücks voraus; ein beliebiger einzelner Eckpunktkontakt genügt nicht.

Der von den endlich vielen aktiven Gradienten erzeugte Kegel ist abgeschlossen. Läge e_L außerhalb dieses Kegels, gäbe es durch lineare Kegeltrennung einen Vektor d mit e_L·d<0 und ∇g·d≥0 für alle aktiven Zeilen. Addiert man ein hinreichend kleines positives Vielfaches von v, bleibt die L-Ableitung negativ und sämtliche aktiven Zeilen erhalten eine strikt positive Ableitung. Entlang eines hinreichend kurzen glatten Weges bleiben folglich alle aktiven Ungleichungen erfüllt. Die endlich vielen inaktiven Zeilen bleiben wegen ihres positiven Abstands ebenfalls erfüllt. Der Weg bleibt im gewählten Separationszweig und ist somit eine echte Packungsbewegung mit kleinerem L. Das widerspricht lokaler Minimalität. Also liegt e_L im Kegel und die behaupteten λ existieren.

Skalarprodukt mit v ergibt L=Σλ_g(∇g·v)≥(1/2)Σλ_g. Die Schranken folgen. Schließlich kann man aus jeder positiven Darstellung durch Eliminieren linear abhängiger Gradienten eine Darstellung mit linear unabhängigem Support gewinnen. Der lokale Koordinatenraum hat Dimension 3n+1. ∎

Dies ist der Kern der vorhandenen G5-Lemmata zur Dilationsregularität und zu Vertex-Stresses, hier ohne einen unbewiesenen KKT-Regularitätsverweis hergeleitet. G5 liefert darüber hinaus verbundene Supports, Wandpaarung und ein Anheftungslemma. Keine dieser Aussagen macht die Kontaktgleichungen automatisch null-dimensional.

## 2. Tatsächlich endliche algebraische Rootreduktion

**Satz 2.** Für eine feste rationale obere Schranke V auf L bilden die Seitenlängen aller echten Packungen, die für irgendeinen gültigen Separationszweig einen Stress wie in Satz 1 besitzen, eine endliche Menge reeller algebraischer Zahlen. Diese Menge enthält s₁₇, sofern eine Packung unter V bekannt ist.

**Beweis einschließlich algebraischer Kodierung.** Schreibe jede Orientierung als (aᵢ,bᵢ)=(cos θᵢ,sin θᵢ), aᵢ²+bᵢ²=1. Das vermeidet Winkelchart-Ränder vollständig. Es gibt 4n+1 geometrische reelle Variablen: 2n Zentren, 2n Orientierungskoordinaten und L. Wandzeilen sind linear, Paarzeilen haben Grad höchstens zwei. Nichtüberlappung bleibt die endliche Disjunktion der acht ganzen Stücke je Paar.

Fixiere einen Support A mit m≤3n+1 Zeilen, der für jedes Paar nur Zeilen eines einzigen ausgewählten Stücks verwendet. Die vollständige Packungsbedingung sowie die Gültigkeit dieses ausgewählten Stücks bleiben Teil der Formel. Füge g=0 für g∈A, nichtnegative Multiplikatoren λ und Normalmultiplikatoren μ für die n Kreisgleichungen fᵢ=aᵢ²+bᵢ²−1=0 hinzu. Die intrinsische Stressgleichung ist äquivalent zu

e_L = Σ_{g∈A} λ_g ∇g + Σᵢ μᵢ ∇fᵢ

im eingebetteten Koordinatenraum. Alle Gleichungen haben Grad höchstens zwei. Es gibt 5n+1+m Variablen und ebenso viele Gleichungen: n Kreisgleichungen, m Kontaktgleichungen und 4n+1 Gleichgewichtskoordinaten. Bei n=17 sind es höchstens 138 Variablen. **Gleich viele Gleichungen und Unbekannte impliziert hier keine isolierten Lösungen.**

Die Multiplikatoren können kompakt beschränkt werden: Σλ≤2V aus Satz 1. Für eine aktive gültige Zeile hat die radiale Orientierungsableitung eines beteiligten Quadrats Betrag höchstens 1 (bei der tragenden Kante 1/2, beim berührenden Quadrat höchstens √2/2, an einer Wand ebenfalls höchstens √2/2). Radiales Skalarprodukt der jeweiligen Gleichgewichtskoordinaten ergibt daher |μᵢ|≤(1/2)Σλ≤V. Mit 0≤L≤V, den geschlossenen Wandbedingungen, den Einheitskreisen und diesen Multiplikatorgrenzen ist jeder zulässige angehobene Supportbereich abgeschlossen und beschränkt. Die Disjunktionen für die übrigen Paare sind endlich und geschlossen.

Der Bereich ist semialgebraisch über den rationalen Zahlen. Er hat endlich viele semialgebraische zusammenhängende Komponenten; jede lässt sich durch stückweise C¹ semialgebraische Wege verbinden. Auf jedem glatten Wegstück bleiben fᵢ=0 und g=0 für g∈A. Skalarprodukt der Gleichgewichtsidentität mit der Wegableitung ergibt deshalb dL/dt=Σλ_g dg/dt+Σμᵢ dfᵢ/dt=0. L ist auf jeder Komponente konstant. Es gibt endlich viele Supports, also insgesamt endlich viele L-Werte. Ihre Menge ist eine endliche semialgebraische Teilmenge von R, definiert über Q; jeder Wert ist folglich algebraisch. Existenz eines globalen Minimierers folgt aus der kompakten vollständigen Packungsdomäne und der bekannten oberen Konstruktion; Satz 1 setzt ihn in diese Menge. ∎

Die verwendeten Standardfakten über semialgebraische Mengen sind dieselben wie in G5, Proposition `const`. Projektion/Quantorenelimination und endliche Triangulierbarkeit sind in [Saugata Basus Vorlesung zur algorithmischen semialgebraischen Geometrie](https://www.math.purdue.edu/~sbasu/OWF09/lecture1.pdf), S. 2–3, dargestellt. Hier wird daraus keine kleine Komplexitätsschranke behauptet.

Eine explizite, sehr grobe endliche Anzahl der möglichen Supports ist verfügbar: 16·17+32·C(17,2)=4624 verschiedene Zeilen und daher höchstens

Σ_{m=0}^{52} C(4624,m) = 358293416213947472375095703124164114494698955349302600940568912451959438984713096911634141738888766173050295952828511500896.

Das ist eine reine Obermenge, etwa 3,58·10^122. Sie ignoriert viele Konsistenzregeln und ist **keine Laufzeitprognose oder untere Schranke**. Umgekehrt darf man bei den quadratischen Systemen nicht einfach eine Nullstellenzählung für null-dimensionale Systeme anwenden: Die positiven Dimensionen sind gerade ein Kernproblem. Alle 17 Quadrate müssen in der Formel verbleiben. Ein Stress auf k<17 Quadraten ersetzt das Platzierungsproblem der übrigen 17−k Quadrate nicht.

**Korollar: ein theoretisch ausreichender rationaler Prüfpegel.** Es existiert ein rationales T mit 4,66001<T<U, so dass s₁₇=U genau dann gilt, wenn bei Seitenlänge T keine Packung existiert. Ein solches T ist aus einer vollständigen exakten Berechnung der kritischen L-Werte algorithmisch bestimmbar.

Beweis: Wähle T größer als sämtliche kritischen Werte unter U und kleiner als U; wegen ihrer Endlichkeit ist das möglich. Gäbe es irgendeine bessere Packung, hätte der globale Minimierer einen kritischen Wert ≤T und könnte unverändert in den größeren Container T gesetzt werden. Eine Packung bei T wäre umgekehrt selbst besser als U. ∎

**Der konkrete Prüfpegel ist damit noch nicht bekannt.** Insbesondere ist weder 4,67553 noch irgendein näherer Dezimalwert automatisch ausreichend. Zur Berechnung des hier bewiesenen Gaps muss die schwierige globale algebraische Information tatsächlich gewonnen werden. Existenz und prinzipielle Berechenbarkeit lösen die geforderte Wochen-/Monatskalkulation nicht.

## 3. Kontaktzweige, Kompaktheit und endliche Zertifikatsdeckung

An einem Minimierer muss Satz 1 für **jede** dort gültige Auswahl gelten. Um einen konkreten möglichen Minimierer auszuschließen, reicht daher eine gültige Auswahl mit zertifiziertem Abstieg. Man darf eine Auswahl aber nicht stillschweigend als gültig voraussetzen, nur weil sie in einer Intervallbox noch möglich ist.

Eine korrekte disjunktive Zertifikatsform ist: Alle echten Packungen in einer Box liegen in der Vereinigung ihrer ausdrücklich angegebenen Zweigdomänen; in jeder Zweigdomäne gilt entweder EMPTY, ein strikter zulässiger Abstieg oder ein importiertes Endspiel mit Schluss L≥U. Unterschiedliche Zweige dürfen unterschiedliche Abstiegsrichtungen benutzen. Positive Multiplikatoren auf der **Vereinigung** alternativer Zeilen sind dagegen nur ein Hindernis gegen diesen vereinigten linearen Test.

**Satz 3 (endliche globale Zertifikatsübergabe).** Sei die vollständige Rootdomäne einschließlich aller freien Winkel, Labels und Ränder durch endlich viele Boxen gedeckt. Jede Box werde vollständig durch die eben genannten gültigen Blattarten geschlossen. Dann gilt s₁₇≥U.

Beweis: Eine bessere Packung würde wegen Kompaktheit einen globalen Minimierer mit L<U liefern. Dieser liegt in einer gedeckten Box und einem gültigen Zweig. EMPTY widerspricht seiner Existenz, das Endspiel widerspricht L<U und strikter Abstieg seiner Minimalität. ∎

Wichtig: Die Abstiegsbewegung darf die Suchbox und ihren Winkelchart verlassen; diese sind keine physischen Wände. In den Implementierungen ist die Winkelkomponente dθ/dε im Bogenmaß, nicht dt/dε für den Halbwinkelparameter t. Die Originalpackungsbedingungen bestimmen die Bewegung.

Für einen Kompaktheits-Gap verwende man die **abgeschlossene existenzielle** stationäre Hülle K aus Satz 2 mit V>U. Ist E eine offene Vereinigung sounder Endspielumgebungen und ist wirklich bewiesen, dass K∩{L≤U}⊆E, so ist K\E kompakt und hat, falls nichtleer, minimales L>U. Also existiert ein positiver uniformer Rest-Gap. Der Deckungsnachweis K∩{L≤U}⊆E ist dabei die entscheidende zusätzliche Leistung, nicht die Folgerung aus Kompaktheit.

Die stärkere Menge „Stress für jede gültige Auswahl“ sollte nicht ungeprüft als abgeschlossen behandelt werden: Beim Grenzübergang können neue gültige Zweige hinzukommen. Allgemeines exaktes Warnbeispiel: F₁={L≥1}, F₂={x≥1,L≥1/2}. Punkte (x,1) mit x<1 sind lokale Minimierer der Vereinigung nahe x=1, ihr Grenzpunkt (1,1) nicht. Beide gültigen Zweige erfüllen dort eine strikte Dilationsrichtung. Die Menge aller lokalen Minimierer bzw. aller für jeden gültigen Zweig stationären Punkte muss also selbst bei solchen endlichen glatten Disjunktionen nicht abgeschlossen sein. Dies ist ein allgemeines Gegenbeispiel zur Kompaktheitsargumentation, keine Behauptung einer solchen Degeneration bei 17 Quadraten.

Auch ein offenes Zielintervall L<U ist nicht kompakt. Ein numerischer Katalog, endlich viele Near-U-Punkte oder eine endliche Folge steigender Untergrenzen liefern keine fehlende Gleichheitsdeckung. Weitere optimale Familien bei L=U sind bisher ebenfalls nicht global ausgeschlossen.

## 4. Durchgeführter kompatibler Zweigpilot

Die Aufgabenregistrierung steht in `TASK.md`, Quellenhashes in `BRANCH_FREEZE.json`. Verwendet wurden genau die neun vorab vorhandenen Unter-U-Boxen aus Wave 1 mit rationalem L-Intervall [4,669;4,67553] und freien Winkelintervallen.

Die Vorprüfung `audit_branch_obstructions.py` rechnete rational: Alle neun alten Dualsupports enthalten 1–4 Paare mit verschiedenen Stücken. Keiner ihrer Mittelpunkte ist eine echte Packung im Zielcontainer; auf keinem sind sämtliche belasteten Zeilen aktiv. Die alten Identitäten waren korrekte Hindernisse gegen den vereinigten Intervallzeilentest, aber keine geometrischen KKT-Zeugen.

Im neuen Pilot wird an sämtlichen so identifizierten Paaren über **alle** Stücke verzweigt, deren vier Intervallobergrenzen nichtnegativ sind. Nur ein strikt negatives Zeilenmaximum entfernt ein Stück. Die kartesische Auswahlmenge deckt dadurch jedes tatsächlich gültige Stückmuster; Gleichheitsfälle bleiben enthalten. An ausgewählten Paaren bleiben nur die potenziell aktiven Zeilen des jeweiligen ausgewählten Stücks geschützt. Andere Paare behalten den vorherigen konservativen Schutz. Schon gleichmäßig strikt getrennte Paare brauchen keine aktive Zeile.

Für einen hypothetisch akzeptierten Vektor v mit dL=-1 muss jede geschützte gerichtete Ableitung eine strikt positive **rationale** Intervalluntergrenze haben. Bei einer tatsächlichen Packung in diesem Zweig steigen damit alle aktiven realen Bedingungen; inaktive Bedingungen haben lokal Reserve. Ein kurzer Weg mit θ(ε)=θ+εω und c(ε)=c+εδc bleibt im gültigen Stück und senkt L. Das beweist den branchbedingten NO_MINIMIZER-Schluss ohne künstliche Boxwandannahme.

| Box | vollständige Zweige | NO_MIN-Zweige | offene Zweige |
|---|---:|---:|---:|
| transit120_wide | 32 | 0 | 32 |
| transit420_wide | 32 | 0 | 32 |
| basin0_primary | 2 | 0 | 2 |
| basin1_primary | 8 | 0 | 8 |
| basin2_primary | 4 | 0 | 4 |
| basin3_primary | 4 | 0 | 4 |
| basin4_primary | 32 | 0 | 32 |
| basin5_primary | 32 | 0 | 32 |
| basin7_primary | 8 | 0 | 8 |
| Gesamt | 154 | 0 | 154 |

Baseline: 0/9 ganze Boxen geschlossen. Neu: ebenfalls 0/9. Kein Zeitabbruch, kein ausgelassener Zweig. Die LP-Entwurfsmargen liegen ungefähr zwischen −0,19935 und −0,18945; diese Zahlen sind **FLOAT-Diagnostik**, keine exakten Unmöglichkeitszertifikate. Die LP-Vektorsuche behielt |vⱼ|≤20 aus dem Basispiloten. Der beobachtete Misserfolg beweist deshalb weder Nichtexistenz anderer Abstiegsrichtungen noch die Unmöglichkeit stärkerer Zweigkontraktion.

Kosten: Vorprüfung 0,320923 CPU-s; Hersteller 3,562933 CPU-s; separater rationaler Scope-/Coverage-Replay 2,748409 CPU-s; Zusatzkontrollen 0,022757 CPU-s. Insgesamt 6,655022 gemessene CPU-s der eigentlichen Läufe. Der Runtime-Start liegt wie üblich vor den Python-internen Timern; zwei fehlgeschlagene Importversuche mit ungeeigneten Python-Umgebungen verursachten zusätzlich zusammen ungefähr 0,412 s gemeldete Wallzeit und erzeugten keine Forschungsresultate. Keine Serverrechnung.

Der Replay akzeptiert 154 korrekt als OPEN markierte Records und die vollständige Stückdeckung. 18 gezielte Scopekontrollen verwerfen fehlende Zweige bzw. falsche Stückschlüssel. Weil kein primäres positives Zertifikat entstand, wurde separat die schon bekannte lockere Vierer-Gridkontrolle akzeptiert und vier Mutationen abgewiesen. Diese Kontrolle ist reine Infrastrukturvalidierung. Sie erhöht den Zähler 0/9 nicht. Der Checker verweigert `-O/-OO`.

Ein erneuter unabhängiger menschlicher/Agenten-Scopeaudit wurde angefragt. Das Produktionsskript und der separate Replay teilen die gepinnte rationale Geometrie; sie sind keine unabhängig entwickelten Implementierungen. Da alle primären Blätter OPEN bleiben, wird aus diesem Lauf ohnehin kein geometrischer Ausschluss übernommen.

## 5. Die vorhandenen Struktursätze liefern keine fehlende Typvollständigkeit

- **G1:** Punktweise Ketten können an fast beliebigen getrennten Quadraten konstruiert werden. Eine scharfe punktweise Rechnung liefert keine uniforme Boxdeckung. Die vorhandenen analytischen Radiusgrenzen und die Transitschwierigkeiten widersprechen der Hoffnung, allein viele Kettensamples würden eine globale Typreduktion ergeben.
- **G3:** Die starken Ring-/Rahmen-/Zentralhypothesen sind numerische Censusbefunde, keine Sätze. Mehrere einfachere Winkel- und Eckhypothesen haben bereits exakte Gegenbeispiele. Es wäre unzulässig, sie als globale Vorfilter einzubauen.
- **G5:** Die Sätze 1–2 sind substanziell. Eine bloße Aufzählung generisch starrer Vollkontakte wird aber weder Slidern noch Rattlern gerecht. Vorhandene k<17-Kontaktgerüste unter U illustrieren zusätzlich das noch zu lösende Restplatzierungsproblem. Die historischen Censuszahlen sind keine vollständige Komponentenzählung.
- **G11:** Der universelle Potentialbaum-Satz liefert eine gültige Schranke für tatsächlich vorliegende Relationen. Der scharfe E1-Spezialsatz setzt diese Relationen und sein Winkelmuster voraus. Die dokumentierten exakten Gegenbeispiele nach sehr kleiner Blockdrehung zeigen, dass die 19 Relationen allein den offenen Winkelbereich nicht tragen. Die Zusatzstruktur darf nicht weggelassen werden.
- **S1/SEMI-E1:** Das Endspiel ist echt, jedoch konditional. Der importierte Radius betrifft 13 bestimmte Kernlabels relativ zur exakten E1-Referenz, mit Winkelkonvention und gemeinsamem Rahmen. Der größere Satz bis 17/500 macht ein um eine verschobene LP-Referenz gemessenes W<17/500 nicht ausreichend. Die reale Restkachel verletzt die verfügbare rechteckige Inklusion; dies ist keine bessere Packung.
- **S2:** Festwinkel-Oracle und Sampling von Suchbäumen lösen die freie globale Winkel- und Endpunktdeckung nicht. Knuth-Mittelwerte sind keine zertifizierten oberen Gesamtkosten.

Primärquellen: `baseline-solo/phase2/G/g1-chain-coverage/RESULT.md`, `G/g3-structure-census/RESULT.md`, `G/g5-kkt-enum/tex/kkt_frameworks.tex` samt RESULT, `G/g11-chain2d/RESULT.md`, `S1/s13-semi/tex/semi_e1.tex`, `S2/s2-engine/RESULT.md`; ferner `phase3-global/wave1-20260927/minimizer/RESULT.md` und `endgame/RESULT.md`. Der vorliegende Bericht ersetzt keine vollständigen Replays dieser importierten Beweispakete.

## 6. Einordnung des neuen globalen Vierer-Hindernisses

Root meldet neue exakte Packungszeugen für alle 2380 Vierer-Teilklassen einer bestimmten groben 17er-Zuweisung bei L₀=4,67; ein separater unabhängiger Replay prüft diese Zeugen. Die folgende mathematische Transportaussage ist korrekt und wurde hier unabhängig geprüft.

Bei festen Orientierungen und α=(L−1)/(L₀−1)≥1 setze komponentenweise c′=1/2+α(c−1/2). Beide Wandabstände transformieren als 1/2+α(d−1/2). Wegen der Mindesthalbausdehnung 1/2 bleiben sie groß genug. Relative Zentrenvektoren skalieren mit α, während die projizierten Halbausdehnungen unverändert bleiben. Jede ursprüngliche Separationsachse trennt deshalb weiterhin. Der normierte Tileparameter (c−1/2)/(L−1) bleibt gleich; Orientierungsbins bleiben gleich.

**Scope:** Bestätigen sich die gemeldeten vollständigen Zeugen, kann keine NoGood-Klausel, deren Gültigkeit aus geometrischer Unmöglichkeit einer solchen Teilpackung auf höchstens vier Literalen folgt, die volle grobe 17er-Zuweisung ausschließen – bei keinem L∈[4,67,U). Auch logische Folgerungen allein aus diesen lokal erzeugten Klauseln ändern das nicht: Die Zuweisung erfüllt bereits alle Ausgangsklauseln. Nicht erfasst sind kurze Klauseln, die durch ein globales Nichterweiterbarkeitsargument bewiesen wurden, größere Cluster, feinere Zellen, gekoppelte globale Einschränkungen oder Endspielübergaben. Die Viererzeugen sind keine gemeinsame 17er-Packung.

Dieser präzise Scope ist für die Wochen-/Monatsfrage relevant: Eine noch vollständigere Bibliothek derselben lokalen Vierer-Unmöglichkeiten behebt diese konkrete Barriere nicht. Es fehlt eine stärker gekoppelte Aussage.

## 7. Welche Leistung einen kalkulierbaren Globalweg tatsächlich liefern würde

Der derzeit belegte Mechanismus ist: vollständige Rootdomäne → sounde gemeinsame Fallzerlegung → beweisbare lokale/global gekoppelte Ausschlüsse oder zertifizierter Minimiererabstieg → vollständiger Endspieltransfer. Die einzelnen Pfeile funktionieren dort, wo ihre Voraussetzungen bereits bewiesen sind. Die erste universelle Reduktion bis zu einer kleinen Restfamilie ist offen.

Ein wissenschaftlich belastbares GO innerhalb des gewünschten Computehorizonts braucht mindestens eines der folgenden neuen Ergebnisse, einschließlich unabhängiger Prüfung:

1. Einen globalen Struktur-/Stabilitätssatz, der jeden Minimierer im ganzen Intervall (4,66001,U] in explizit vorhandene Endspiele oder eine nachweislich kleine, vollständig definierte Restfamilie zwingt. Kein Katalogargument, keine generische Starrheit und keine implizite E1-Wortannahme.
2. Einen vollständigen endlichen Abstraktions- und Verfeinerungsbeweis mit einer tatsächlich bezifferten maximalen Restarbeit, in dem grobe Überlebensklassen wie die neue Vierer-Klasse durch neue korrelierte Unmöglichkeits- oder Nichterweiterbarkeitszertifikate geschlossen werden. Verbesserte Kosten pro Test allein reichen nicht.
3. Einen explizit zertifizierten kritischen Wert-Gap aus Satz 2 plus einen global ausführbaren Ausschluss am dadurch gerechtfertigten rationalen Prüfpegel. Das wäre ein alternativer Endpunktweg. Die bloße Existenz dieses Gaps ist noch kein solcher Nachweis.

Für den Minimiereransatz zeigt der durchgeführte Pilot den nächsten fehlenden Schritt konkret: Stückhypothesen müssten zur **korrelierten geometrischen Kontraktion** oder zu wechselnden lokalen Richtungen genutzt werden; nur das Entfernen alternativer Rows genügte in 154/154 Fällen nicht. Vor einem weiteren großen Lauf wäre ein genau solcher neuer Mechanismus an denselben eingefrorenen Fällen nachzuweisen. Kein Server-GO aus den vorliegenden Zahlen und keine belastbare Zusage eines Beweises innerhalb weniger Monate.

## Reproduktion der neuen kleinen Läufe

Standardbibliothek: `python3 audit_branch_obstructions.py`, `python3 branch_check.py`, `python3 branch_controls.py` jeweils mit `PYTHONDONTWRITEBYTECODE=1`. Hersteller: Python aus `baseline-solo/phase1/venv/bin/python` mit vorhandenem NumPy/SciPy, ebenfalls ohne Bytecode-Schreiben. Alle Ausgaben bleiben in diesem math-Verzeichnis. Die Originale und die gepinnten Wave-1-Artefakte werden nur gelesen.
