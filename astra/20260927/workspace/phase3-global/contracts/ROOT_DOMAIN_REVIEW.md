# Unabhängiges Kurzreview: ROOT_DOMAIN.md

Datum: 27.09.2026. Geprüft wurde der vorliegende Entwurf `ROOT_DOMAIN.md` einschließlich rationaler Orientierungen, SAT-Radien, Abschlussbedingungen und Endpunktlogik. **Kein blockierender mathematischer Fehler gefunden.** Die nachfolgenden Punkte begründen dieses Ergebnis und nennen kleine Präzisierungen für eine spätere Implementierung.

## 1. Orientierung und Containment: korrekt

Für t∈[0,1] gilt θ=2 arctan(t)∈[0,π/2]. Ein Quadrat ist bei Drehung um π/2 dieselbe geometrische Figur; deshalb erfasst dieser Bereich sämtliche Quadratstellungen, einschließlich einer unschädlichen Doppelrepräsentation an 0 und 1. Insbesondere ist keine unzulässige Reduktion sämtlicher individueller Winkel auf [0,π/4] vorgenommen worden.

Die Vektoren u=(c,s), v=(−s,c) bilden wegen c²+s²=1 eine Orthonormalbasis. Für ein Einheitsquadrat ist der horizontale und vertikale Halbdurchmesser in diesem Winkelbereich jeweils (c+s)/2, da c,s≥0. Die angegebenen vier Containment-Ungleichungen sind daher notwendig und hinreichend.

**Optionale Präzisierung:** Für den tatsächlich initialisierten Boxbaum x_i,y_i∈[0,U] ausdrücklich hinschreiben. Diese Schranken folgen schon aus dem angegebenen Containment und ändern die mathematische Domäne nicht; sie verhindern aber eine missverständliche Implementierung einer unbeschränkten Startbox.

## 2. SAT-Formel: korrekt, einschließlich Berührungen

Für eine Einheitsquadrathälfte ist der Projektionsradius auf eine Einheitsachse a genau

r_i(a)=(|u_i·a|+|v_i·a|)/2.

Die Distanz der projizierten Zentren ist |(p_j−p_i)·a|. Nichtüberlappung der projizierten offenen Intervalle ist folglich äquivalent zu |d·a|≥r_i(a)+r_j(a), genau der angegebenen Formel. Bei Rechtecken genügt es, die vier Kantenrichtungen beziehungsweise ihre ebenfalls enthaltenen Normalen {u_i,v_i,u_j,v_j} zu prüfen. Auch bei gleichen Winkeln, parallelen Kanten oder Punkt-/Kantenkontakt ist die Disjunktion korrekt; redundante Achsen sind unschädlich.

Die Normierung auf Einheitsseiten ist wesentlich und im Vertrag vorhanden. Ein zusätzlicher Faktor L oder ein zweiter Faktor 1/2 wäre falsch; der aktuelle Faktor stimmt.

## 3. Semialgebraische Reduktion: korrekt

Alle Nenner 1+t_i² sind strikt positiv. Absolutbeträge können durch endliche Vorzeichenfälle beziehungsweise äquivalente Zusatzvariablen/Ungleichungen beseitigt werden. Beim Nennerbeseitigen ist der positive gemeinsame Nenner zu multiplizieren, ohne Ungleichungsrichtungen zu verändern. Die Paar- und Achsendisjunktionen bleiben endlich.

Das resultierende Problem ist eine endliche reell-algebraische Entscheidung mit algebraischem Parameter U. Das rechtfertigt prinzipielle Entscheidbarkeit, aber weder eine brauchbare Worst-Case-Laufzeit noch eine bereits verfügbare kleine Zerlegung. Der Vertrag zieht diese Grenze korrekt.

Ein isolierendes Intervall allein genügt nicht ohne definierendes Polynom und eindeutige Wurzelzuordnung; der Entwurf verlangt die algebraische Definition plus korrektes Intervall ausdrücklich. Bei einer Implementierung muss die Verbindung dieser ausgewählten Wurzel zur E1-Konstruktion als geprüftes Artefakt erhalten bleiben.

## 4. Direkte globale Deckung: ausreichend

Jede echte Packung mit b≤L≤U muss einen Punkt der Startdomäne liefern. Deckt der Baum diese Domäne und ist jedes Blatt entweder unmöglich oder erfüllt ein Endspiel, das für jede dort zulässige Packung L≥U beweist, so existiert keine Packung mit b≤L<U. Zusammen mit der vorausgesetzten globalen Schranke s₁₇>b und der Konstruktion bei U folgt s₁₇=U.

Das Blatt darf bei L=U zulässige Packungen enthalten. Es muss dort weder UNSAT sein noch eine einzelne starre E1-Konfiguration erzwingen. Unterschiedliche Minimierer und kontinuierliche Familien sind mit dem Abschluss verträglich; der Vertrag formuliert das korrekt.

**Implementierungshinweis:** „Domäne eines Endspiels“ muss alle Vorbedingungen des Endspiels enthalten, nicht nur eine ungefähre geometrische Nähe. Der Entwurf verlangt genau dies bereits in seinen Transferpflichten.

## 5. Minimiereralternative: ausreichend unter den genannten Voraussetzungen

Durch Containment sind die Zentren beschränkt; L∈[b,U] und t_i∈[0,1] sind ebenfalls beschränkt. Alle Bedingungen sind abgeschlossen: Containment ist abgeschlossen, jedes SAT-Paar ist eine endliche Vereinigung abgeschlossener Ungleichungsbereiche, und endlich viele Paare erhalten Abgeschlossenheit. Die zulässige Parametermenge ist folglich kompakt. Sie ist durch die vorausgesetzte E1-Konstruktion nicht leer. Die stetige Funktion L besitzt dort ein Minimum.

Die bereits vorausgesetzte untere Schranke schließt aus, dass der globale geometrische Minimierer außerhalb dieser L-Domäne unter b liegt. Eine vollständige Reduktion aller globalen Minimierer auf vom Baum behandelte Bereiche reicht daher aus. Ein Bereich kann durch ein universell zertifiziertes Abstiegargument entfernt werden, wenn wirklich **jede** darin liegende zulässige Konfiguration, die ein globaler Minimierer sein könnte, eine zulässige Verbesserung mit kleinerem L besitzt. Eine Einzelbewegung oder bloß zusätzliche Beweglichkeit bei konstantem L beweist das nicht.

Der aktuelle Text fordert Ausschluss sämtlicher möglicher Minimierer und ist somit ausreichend. Eine spätere schwächere Formulierung „mindestens ein äquivalenter Minimierer bleibt erhalten“ könnte ebenfalls tragfähig sein, würde aber einen separaten globalen Repräsentantenerhaltungssatz benötigen; sie ist hier nicht stillschweigend enthalten.

## 6. Endpunkt und Grenzfälle: korrekt

Die Forderung geschlossener, überdeckender Splits schützt Kontakt- und Winkelgrenzen. Sie verhindert, dass ein exakter Minimierer auf einer unberücksichtigten Grenzfläche verschwindet. Ein Rasterinneres allein wäre nicht ausreichend.

Eine bewiesen kofinale Familie rationaler Ausschlüsse unter U könnte mathematisch s₁₇≥U ergeben: Gäbe es eine Packung bei L<U, läge ein ausgeschlossener rationaler Zielwert q mit L≤q<U darüber; dieselbe Packung passte auch in q. Ohne Kofinalitätsbeweis ist dieser Schluss nicht zulässig. Eine tatsächlich endlos ausgeführte Folge von Einzelrechnungen wäre kein fertig vorliegender endlicher Beweis. Ein endlicher Satz über die gesamte Folge wäre dagegen eine gültige uniforme Alternative. Der Entwurf unterscheidet diese Fälle richtig.

Die geforderte Behandlung verschwindender Kontaktgrößen und die Ablehnung ungeprüfter UNSAT-Ausgaben sind für die Vollständigkeit wesentlich. In diesem Text ist keine versteckte Annahme „alle Minimierer besitzen E1-Kontakte“ erkennbar.

## Grenzen dieses Reviews

Die Gültigkeit der konkreten E1-Konstruktion, der exakten Zahl U und des externen Satzes s₁₇>b wurden in diesem Kurzreview **als die ausdrücklich genannten bereits geprüften Voraussetzungen** behandelt, nicht nochmals nachgerechnet. Das Review bestätigt den universellen Modellierungs- und Kompositionsvertrag. Es bestätigt keinen bereits abgeschlossenen globalen Baum, kein Endspiel und keine praktische Terminierung seiner Suche.

**Freigabeempfehlung:** Der Vertrag ist mathematisch tragfähig als Startpunkt. Die optionale explizite Rootbox und sauber verlinkte externe Voraussetzungen erhöhen die Implementationsklarheit; eine inhaltliche Korrektur der Orientierung, SAT-Radien oder Endpunktlogik ist nicht erforderlich.
