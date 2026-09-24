# Masterprüfung der Updates, 24. September 2026

Geprüft: Team A `7f4abe2`, Team B `47b91f8`, B-Arbeitssnapshot `b80738a`,
beide aktuellen Draft-PRs und gezielt ausgewählte lokale A-Arbeitsstände.
PROVENANCE.json trennt unveränderliche Team-Commits, ausdrücklich ungeprüfte
WIP-Commits und noch nicht committete Dateien. Keine Team-Datei wurde verändert.

## Ergebnis für den Forschungsstand

Die wichtigsten neuen Lieferungen sind ein H16W-Kandidat bei Breite 21/20,
eine beanspruchte vollständige si-20-Schließung, das unabhängige MOM-Audit und
das ER6-Audit. EXT461 wird tatsächlich geprüft; sein kompletter Nachlauf ist
im eingefrorenen Bericht noch nicht abgeschlossen. Deshalb wird hier weder
eine neue globale Untergrenze noch ein Optimalbeweis akzeptiert.

Intern bleibt **147/32 <= s_17 <= U**. Extern ist die stärkere Schranke
**s_17 > 461300/99853** separat erfasst und in unserer Annahmeprüfung.
Es liegt in den geprüften Updates keine zertifizierte bessere 17er-Packung vor.

## Empfang und Aktualität

- Beide Teams haben Queue-Revision 7 bei `c5e9ba0` schriftlich bestätigt.
  A plant EXT461-Analyse, Codeprüfung, vollständigen Nachlauf und eigene
  Kontrollrechnungen; B hat Schwellengewichte und den Inflationsvergleich
  aufgenommen. Die Freigabe öffentlicher Recherche ist verarbeitet.
- Die beiden PR-Texte beschreiben weiterhin überwiegend Revision 5. Die
  neuesten Commit- und Arbeitsstände enthalten erheblich mehr Ergebnisse.
  Grüne PR-Prüfungen sind kein Audit dieser neuen mathematischen Aussagen.
- A hat viele relevante Ergebnisse noch ausschließlich in seinem Worktree.
  B hat dafür einen explizit nicht begutachteten WIP-Snapshot. Beides ist
  einsehbar; es ist noch keine konsolidierte, überprüfte Ergebnislieferung.

## A: si 20 ist jetzt ein konkreter Schließungskandidat

Der eingefrorene Bericht `inputs/a-wip/si20-report.txt` beansprucht 4.854
zertifizierte Winkelboxen mit 7.732.624 exakten Blättern. Seine logische
Schließung ist deutlich klarer als die frühere Jagd auf alle Kreuzpaare:

1. Vierzehn Einzeltypen werden ausgeschlossen; es bleiben zwei Zellen.
2. Für beide Zellen werden alle Vorzeichenfälle mit zwei Quadraten derselben
   Zelle ausgeschlossen, über den gesamten angegebenen Winkelbereich.
3. Drei außergewöhnliche Quadrate in zwei Zellen erzwingen ein solches Paar.

Ich habe den abschließenden kombinatorischen Schritt unabhängig nachgerechnet:
Die behaupteten 14 Einzel- und 6 Paartyp-Ausschlüsse erfassen alle 1.140
Typ-Multimengen. Entfernen jedes einzelnen der sechs Paarausschlüsse lässt
wieder einen Fall offen. Das kontrolliert die Schlusslogik, NICHT die
geometrischen Prämissen oder die Millionen Zertifikatsblätter.

Der Bericht enthält noch `REPLAY_STATUS_PLACEHOLDER`; die vollständige neue
Zertifikatsmenge ist nicht von dem zweiten Kernel bestätigt. Die älteren
Kernelberichte betreffen frühere, unvollständige Stände. Entscheidend sind jetzt
S2, die Bindung der Typen/Vorzeichen an die richtigen Winkelkoordinaten,
geschlossene Intervallabdeckung und unabhängige Prüfung aller benötigten Zeilen.
Die pauschal als offen bezeichneten Grundlagen müssen mit den bereits
akzeptierten C14-FOUND-Aussagen abgeglichen werden, statt sie erneut zu beweisen.

Wenn diese Prüfung gelingt, wäre si 20 geschlossen; unter den früheren
konstanten Restorbits bliebe si 12. Die beweglichen Restorbits und alle anderen
Winkelanzahlen bleiben eigene Aufgaben. Das ist keine globale Fallabdeckung.

## A: echte 16er-Packungen erklären die Grenze der Paarroute

Das neue Audit enthält echte 16er-Packungen für die Kreuztypen (0101,0202).
Mein eigener, von Team-Checkern unabhängiger rationaler Geometriecheck bestätigt
neun Datensätze: Einheitsrahmen, vollständige Wandbedingungen und insgesamt
1.080 Paartrennungen. Alle neun absichtlich duplizierten Quadratkontrollen
werden verworfen. Dabei sind die vier Vorzeichenkombinationen vertreten.

Damit ist klar: Ein notwendiges Kriterium für nur diese sechzehn Quadrate darf
diese Beispiele nicht ausschließen. Die neue si-20-Schließung widerspricht dem
nicht: Sie nutzt die Anzahl drei und schließt gleichzellige Paare aus; die
realisierbaren Kreuzpaare dürfen bestehen bleiben. Eine Suche nach einem weiteren
Momentenzertifikat gegen diese 16er-Beispiele wäre fehlgeleitet.

Das Rank-cut/S1-Audit fand außerdem einen echten Implementierungsfehler: Der
Prüfer vertraute dem Etikett C14, ohne die Zahl der Kerne zu kontrollieren.
Eine Reparatur ist geliefert; die reguläre Integration und vollständige
Versionierung ihrer Kernel-Eingaben sind noch zu bestätigen. Die mathematische
Rangbedingung und das reduzierte S1 wurden als korrekt beurteilt.

## B: H16W(21/20) ist neuer struktureller Fortschritt, falls das Audit trägt

Der WIP-Snapshot enthält das volle Zertifikat von 1.258.859 Bytes und einen
berichteten exakten Nachlauf mit 113.923 Blättern. Der Kandidat sagt: Fünfzehn
Quadrate der Breite höchstens 21/20 plus ein beliebiges weiteres Quadrat lassen
keinen Platz für die offene Einheitsdurchmesserscheibe eines siebzehnten.

Folgerung wäre **mindestens drei Breiten >21/20**, also ein drittgrößter
Neigungswinkel von mehr als ungefähr 2,94 Grad statt bisher >1/64 rad, ungefähr
0,895 Grad. Der Kandidat erreicht noch nicht das ursprüngliche Breitenziel
5479/5000, fügt aber eine echte neue Domäne hinzu. Den angegebenen rationalen
Halbwinkel-Schwellenwert habe ich nachgerechnet; den vollständigen H16W-Beweis
und dessen Zertifikat habe ich in dieser Statusprüfung nicht nachgeprüft.
Ein nicht mitverfassender Prüfer und die konsolidierte Übergabe bleiben nötig.

## MOM und ER6

- **MOM:** A beurteilt die Ungleichung, das Grad-8-Zertifikat und dessen Radius
  unabhängig als korrekt. Die Demonstration wird vollständig von S1 abgedeckt.
  Das Audit beweist außerdem eine präzise Grenze: An einer festen endlichen
  Konfiguration geschlossener Quadrate erfassen Momententests aller Grade genau
  fehlende Enthaltenheit oder überlappende Innenräume. Sie schließen keine
  bereits disjunkte, enthaltene Modellkonfiguration aus. Die allgemeine
  Ungleichung bleibt eine Bessel-Anwendung. Keine neue C14-Abdeckung.
- **ER6:** B liefert ein ausführliches positives Audit der fünf Gebiete und
  unabhängige rationale Projektionen durch Sweep und Polygon-Clipping. Die
  Streifenkapazität zehn sowie der Vergleich mit den beiden Einzelrichtungen
  werden bestätigt. Dieser Bericht liegt im WIP-Commit; die Veröffentlichung
  als fertige Audit-Lieferung und abschließende Masterannahme stehen aus.
- **RTI/Flow:** Interessante laufende Rechnung: Für bestimmte schrumpfende
  Einparameterfamilien sollen Mittelpunktregionen alte Linienkapazitäts-
  Überlebende ausschließen. Der Text enthält noch zahlreiche Platzhalter und
  unvollständige Modi. Im Modus S0 soll bereits die vertikale Streifensumme
  sieben liefern; ein zusätzlicher Gewinn der Flusskopplung ist dort gerade
  nicht gezeigt. Kein fertiger Satz aus diesem Entwurf wird übernommen.

## EXT461 und weitere Arbeit

A hat die analytische Kette und den Code detailliert geprüft. Die zwei
Textpräzisierungen betreffen Winkelintervalle und den Schluss auf eine strikte
Infimumsschranke; sie sind im Bericht erklärt. Eigene begrenzte Sweeps stimmen
mit den externen Werten überein. Die fehlende Last ist jetzt der vollständige
frische Nachlauf einschließlich abschließender Integritäts-/Abdeckungskontrolle.

Der Lauf begann laut Bericht um 23:55 UTC. Bei 1.500 von 7.853 Intervallen und
hoher Rechnerlast wurde eine Laufzeit um 5.300 Sekunden erwartet, während der
Plan nach 3.600 Sekunden abbricht. Das ist ein konkretes Betriebsproblem: Es
darf weder zu einem falschen mathematischen Fehlschlag noch zur Anerkennung
eines unvollständigen Laufs führen. Kein weiterer doppelter Vollscan wird hier
gestartet; A soll seine Laufplanung und vollständige Ergebnissicherung klären.

Bs Schwellenpilot zielt zunächst auf 1180/256 = 4,609375. Das ist ein sinnvoller
Methodenvergleich zu WP147, aber schwächer als EXT461. Ein solcher Pilot ist
kein neuer externer Rekord und rechtfertigt allein keine unbegrenzte weitere
Dezimaljagd. Der Inflationsvergleich ist angelaufen, ohne neue akzeptierte Packung.
Die Kontaktanalyse meldet 22 echte Kontaktpaare statt 24 gezählter Nullränder:
Zwei Zusatzpaare berühren nur Verlängerungen von Kantenlinien. Auch dieser
WIP-Kandidat und seine 512 Stressfälle brauchen ihr unabhängiges Audit und
beweisen keine lokale oder globale Optimalität.

## Konsequenz für die nächste Welle

A: si-20-Lieferung und S2/Abdeckungsprüfung priorisieren, EXT461 sauber zu Ende
prüfen, MOM-Audit nicht wiederholen. B: H16W(21/20) und ER6-Audit konsolidieren,
H16W-Adversary sicherstellen, Flow-Platzhalter ausdrücklich offen halten,
Schwellenpilot als Methodenvergleich beschriften. A erhält einen separaten
H16W-Prüfauftrag auf unveränderliche Bytes. Bereits laufende sinnvolle Arbeit
wird übernommen; kein neuer fester Agentenschlüssel und keine Unterbrechung.
