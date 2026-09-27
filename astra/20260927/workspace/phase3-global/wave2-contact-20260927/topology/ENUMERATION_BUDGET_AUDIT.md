# Unabhängiger Audit: vollständige Kernaufzählung und ihre Größe

27.09.2026. **Eine vollständige diskrete Aufzählung ist jetzt exakt spezifizierbar, aber ihre praktikable Größe ist weiterhin nicht belegt.** Die bisherigen50/100-Grenzen lassen sich rigoros auf44 Kernknoten und84 Kernkanten verbessern. Das gemeinsame17-Körperbudget reduziert die naive unabhängige47-Wortwahl drastisch. Dennoch bleibt insbesondere der Fall mit17 verzweigten Körpern zulässig; dort hilft die Kettenreduktion überhaupt nicht bei den freien Körperwinkeln. Weder ein Wochenbudget noch ein Server-GO folgt daraus.

## 1. Neuer stärkerer, lokal prüfbarer Schnitt

An einem Kontaktpunkt mitd verschiedenen Inzidenzen braucht man mindestens⌈d/2⌉ positive Wrenches: Ein Paar- oder Wandwrench deckt höchstens zwei Inzidenzen ab. WandW zählt dabei wie im physischen Satz als eine Inzidenz. Mehrere Wrenches desselben Paars ändern diese Untergrenze nicht. Daher gilt zusätzlich

**q₂+2q₃+2q₄≤m≤3s+1.**

Das ist stärker als die bisher isoliert verwendete Schranke e≤2m, sobald Grad3-Kontakte vorkommen. Mitk=s−b unterdrückten Zweikraftkörpern undh=q₃+q₄ ergibt sich

V_core=b+h+1≤b+⌊(3s+1−q₂)/2⌋+1≤44.

Außerdem ist E_core=e−q₂−k=q₂+3q₃+4q₄−k. Zusammen mitq₃+2q₄≤2s−2 folgt

**E_core≤(3s+1)+(2s−2)−k=4s+b−1≤84.**

Die rein arithmetische Kombination s=b=17,q₂=0,q₃=20,q₄=6,m=52 erreicht44/84 und erfüllt die genannten Ganzzahlschranken. Das ist kein realisierter Graph oder eine Quadratpackung; es zeigt nur, dass diese vorhandenen Größenungleichungen allein keine weitere Verringerung erzwingen.

Ein zusätzlicher sicherer Merkmalsschnitt ist

q₂+2q₃+4q₄≤4s.

Begründung: Jeder ausgewählte physische Kontaktpunkt ist ein Endpunkt eines Kontaktsegments oder ein punktförmiger Kontakt und daher Vertex mindestens eines Quadrats. An einem inneren Grad3-Punkt sind mindestens zwei beteiligte Quadrate mitVertices präsent; an einem Seiten-Grad3-Punkt einschließlichW sind beide Körper Vertices. Ein Grad4-Punkt benötigt vier Quadratvertices. Verschiedene Kontaktpunkte verbrauchen verschiedene Vertices. Der Schnitt darf nur für die physische Endpunktdarstellung benutzt werden, nicht für einen beliebigen Stress mit frei gewählten inneren Angriffspunkten. Er schließt die oben genannte44/84-Ganzzahlkombination nicht aus.

## 2. Kettenwörter sind nicht unabhängig: exakte Budgetkopplung

Teile Kernkanten nach ihren Endknoten in B–B, B–C und C–C ein, wobeiB Körper oderW undC ein Kontakt-Verzweigungsknoten ist. Eine Kante mitr Kettenkörpern enthält jeweilsr+1,r,r−1 unterdrückte Kontaktpunkte. Daher

k=Σr=s−b,
q₂=k+E_BB−E_CC,
E_CC≤k.

Eine C–C-Kante hat zwingend ein nichtleeres Wort. B–B und B–C dürfen leere Wörter tragen, aber mit verschiedenen geometrischen Anschlusssemantiken. Für jede konkrete Kernkante wird eine Leserichtung festgehalten; Richtungsumkehr kehrt das Wort um. Sie erlaubt keine unabhängige Spiegelung der Geometrie.

Sei P(z)=1+2z+4z²+8z³+16z⁴+16z⁵ die bestätigte orientierte Wortbibliothek. Für einen Kern mitE Kanten ist die Zahl zulässiger Wortzuweisungen höchstens [z^k]P(z)^E; für C–C-Kanten ersetzt manP durchP−1. Zusätzlich werden s, Kontaktzählung, Eckmerkmale und rekonstruierte Graphbedingungen geprüft. Eine einfache äußere Grenze ist

[z^k]P(z)^E≤2^k·C(E+k−1,k),

weil jeder Körper höchstens zwei Buchstabenwahlmöglichkeiten hat und die Körperzahl aufE Kanten verteilt wird. Für E≤84 und höchstens17 Körper ergeben die exakt berechneten Koeffizienten

Σ_(k=0)^17 [z^k]P(z)^84 = 948603846884238895529537 <10^24.

Das ist bereits viel kleiner als47^84. Es ist trotzdem **kein gemessener Typcount**, sondern ein absichtlich breites Maximum überk, das auch mitb und Knotengraden unvereinbare Zuweisungen enthält. Wenn b17 ist, giltk0: Alle Wörter sind leer, sämtliche C–C-Kanten sind verboten. Gerade dieser Fall zeigt, dass eine große Kettenbibliotheksverbesserung keine entsprechende Reduktion der schwierigsten Körpergeometrie garantiert.

## 3. Konkreter vollständiger Enumerator

Ein einfacher Referenzenumerator kann folgende endliche Schleifen durchlaufen. Seine Aufgabe ist zunächst, vollständige exakte Zählungen und ablehnende Tests zu liefern; ein Geometriesolver ist dafür noch nicht nötig.

1. Wähle4≤s≤17 und0≤b≤s. Setze k=s−b. Durchlaufe h₃,h₄,q₂,m, die Euler-, Wrench-, Vertexbudget- und Kettenzählbedingungen erfüllen. Speichere die verwendeten Ungleichungen als maschinenprüfbare Ablehnungsgründe.
2. Erzeuge alle zusammenhängenden orientierten planaren Karten mit≤44 Knoten und≤84 Kanten, einem ausgezeichnetenW, b Körper-Verzweigungsknoten undh₃+h₄ Kontakt-Verzweigungsknoten der Grade3/4. Körper-Verzweigungen haben Grad≥3, W bleibt auch bei Grad2 erhalten. Generiere Multikanten ausdrücklich. Eine robuste Referenz kann über einen gewurzelten ebenen Spannbaum, geordnete Nichtbaum-Halbkantenslots und nichtkreuzende Paarungen erzeugen; kanonische Codes deduplizieren identische Karten.
3. Schleifen zunächst zulassen und danach beweisgestützt verwerfen: Eine Kernschleife expandiert zu einem Zyklus, der nur an einem Kernknoten am Rest hängt. Das widerspricht der bestätigten Artikulationsfreiheit, außer der ganze Graph wäre ein reiner Zyklus. Letzterer ist durch das W-Kettenspektrum ausgeschlossen. Alternativ genügt stets die Kontrolle am expandierten Graphen. Parallele Kanten bleiben erhalten; mindestens zwei verschiedene physische Wege können dieselben Kernendpunkte verbinden.
4. Ordne die vollständigen orientierten Wörter unterΣr=k zu. Expandiere jedes Wort gemäß der B–B/B–C/C–C-Anschlussregel. Prüfe, dass der expandierte Graph einfach, bipartit, planar und zweizusammenhängend ist und genau s Körper undq₂+h₃+h₄ Kontaktpunkte enthält. Diese Rückprüfung schützt gegen Fehler der Kontraktionskodierung. Insbesondere zwei leere B–C-Parallelen sind im einfachen expandierten Graphen unzulässig, während zwei leere B–B-Wege verschiedene zweifache Kontaktpunkte darstellen können.
5. Kennzeichne Kontaktpunkte als inneren Punkt, Seitenpunkt oder Containerecke. Prüfe die zugehörigen Gradgrenzen und eine mit der Außenfläche vereinbare zyklische Wandordnung. Weise jeder Körperinzidenz ein Vertex- oder Kantenmerkmal zu; die Kantenintervallgrenzen bleiben geschlossen. Bei Koaleszenzen werden identische geometrische Punkte in einem gemeinsamen Knotentyp dargestellt. Nicht ausgewählte zusätzliche geometrische Kontakte sind erlaubt.
6. Erzeuge an jedem Kontaktpunkt alle physisch zulässigen Paar-/Wandwrenchtypen; ihre Kräfte sind nicht automatisch entlang der Inzidenzstrecken gerichtet. Wähle positive Supports mit Gesamtzahl≤3s+1, normiert auf die rechte/obere L-Koordinate. Prüfe Kraft- und Momentengleichgewicht sowie die tatsächlichen gemeinsamen Kontaktbedingungen. Gemischte Separationsstücke desselben Paars bleiben zugelassen. Die restlichen Kräfte können alternativ als nichtnegative existenzquantifizierte Variablen ohne explizite Supportaufzählung geführt werden; das ist eine größere, sichere Realisierungsdomäne.
7. Rekonstruiere Ketten aus Endpunkt, gemeinsamer Richtung, Wort und A-Querparametern. Führe alle b Verzweigungskörper und alle17−s unbelasteten Quadrate als volle Posevariablen mit. Fordere sämtliche Wandbedingungen und Nichtüberlappungen aller17 Quadrate. Die Spiegelung/D4-Normalisierung wird nur global angewandt. Für einen besonders einfachen Vollständigkeitsnachweis zunächst alle Körperlabels zulassen; danach kann eine exakt definierte kanonische Beschriftung diese reine Symmetrie entfernen.

Eine planare Karte genügt als diskrete Kodierung; ihre gezeichneten Inzidenzkanten dürfen nicht in zusätzliche geradlinige Kraft- oder Längenbedingungen umgedeutet werden. Verschiedene Einbettungen dürfen entweder alle kodiert oder im geometrischen Realisierungssystem existenziell offen gelassen werden. Einfach nur eine beliebige Einbettung eines abstrakten Graphen auszuwählen und andere geometrisch zu verbieten wäre nicht vollständig.

## 4. Ehrliche kombinatorische Obergrenze

Es folgt eine beweisbare, grobe Obergrenze, **keine Prognose der tatsächlich verbleibenden Fälle**. Sie zeigt Endlichkeit und macht gleichzeitig sichtbar, warum ein reiner Endlichkeitsbeweis kein Rechenbudget begründet.

Eine zusammenhängende gewurzelte planare Karte mitV≥2 Knoten undE Kanten besitzt einen ebenen Spannbaum. Wähle ihn so, dass die ausgezeichnete W-Startkante zum Baum gehört. Die Zahl seiner Formen ist höchstens4^(V−1). Nach Aufschneiden des Baums ist sein Komplement eine Scheibe; die2r Enden der r=E−V+1 Nichtbaumkanten sitzen in2(V−1) geordneten Ecken. Ihre Verteilung hat höchstens2^(2E) Möglichkeiten. Die nichtkreuzenden Paarungen sind höchstens4^r. Somit genügen16^E Codes als äußere Grenze. Mehrere Codes derselben Karte sind hier erlaubt. Schleifen und Parallelen werden von diesem Encoding mit erfasst.

ÜberV≤44,E≤84, höchstens zwei Knotentypen außerhalbW, Körperlabels und sämtliche Körperbudget-Wortzuweisungen ergibt sich die Obergrenze

44·85·16^84·2^43·17!·Σ_(k=0)^17[z^k]P(z)^84.

Sie hat157 Dezimalstellen und ist kleiner als10^157. Als völlig unabhängige, schwächere Ersatzgrenze kann man statt planarer Karten alle gelabelten Multigraphen auf44 Knoten inklusive Schleifen aufzählen: Es gibt990 mögliche Endpunktpaare;84 Kantenmultimengen sind höchstensC(1073,84). Nach denselben übrigen Faktoren hat diese Ersatzgrenze182 Dezimalstellen. Keine der beiden Zahlen ist eine untere Komplexitätsschranke oder ein notwendiger Rechenaufwand.

Diese Zahlen zählen noch keine Kontakt-/Normalenmerkmale. Eine sehr grobe vollständige diskrete Erweiterung ist der Faktor8^104·9^52·2497^52: höchstens8 Vertex-/Kantenmerkmale je Körperinzidenz,9 Ortsarten je Kontaktpunkt sowie eine geordnete gepolsterte Liste von≤52 Wrenches aus höchstens52·6·8 Kontakt-/Paar-/Extremalnormalenoptionen. Mit diesem bewusst redundanten Faktor hat die obere Grenze477 Dezimalstellen. Bessere lokale Merkmalsfilter sind offensichtlich möglich, aber bislang nicht als komplette Zählung ausgeführt. Kontinuierliche Posen und Kräfte werden durch keine dieser Zahlen diskret gezählt.

`enumeration_bounds.py` und ENUMERATION_BOUNDS.json berechnen die Ganzzahlen exakt ohne Solver. Keine Prozesszeit wird von diesen Obergrenzen abgeleitet.

## 5. Was daraus als nächstes wirklich entscheidbar ist

Der zusätzliche Wrench-pro-Kontakt-Schnitt und die Körperbudget-Kopplung sind unmittelbar ausführbare, globale Typfilter. Sie rechtfertigen einen kleinen vollständigen Enumerator-Prototyp mit Prüfausgabe, nicht den Beginn einer unbegrenzt großen Realisierungsrechnung. Ein sinnvoller Gate-Test ist die vollständige diskrete Aufzählung eines vorab begrenzten Präfixes nach (s,b,h₃,h₄,E), mit kanonischen Zertifikaten, Erzeugt-/Verworfen-/Restzahlen und allen lokalen Rejectgründen. Die vollständige Zielobergrenze muss aus einer vollständigen Zählung oder einem neuen beweisbaren Schnitt kommen; ein kleiner günstiger Präfix ist keine Vollkostenmessung.

Ein zweites notwendiges Gate ist das vollständige Schließen mindestens eines geometrisch nichttrivialen, vorab eingefrorenen Kerntyps einschließlich aller Kettenquerparameter und unbelasteten Körper. Der aktualisierte REPORT.md gibt bereits ein exaktes Vierquadrat-Teilsystem an, bei dem identische Endpunkte und A-Wort eine kollisionsabhängige ganze τ-Strecke zulassen. Ich habe dessen Koordinaten geprüft: τ≤0 berührt/unterläuft das obere Hindernis; τ>0 überlappt es im Inneren; beide seitlichen Anschlussquadrate berühren nur entlang der vorgesehenen vertikalen Linien. Diese Barriere widerlegt die Behauptung, mit47 Worttypen sei die verbleibende Aufgabe nur noch eine diskrete Tabelle.

**Entscheidung:** vollständige Kernaufzählung logisch möglich; praktikable Gesamtzahl und geometrische Gesamtkosten offen. Neue gesicherte Grenzen44/84 und gemeinsame Wortbudgets sind echte Verbesserungen. Ein kalkulierbarer Wochen-/Monatsweg ist damit noch nicht etabliert. BUDGET_CERTIFIED=false.

## Nachtrag: weiterer bestätigter globaler Präfixausschluss

Der abschließend erschienene Abschnitt10 des Autorberichts wurde separat gegengelesen: Der gesamte Präfix b0,q₃+q₄=1 ist im Zielintervall ausgeschlossen. Nach bereits ausgeschlossenen reinen W-Ketten muss daher b≥1 oderq₃+q₄≥2 gelten. Der Beweis nutzt die an Containerecken erzwungene Achsenstellung eines Endquadrats, die dadurch kardinalen/diagonalen Armrichtungen und die positive Kraftbalance am einzigen Verzweigungspunkt. Alle Fälle führen zuL=A+K/√2. WegenA+K≤6 im Zielbereich reicht der vorhandene exakte Spektraltest aus. Diese Reduktion ist direkt im Enumerator vor Erzeugung von Wörtern/Geometrie anzuwenden. Sie verändert keine der konservativen Obergrenzen oben und begründet weiterhin keine Vollkostenprognose.
