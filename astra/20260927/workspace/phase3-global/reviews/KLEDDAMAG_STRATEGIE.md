# Kleddamags öffentlicher Weg: globale Schranken versus globale Optimalität

Prüfdatum: **27.09.2026; letzte Primärquellenantwort um 16:32:52 UTC / 18:32:52 MESZ**. Frisch abgefragter GitHub-Stand: **`57519bb74085157cb7047ae94c599bce4a006430`**, Commitdatum **27.09.2026, 14:26:09 UTC**. Keine Änderung gegenüber dem zuvor geprüften Stand. Gelesen wurden aktuelle Metadaten, CHANGELOG, README, Methodenbeschreibung, Auditquellen und vollständige Dateiliste; keine neuen Vollreplays und keine schweren Rechnungen.

## Direkte Antwort

**Öffentlich belegt ist ein funktionierender Weg zu stärkeren, global gültigen unteren Schranken. Ein vollständiger oder zeitlich kalkulierbarer Weg zur exakten Optimalität ist nicht öffentlich belegt.** Kleddamag schließt nicht nur bestimmte bekannte Packungsmuster aus: Das aktuelle Zertifikat gilt für alle unabhängigen Orientierungen und zulässigen Zentren. Es beweist aber nur die konkrete Schwelle **s(17)>4.66001**, nicht die optimale Seitenlänge.

Ob der Maintainer intern unmittelbar vor einem Durchbruch steht, lässt sich aus den öffentlichen Belegen nicht bestimmen. Die numerische Restlücke von ungefähr **0.01552009** zur bekannten Konstruktion misst keinen verbleibenden Arbeitsaufwand. Weder „bald fertig“ noch „scheitert sicher“ ist daraus ableitbar.

## Was tatsächlich öffentlich vorliegt

`CURRENT_BOUND.json` nennt weiterhin 466001/100000 als strikte untere Schranke und verneint sowohl ein gelöstes exaktes Minimum als auch eine verbesserte Packung. Der Rechenbeleg betrifft 2.168 Winkelintervalle. [Gepinnte Metadaten](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/CURRENT_BOUND.json)

Das CHANGELOG dokumentiert Fortschritte von 461300/99853 über 4.640020 zu 4.66001. Letzteres ist öffentlich eingecheckt, aber als „Unreleased“ bezeichnet. Es enthält keine Aussage, dass 4.67 bereits bewiesen sei. [CHANGELOG](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/CHANGELOG.md)

Das aktuelle README stellt die noch unbewiesene 4.67-Forschung und private Gespräche ausdrücklich außerhalb des Beweispakets. Im frisch inspizierten Commitbaum fand sich kein Paket, das 4.67 oder Bidwells exakten Wert beweist, und kein veröffentlichtes Vollständigkeits- oder Terminierungsargument für eine Suche nach einem Optimalitätszertifikat. Das ist eine Aussage über diesen öffentlichen Stand, keine Aussage über private Arbeit. [README](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/README.md), [Commit](https://github.com/Kleddamag/17-squares-certified-bound/commit/57519bb74085157cb7047ae94c599bce4a006430)

Die Auditdateien im Repositoryroot betreffen teilweise den alten Stand 461300/99853; beispielsweise nennt `average4-global-schema-independent-audit.json` 7.853 Intervalle und ausdrücklich nur Struktur-/Arithmetikpflichten. Das Wort „global“ im Dateinamen bedeutet daher nicht „Optimalität bewiesen“. [Auditmetadaten](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/audits/average4-global-schema-independent-audit.json)

## Was der Algorithmus leistet — und was daraus nicht folgt

Das derzeitige Zertifikatsformat weist jeder möglichen Orientierung einen strikt im jeweiligen Elternquadrat liegenden Kern zu. Eine vollständige Zentrumsprüfung ergibt eine garantierte Mindestladung Γ für jeden Kern. Punktregeln, gewichtete Schwellen und paarweise schneidende Gewinnerteilmengen liefern ein globales Budget M für 17 disjunkte Kerne. Wenn 17Γ>M gilt, kann die angenommene Packung nicht existieren. Rationale Geometrie und exakt beschränkte Ganzzahlsummen machen das Ergebnis überprüfbar. [METHOD.md](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/bounds/4.66001/METHOD.md)

Diese Aussage ist **global bezüglich des ursprünglichen Problems am geprüften Zielwert**: Jede echte Packung hätte solche Kerne und wird deshalb ausgeschlossen. Die umgekehrte Richtung gilt nicht. Eine Konfiguration zulässiger disjunkter Kerne muss sich nicht zu einer Packung disjunkter voller Elternquadrate ergänzen lassen. Die Methode optimiert somit über eine geometrische Relaxation.

Ein vollständiger Checker für ein vorgelegtes Zertifikat ist außerdem nicht automatisch ein vollständiger Suchalgorithmus, der für jede unmögliche Packung ein Zertifikat dieses Formats finden muss. Für eine solche Vollständigkeit fand sich im veröffentlichten Stand kein Beweis und keine daraus abgeleitete Laufzeitschranke. Die bisherigen erfolgreichen Verbesserungen liefern empirische Evidenz für Nutzen, keine garantierte Anzahl weiterer Schritte bis zum Endpunkt.

## Konkrete öffentlich erklärte Grenzen

Die Methodenbeschreibung enthält eine präzise lokale Diagnose: Ein exakt geprüfter **voller Elternkörper** mit Ladung F und 17F<M blockiert die betreffende eingefrorene Ladungsfunktion. Ein innerer Kern kann wegen Monotonie nicht mehr Ladung besitzen als dieser Elternkörper. Eine feinere Winkelzerlegung allein kann diesen festen Gegenzeugen daher nicht beseitigen.

Die Quelle begrenzt diesen Schluss ausdrücklich auf feste Gewichte/Sites/Features. Umgewichtung, andere Sites, zusätzliche Featurefamilien oder andere Packungsargumente bleiben möglich. Eine Grenze einer einzelnen Ladungsfunktion ist weder ein universelles Limit aller Counting-Verfahren noch ein Nachweis, dass 4.67 unmöglich zu zertifizieren ist. [Grenzdiagnose im METHOD.md](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/bounds/4.66001/METHOD.md)

Im abgerufenen Tree war kein separat identifizierbares öffentliches 4.67-Ceiling-Paket mit vollständigen dazugehörigen Diagnosedaten sichtbar. Deshalb wird hier **kein numerischer 4.67-Deckel** behauptet. Die allgemein erklärte Diagnose darf nicht ohne ihre konkreten Voraussetzungen auf das aktuelle oder jedes künftige Zertifikat übertragen werden.

## Gefrorene versus adaptive Kerne

Unser lokal bewiesenes [Hilfslemma zum Kernmodell](/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/research/STRICT_CORE_SCOPE_LEMMA.md) betrifft eine zusätzliche strukturelle Grenze: Besitzt eine tatsächliche Packung bei U eine feste Familie innerer Kerne mit gemeinsamer positiver Reserve η und haben die vollen Eltern einzeln Container-Spielraum σ>0, dann ist die reine Kernrelaxation auch für alle

0<U−L<min(σ,√2η)

erfüllbar. Das folgt durch kleines Clamping der Elternzentren; die Kerne bleiben disjunkt, obwohl die vollen Eltern überlappen dürfen. Beliebig starke **gültige** Budgets, die nur diese erfüllbare Relaxation verwenden, können daraus keinen Widerspruch gewinnen. Diese Feststellung hat keinen Neuheitsanspruch und liefert keine neue s17-Schranke.

Das bedeutet nicht, dass adaptive Counting-Ansätze grundsätzlich am Endpunkt scheitern. Wenn η mit dem Zielabstand verschwindet, verschwindet auch die garantierte Relaxationslücke. Möglich bleiben also immer kleinere Insetreserven und immer feinere oder andersartige Zertifikate. Es fehlt jedoch weiterhin ein Beweis, dass eine solche Familie den Endpunkt tatsächlich erreicht, wie ihre Komplexität wächst und wie aus ihr ein endlicher vollständiger Optimalitätsbeweis wird.

Insbesondere darf die positive Kernreserve des **4.66001**-Pakets nicht als Reserve beim **Bidwell-Wert U** übernommen werden. In dessen Normierung verändert ein neues Ziel S die Elternseite A=L/S. Man muss neu prüfen, ob die gleichen Kerne dort überhaupt passen. Das Hilfslemma ist ein konditionales Architekturargument, kein numerischer Nachweis einer bestimmten verbleibenden Kleddamag-Lücke.

## Was für einen exakten Endpunkt zusätzlich geklärt werden müsste

Am erreichten optimalen Wert U existiert eine echte Packung. Ein korrektes Zertifikat kann dort also nicht 17Γ>M liefern und U selbst ausschließen. Ein Optimalitätsbeweis muss stattdessen **alle L<U** ausschließen und die zulässige Grenzpackung bei U erlauben. Die bloße Fortsetzung strikt positiver rationaler Ausschlussmargen ist noch keine solche Endpunktbehandlung.

Mindestens eine der folgenden mathematischen Leistungen müsste ausdrücklich geliefert werden:

- Ein symbolisches oder einheitliches Grenzargument, das sämtliche L<U ausschließt, während seine Relaxationsreserve am Endpunkt kontrolliert verschwindet.
- Ein scharfes, geeignetes nichtstriktes Zertifikat zusammen mit einem Beweis, weshalb bei L<U keine Gleichheit auftreten kann. Ob das gewählte Featureformat ein solches Zertifikat überhaupt besitzt, ist offen.
- Zusätzliche Information über volle Eltern — beispielsweise globale Nichtüberlappungs-/Separationsbedingungen und eine vollständige Behandlung der möglichen Grenz- und Kontaktfamilien — welche die künstlichen Kernlösungen ausschließt.

Diese Aufzählung ist eine Analyse der Beweispflichten, keine Behauptung, eine davon sei bereits implementiert oder werde schnell funktionieren. Auch eine Liste von lokal plausiblen Kontaktgraphen wäre erst dann global, wenn ihre Vollständigkeit bewiesen wäre.

## Bewertung für das Nutzerziel „möglichst schnell kalkulierbarer globaler Beweis“

Kleddamags geprüfter Stand ist ein brauchbarer Ausgangspunkt für globale Untergrenzen und für wiederverwendbare exakte Geometrieprüfer. **Er belegt gegenwärtig keinen kalkulierbaren Restweg zur Optimalität.** Für das Nutzerziel sollte weiterer Fortschritt deshalb nicht nur an einer höheren Dezimalzahl gemessen werden, sondern daran, ob ein konkreter globaler Endpunktbeweisplan seine vollständigen Fallfamilien, Grenzfälle und Terminierungsbedingungen benennt.

Lean-Formalisierung und Veröffentlichung lösen diese fehlende mathematische Endpunktpflicht nicht. Entsprechend der Nutzersteuerung sollten sie erst nach einem vollständigen internen Beweis folgen. Ein neuer Vollreplay des unveränderten 4.66001-Pakets würde die strategische Frage ebenfalls nicht entscheiden; deshalb wurde hier keiner ausgeführt.

Die belastbare Antwort lautet: **Er hat einen global gültigen Schrankenweg. Ob daraus ein globaler Optimalitätsweg entsteht, ist öffentlich weiterhin offen. „Kurz vor dem Ziel“ lässt sich derzeit nicht seriös behaupten.**
