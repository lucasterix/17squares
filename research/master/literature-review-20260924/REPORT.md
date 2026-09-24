# Literaturrecherche und Forschungsentscheidung, 24. September 2026

Der Nutzer hat die Quellenbeschränkung ausdrücklich aufgehoben. Dieser Bericht
ordnet öffentlich zugängliche Primärarbeiten und aktuelle Zertifikatsprojekte
unserer bisherigen Forschung zu. Er ist eine Anwendbarkeitsprüfung, keine
vollständige Begutachtung sämtlicher zitierten Beweise. Quellen, Lesetiefe,
Versionsstände und Grenzen stehen in SOURCES.json. Suchtreffer und fremde
Erfolgsberichte werden nicht automatisch als eigene Beweise übernommen.

## Die drei wichtigsten Konsequenzen

1. Unsere intern akzeptierte Untergrenze 147/32 ist nicht die stärkste aktuell
   aufgefundene externe Untergrenze. Ein konkreter stärkerer Zertifikatsstand
   verdient jetzt eine vollständige eigene Prüfung.
2. Mittelpunktregionen, Minkowski-Summen, Packungsgraphen und Momentenmethoden
   haben umfangreiche Vorarbeiten. Eine unabhängige Wiederentdeckung macht
   deren Grundprinzipien nicht neu. Mögliche eigene Beiträge sind konkrete
   Verstärkungen, präzise Übertragungssätze und neue ausgeschlossene Bereiche.
3. Der aussichtsreichste kurzfristige Import sind kombinatorische
   Schwellengewichte. Langfristig ist die globale Packungsgraph-Hierarchie
   die stärkste hier gefundene allgemeine theoretische Grundlage.

## 1. Externe Schranken: ein unmittelbar relevanter Fund

[Kleddamags Release v1.0.0](https://github.com/Kleddamag/17-squares-certified-bound/tree/a499e2c739ce7853fa04c8bcdc85caf1c2b01b37)
beansprucht die strikte Schranke

\[
s_{17}>461300/99853=4.619791092906572\ldots.
\]

Die veröffentlichte Rechnung kombiniert Punktgewichte mit Zwei-aus-drei-
Bedingungen, strikten Innenquadraten und vollständigen Winkelintervallen.
Das ist ein öffentliches computerunterstütztes Ergebnis, kein hier nachgewiesener
Zeitschriften-Peer-Review und keine Lean-Formalisierung. Der Primärbeweis wurde
inhaltlich gelesen; sein kompletter Mittelpunkt-Sweep wurde hier nicht ausgeführt.

Eine [separate Prüfung im Projekt jlevy/squares](https://github.com/jlevy/squares/blob/840bedba5330e2823bf6e7837d098404704d7035/docs/project/reviews/review-2026-09-21-n17-kleddamag-461300-99853.md)
berichtet einen vollständigen Replay und findet keinen blockierenden Fehler.
Sie unterscheidet ausdrücklich zwei Implementierungen desselben Sweep-Verfahrens
von einer Bestätigung durch einen anderen vollständigen Algorithmus.
Das erhöht die Glaubwürdigkeit, ersetzt aber unseren eigenen Annahmeentscheid nicht.

Unsere eigene begrenzte Prüfung `EXTERNAL_TRIAGE.json` bestätigt an den gepinnten
Originaldaten: 8.988 Sites, D4-Symmetrien einschließlich Punkttripeln, Budgets,
7.853 lückenlos anschließende Winkelintervalle und 31.412 rationale quadratische
Einbettungsbedingungen mit mindestens 10^-12 strikter Marge. Die entscheidende
untere Ladung über **alle Mittelpunkte** bleibt hier eine fremde, noch nicht
vollständig nachgerechnete Prämisse. Deshalb bleibt 147/32 zunächst unser
intern akzeptierter Wert; die externe stärkere Schranke steht separat.

Für elf Quadrate veröffentlicht dasselbe Team
[s(11)>31/8=3.875](https://github.com/Kleddamag/11-squares-certified-bound/tree/6a733f339395c3514f2ab63d8c4aa64cf63c0b5a).
Hier kommen zusätzlich Zwei-aus-fünf- und Drei-aus-fünf-Bedingungen vor.
Die [externe mathematische Prüfung](https://github.com/jlevy/squares/blob/840bedba5330e2823bf6e7837d098404704d7035/docs/project/reviews/review-2026-09-22-kleddamag-n11-mathematics.md)
behandelt insbesondere die korrekte Kapazität Zwei-aus-fünf: zwei, nicht eins.
Dieser Methodenwechsel ist für uns relevanter als eine bloße Vergrößerung
gewöhnlicher Punktmengen. Die Releases nennen ausdrücklich Joshua Levys squares-Projekt als Vorarbeit
für Schwellenbudgets sowie Guzhou/N17 und Mira für Zertifikats- und
Implementierungsgrundlagen; siehe die [Herkunftsangaben](https://github.com/Kleddamag/17-squares-certified-bound/blob/a499e2c739ce7853fa04c8bcdc85caf1c2b01b37/ATTRIBUTION.md).
Diese Arbeiten müssen bei Übernahmen genannt werden; die Methode ist keine
Erfindung unseres Teams.

## 2. Schwellengewichte: mehr Information als Einzelpunktgewichte

Die Idee lässt sich ohne Solver erklären. Zwei disjunkte geschlossene Kerne
können nicht beide zwei Punkte derselben Dreiermenge enthalten: Die beiden
Punktpaare hätten einen gemeinsamen Punkt. Eine solche Bedingung darf deshalb
höchstens einmal Gewicht vergeben. Allgemein können von m Punkten höchstens
floor(m/k) disjunkte Kerne jeweils mindestens k Punkte enthalten.

METHODS.md formuliert den Zählschritt und seine Randvoraussetzungen separat.
Die schwierige geometrische Aufgabe bleibt, dass **jedes** zulässige Quadrat
hinreichend viel Gewicht erhalten muss. Dafür brauchen wir vollständige
Orientierungs- und Mittelpunktabdeckung, nicht Stichproben.

Konkrete Entscheidung: B soll die neue Sprache auf unsere vorhandenen
schwierigen Fälle anwenden und mit gewöhnlichen Punktgewichten auf derselben
Domäne vergleichen. Eine bewiesene Schranke für reine Punktgewichte ist kein
Hindernis für diese größere Familie. Umgekehrt garantiert die größere Familie
keinen Fortschritt bis zur vermuteten optimalen Seitenlänge.

## 3. Unser Mittelpunktansatz ist an etablierte Geometrie anschließbar

[Bennell und Song, 2008](https://doi.org/10.1016/j.cor.2006.02.026) behandeln
No-fit polygons mittels Minkowski-Summen und die korrekte Behandlung von
Löchern, Schlitzen und Kontaktpositionen. Das ist die bekannte Grundlage
unserer verbotenen Mittelpunktpolygone. Der
[Tutorialartikel von Bennell und Oliveira, 2008](https://doi.org/10.1016/j.ejor.2006.11.038)
ist ein passender Einstieg; hier wurde sein Abstract/Publikationsnachweis,
nicht sein vollständiger Text ausgewertet.

Unsere mögliche Eigenleistung liegt in der Kombination mit garantierten
Innenquadraten für variierende Winkel, exakten Streifenkapazitäten,
Kontakt-Randfällen und einer stärkeren Kopplung mehrerer Bereiche. Die fünf
ER6-Domänen bleiben prüfenswerte konkrete Anwendungen. Die Minkowski-Formel
selbst sollte nicht als neue Theorie präsentiert werden.

[Rodrigues und Toledo, 2017](https://doi.org/10.1016/j.cor.2016.11.006)
verwenden Cliquenbedingungen für ein diskretisiertes unregelmäßiges
Packungsmodell. Der Transfer ist algorithmisch interessant, hat aber eine
entscheidende Grenze: Optimalität auf einem vorgegebenen Gitter schließt
keine frei verschobenen Packungen zwischen Gitterpunkten aus.

Für uns wäre eine sichere Übertragung ein **äußerer** Zellenansatz: Jede
kontinuierliche Platzierung muss einer Zelle zugeordnet werden; eine
Unverträglichkeitskante wird nur gesetzt, wenn sämtliche Platzierungen der
beiden Zellen kollidieren. Dann ist eine obere Schranke im endlichen Graphen
auch eine obere Schranke für echte Packungen. Zellenzentren zu testen genügt nicht.

## 4. Der allgemeine globale Rahmen: topologische Packungsgraphen

[de Laat und Vallentin, 2015](https://doi.org/10.1007/s10107-014-0843-4)
entwickeln eine semidefinite Hierarchie für kompakte topologische
Packungsgraphen und beweisen ihre Exaktheit auf hinreichender Stufe.
[Bekker und de Oliveira Filho, 2023](https://arxiv.org/abs/2306.02725)
zeigen eine entsprechende Konvergenzaussage für die k-Punkt-Hierarchie.
Die einschlägigen Satzvoraussetzungen und Aussagen wurden gelesen.

Unsere Übertragung: Ein Knoten ist eine vollständige zulässige Lage eines
Quadrats, also Mittelpunkt **und** Orientierung. Eine Kante bedeutet
Überlappung der Innenräume. Eine 17er-Packung ist dann eine unabhängige Menge
mit 17 Knoten. Der Lagebereich ist kompakt; robuste innere Überlappung liefert
die lokale Cliqueneigenschaft. METHODS.md macht diese Zuordnung explizit.

Das ist eine echte globale Formulierung mit Mehrkörperbedingungen. Es ist
aber keine Rechenzeitgarantie: Die Theorie arbeitet zunächst mit unendlich-
dimensionalen Problemen. Ein endlicher Grad, eine kleine Hierarchiestufe
oder eine praktisch ausreichende Zahl von Variablen ist damit nicht bewiesen.

Nächster sinnvoller Versuch: ein kleiner, vollständig kontrollierter
Konfliktgraph aus einer bereits schwierigen Teilklasse; dann prüfen, ob eine
Clique-, Theta- oder Mehrkörperbedingung mehr ausschließt als unsere
bisherigen Kapazitäten. Kein sofortiger riesiger SDP-Lauf über 17 freie Lagen.

## 5. Unsere Momentenungleichung ist ein Spezialfall von Bessel

Für disjunkte Flächen R_i sind 1_(R_i)/sqrt(area(R_i)) orthonormal in L²(C).
Die Besselsche Ungleichung ergibt genau unseren MOM-Satz. Das ist klassische
Hilbertraumgeometrie; siehe beispielsweise die
[Lehrdarstellung bei Brown](https://www.cfm.brown.edu/people/dobrush/am34/Mathematica/ch5/orthogonal.html).
Das begründet eine klare Neuheitseinschränkung, keine Widerlegung der Rechnung.

Unsere polynomiale Testfamilie ist **nicht automatisch** die vollständige
Packungsgraph-Hierarchie. Dort werden zulässige gemeinsame Konfigurationen
mehrerer Quadrate kodiert. Ein höherer Polynomgrad derselben schon erfüllten
Einzelkörperbedingung ersetzt diese zusätzlichen Informationen nicht.

[Dostert, de Laat und Moustrou](https://arxiv.org/abs/2001.00256)
geben Verfahren zur exakten Rekonstruktion numerischer SDP-Lösungen,
auch ohne strikt positive Definitheit, mit rationalen beziehungsweise
quadratischen Zahlkörpern. Das ist ein nützliches Werkzeug, falls ein
starkes numerisches Zertifikat gefunden wird. Der Artikel liefert weder
unser 17er-Zertifikat noch automatisch eine Behandlung des algebraischen
Zahlkörpers unserer vermuteten optimalen Konstruktion.

## 6. Klassische Quadratbeweise: näher an unseren Strukturfragen

[Stromquist, 2003](https://doi.org/10.37236/1701) beweist die exakte Lösung
für zehn Quadrate und eine Untergrenze für elf; sein Beweis des Erfordernisses
nichttrivialer Winkel ist kein Optimalbeweis für die bekannte 11er-Packung.
Die wichtigen Werkzeuge sind unvermeidbare Punkte und geometrische
Einschränkungen der Mittelpunkte. Einzelne Literaturbeweise enthalten
strikte »größer als eins«-Box-Konventionen; wir müssen sie explizit auf
unsere geschlossenen Einheitsquadrate mit erlaubten Berührungen übertragen.

[Bentz, 2010](https://doi.org/10.37236/398) löst die Fälle 13 und 46.
Besonders übertragbar sind bedingte Punktmengen: Aus der erzwungenen Lage
bestimmter Quadrate werden zusätzliche belegte Bereiche abgeleitet, die die
restliche Packung einschränken. Das ist ein Vorbild für die Verbindung von
C14-Struktur, Hindernisgeometrie und neuen Zählzertifikaten. Seine konkreten
Seitenlängen und Fallklassifikationen übertragen sich nicht einfach auf 17.

[Nagamochi, 2005](https://doi.org/10.37236/1934) beweist eine allgemeine
Rechteckschranke und daraus für N>=4

\[
s_N\ge\min\{\lceil\sqrt N\rceil,\ 1+\sqrt{N-2\lfloor\sqrt N\rfloor+1}\}.
\]

Insbesondere folgen ganze Familien exakter Werte N=m²,m²−1,m²−2.
Für N=17 ergibt die Formel nur 1+sqrt(10), also weniger als unsere bisherige
Schranke. Sie ist ein Beispiel eines übertragbaren Satzes, kein numerischer
Fortschritt für unseren aktuellen Fall.

[Friedmans Survey](https://erich-friedman.github.io/papers/squares/squares.html)
ordnet diese Methoden und historische Konstruktionen ein. Seine Tabellen
sind historisch; aktuelle Schranken dürfen nicht allein daraus abgelesen werden.

## 7. Rigorose Optimierung und die Suche nach besseren Packungen

[Montanher et al., online 2018 / Band 2019](https://doi.org/10.1007/s10898-018-0711-5)
verwenden Sentinel-Punkte, Mittelpunkt-Tilings und Intervallverfahren für
frei gedrehte Quadrate im Kreis. Der Artikel behandelt drei Quadrate rigoros.
Nützlich sind die Zerlegung und Constraint-Propagation, nicht eine Behauptung,
dass ein allgemeiner Solver unser 17er-Problem ohne Struktur bewältigt.
**Wichtige Grenze:** Dort ist θ₁=0 durch die Rotationssymmetrie des Kreises
zulässig. Im festen quadratischen Behälter wäre diese Annahme unzulässig.

Die [Sentinel-Methode von Birgin et al.](https://doi.org/10.1057/palgrave.jors.2602067)
bietet alternative Überlappungsbedingungen. Bei Quadraten werden in der
oben genannten Anwendung Ecken, Seitenmitten und Mittelpunkt benutzt.
Sie kann andere Intervallabschätzungen oder Suchenergien ermöglichen.
An exakten Punkten ist eine äquivalente Formulierung keine zusätzliche
geometrische Bedingung; ein behaupteter Gewinn muss gemessen und zertifiziert werden.

[Gensane und Ryckelynck, 2005](https://doi.org/10.1007/s00454-004-1129-z)
beschreiben eine Suche mit Inflation, zulässigen Zufallsbewegungen und
Störungen blockierter Konfigurationen. Das liefert einen konkreten
Vergleich für unsere Konstruktionssuche. Sinnvoll sind kontrollierte
Vergleichsläufe mit freien Winkeln und wechselnden Nachbarschaften,
gefolgt von unserer exakten Zulassung. Erfolgloses Suchen beweist keine Untergrenze.

## 8. Was wir nicht unbesehen übertragen sollten

- [Fekete–Schepers](https://arxiv.org/abs/cs/0310032) charakterisieren orthogonale
  Packungen durch Intervalldiagramme. Das passt zu unseren achsenparallelen
  Innenquadraten. Es ist keine Charakterisierung frei rotierter Originalquadrate.
- [de Oliveira Filho–Vallentin](https://arxiv.org/abs/1308.4893) behandeln Dichten
  im gesamten Raum. Quadrate pflastern die Ebene mit Dichte eins; die für 17
  entscheidenden Randverluste des kleinen Behälters verschwinden in diesem Modell.
- [Wang–Dong–Li](https://arxiv.org/abs/1603.02368) geben eine asymptotische
  Konstruktion mit Restfläche O(x^(5/8)). Das betrifft große x und eine
  obere Abschätzung der erreichbaren Restfläche; daraus folgt keine scharfe
  untere Seitenschranke für 17 Quadrate.
- Ein Gitteroptimum, eine lokale starre Konfiguration, eine positive
  numerische SDP-Meldung oder zwei ähnliche Checker sind jeweils etwas
  anderes als ein unabhängiger vollständiger globaler Beweis.

## Arbeitsentscheidung

**A:** unabhängige Annahmeprüfung des stärkeren externen 17er-Zertifikats,
einschließlich eigenständigem Replay und aller Randfälle. Produktive C14-
Arbeit fortführen. MOM als Bessel-Anwendung einordnen, Neuheit nicht behaupten.

**B:** Schwellengewichte als neue konkrete Erweiterung priorisieren; ER6 mit
No-fit-Geometrie und sicheren Konfliktgraphen verbinden. Die Packungsgraph-
Hierarchie zunächst auf einer kleinen schwierigen Teilklasse testen.
Unbeschränkte Konstruktionssuche bleibt parallel aktiv.

**Master:** Quellen und neue Aufträge in Queue-Revision 7 dauerhaft hinterlegen,
externe versus intern akzeptierte Schranken getrennt halten, keine fremden
Quelltexte ungeprüft ausführen oder ganze Forschungsarchive übernehmen.
Die Recherche macht mehrere Wege präziser; einen bereits fertigen Optimalbeweis
für unser konkretes Problem habe ich in den geprüften Quellen nicht gefunden.
