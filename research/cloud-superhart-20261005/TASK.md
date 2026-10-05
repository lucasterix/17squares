# Cloud-Auftrag: f9_c4 r.0, f10_c3 r.1 und f10_c3 r.2 vollständig schließen

Du übernimmst diesen Auftrag als einzelne Cloud-Session im Repository `lucasterix/17squares`, auf dem Branch `cloud/superhart-f9c4-f10c3-r1-r2-20261005`. Der Branch enthält die vollständige verfügbare Arbeitsgrundlage dieses Auftrags. Benutze diesen Branch und diese Datei; du musst keine lokale Sitzung fortsetzen, keinen anderen Branch beschaffen und keinen Mac oder SSH-Server erreichen.

Dies ist ein eng abgegrenzter Forschungsauftrag. Die übrigen Projektprogramme, alten Session-Aufträge, Spawner-Prompts und historischen Fokuswechsel im Repository erweitern ihn nicht. Starte keine Spawner-Teams. Die historischen Dateien sind Belege und Bausteinquellen. Der aktuelle Auftrag und die Cloud-Einrichtung stehen in `research/cloud-superhart-20261005/TASK.md` und `README.md`.

Alle folgenden Pfade sind Repository-Pfade oder beziehen sich auf deinen eigenen vorbereiteten Cloud-Arbeitsordner:

- P = `research/cloud-superhart-20261005`.
- Unveränderliche lesbare Quellen: `P/sources/`.
- Unveränderliche größere Eingaben: `P/payload/`, mit jedem Datei-SHA im `P/SNAPSHOT_MANIFEST.json`.
- Eigener Standardlauf: `P/work/`; andere eigene `P/work-*/` sind zulässig.
- Nach `tools/prepare.py`: F = `P/work/runtime/phase2/F`; `CLOUD_RUNTIME`, `S`, `PY` und `KLEDDAMAG_SRC` werden von `P/work/env.sh` passend gesetzt.
- Neue lieferbare Ergebnisse: `P/results/`.

Die aktuelle Ergänzung zur achsennahen Sättigung steht in
`P/results/axis-rest-20261005/README.md` und
`P/results/axis-rest-20261005/ENTARTETER_ACHSENREST_BEWEISSTAND.md`.
Lies sie zusätzlich zum unveränderten Quellsnapshot. Sie präzisiert den
fehlenden geometrischen Schritt, erweitert aber weder die drei Zielwurzeln
noch das Budget. Der Vergleich mit sieben Mid-Quadraten ist ein allgemeiner
Baustein; f11_c3 wird dadurch nicht zu einer zusätzlichen Cloud-Zielwurzel.

Lies zuerst `P/README.md`, bereite die Cloud-Umgebung nach dessen Befehlen vor und führe den Handoff-Audit aus. Lies danach die beiden vollständigen RESULT.md und die Pflichtquellen unten. Die alten absoluten Dateinamen in den unveränderten Zertifikaten werden von der mitgelieferten Startschicht auf deinen eigenen Lauf abgebildet. Lade immer die neue Cloud-Umgebung; verwende keine historische env.sh.

Du arbeitest an einem rechnergestützten Optimalitätsbeweis für die Packung von 17 Einheitsquadraten. Dein Auftrag betrifft ausschließlich diese drei Wurzeln von Schritt 2a/2b:

| Wurzel | Ursprüngliches Klasseninventar |
|---|---|
| f9_c4 r.0 | int 8, corner 4, mid 5 |
| f10_c3 r.1 | int 7, corner 3, hugR 1, mid 6 |
| f10_c3 r.2 | int 7, corner 3, hugL 1, mid 6 |

Alle übrigen Wurzeln sind aus diesem Auftrag entfernt. Bearbeite auch keine zusätzlichen Endspielwurzeln. Vorhandene global gültige Gewichte und geometrische Beweise aus anderen Fällen darfst du als Quellen lesen und kopieren; deren frühere Abschlüsse zählen nicht als Fortschritt dieses Auftrags.

Gesucht ist eine Methode, die die vollständigen drei Wurzelfälle mit begrenztem Aufwand ausschließt und am Ende exakt geprüfte Zertifikate liefert. Zielgröße: möglichst unter 40 zusätzlichen CPU-h pro Wurzel. Gesamtbudget: höchstens 300 zusätzliche CPU-h und ein Arbeitsfenster von drei Stunden für diese Cloud-Arbeit. Erfasse zuerst die tatsächlich verfügbaren CPUs, Speichergrenzen und das freie Dateisystem; plane innerhalb dieser Kapazität. Eine Cloud-Session erhält dadurch weder 100 Kerne noch eine externe Maschine. Das sind Grenzen für diese neue Arbeit, keine Zusage, dass die Lösung darin erreichbar ist. Plane zuerst ausführlich, begründe die Auswahl des ersten Piloten und arbeite danach selbstständig weiter. Antworte und dokumentiere auf Deutsch.

## 1. Mathematisches Ziel und Beweissemantik

U ist die angestrebte optimale Seitenlänge, ungefähr 4,6755. Das vorhandene Rechensystem benutzt die rationale, nach oben gerundete Schwelle

T = 4675530093604551 / 10^15.

Übernimm T und die Skalierungs-/Containmentsemantik exakt aus dem bestehenden Modell; ersetze T nicht durch einen gerundeten Dezimalwert. Schließe die drei angegebenen Klassenfälle im vorhandenen T-Modell aus. Ihr Abschluss ist ein Beitrag zum Gesamtbeweis, noch kein eigenständiger Beweis aller anderen Fälle oder bereits von s(17) = U.

Es gelten D = 4/5 und die ursprünglichen kanonischen Klassenboxen:

- int: [D,T−D]²;
- corner: [0,D]²;
- mid: [6/5,T−6/5] × [0,D];
- hugL: [D,6/5] × [0,D];
- hugR: [T−6/5,T−D] × [0,D].

Eine gebundene Klasse bedeutet: Ein Quadrat besitzt irgendein D4-Bild in ihrer Box und ihrem Winkelintervall. Die kanonische Box bezeichnet deshalb keine gemeinsame tatsächliche Wand aller Quadrate dieser Klasse. Die ursprünglichen Wurzelklassen tragen signs = [1] und die vollständige native Winkelkette k ∈ [0,2486). Verwende die exakten Intervall- und Randkonventionen des Codes, einschließlich der vollständigen Vorzeichen-/D4-Bildsemantik.

Knotentest: Kleddamags Ladungssystem mit Punkt- und bewiesenen Regelbahnen. Im normierten LP ist die Lücke M−need; ein positiver Wert bedeutet keinen Ausschluss. Entscheidend für ein Ladungsblatt ist jedoch die vollständige, normierungsfreie Prüfung

Σ_k n_k Γ_k > Budget(w).

Ein negatives Zwischen-M, ein Wert auf festen Warmzeilen oder ein vorzeitig beendetes LP genügt nicht. Auch ein numerischer True-Check bleibt NUMERISCH, bis die exakten Prüfer bestanden sind.

Gewöhnliche Teilungen q/a/x/y/t müssen sämtliche vorgeschriebenen Kinder überdecken. Insbesondere erzeugt eine binäre Teilung einer Klasse mit n Quadraten alle Zählfälle j/(n−j), j = 0,…,n. Ein Elternknoten ist erst geschlossen, wenn jedes Kind vollständig ausgeschlossen oder exakt leer ist.

## 2. Eingefrorener Quellenstand: vorhandene Fronten statt Neustart

Dieser Auftrag ersetzt den alten Auftrag über einen größeren Wurzelkatalog. Grundlage sind die ausführlichen Befunde von F/superhart und F/schranke bis einschließlich der Nachträge vom 05.10.2026. Lies beide mitgelieferten RESULT.md vollständig und beachte, dass spätere Nachträge frühere Zwischenurteile korrigieren. Der Snapshot ist bewusst eingefroren; es gibt in der Cloud keinen neueren Live-Stand, den du von fremden Rechnern holen sollst.

Die aktuellen Bibliotheksbäume liegen hier:

- F/schranke/ft_f9_c4/state/tree_f9_c4_r.0.json
- F/schranke/ft_f10_c3r1/state/tree_f10_c3_r.1.json
- F/schranke/ft_f10_c3r2/state/tree_f10_c3_r.2.json

Der gepushte Snapshot ist in `P/SNAPSHOT_MANIFEST.json` gebunden; dessen UTC-Zeit ist 2026-10-05T12:37:46.265205+00:00. Er enthält folgende Zielbäume:

| Wurzel | Knoten insgesamt | Teilungsknoten | Status excluded | pending/running zusammen |
|---|---:|---:|---:|---:|
| f9_c4 r.0 | 546 | 187 | 271 | 88 |
| f10_c3 r.1 | 120 | 32 | 22 | 66 |
| f10_c3 r.2 | 126 | 32 | 24 | 70 |

Dies ist eine Momentaufnahme von Baumzuständen. excluded bedeutet hier noch nicht automatisch ein frisch exakt geprüftes Blatt. Die gespeicherten Gesamtprüfberichte stehen auf INCOMPLETE und können hinter den Baumdateien zurückliegen. running ist ebenfalls nur ein gespeicherter Status. Ermittele zu Arbeitsbeginn den Stand dieser mitgelieferten Kopien neu. Es gibt hier keine fremden laufenden Prozesse. Gespeicherte running-Knoten dürfen nur in deinem eigenen Lauf für eine neue Rechnung auf pending zurückgesetzt werden; protokolliere diese reine Betriebsanpassung und ändere keine Klassen oder historischen Eingabedateien.

F/schranke/RESULT.md dokumentiert am 05.10., 13:23, dass die drei Zielbäume zugunsten anderer Rechnungen pausiert wurden und laufende Schritte noch zu Ende rechnen durften. Das ist eine historische Betriebsmeldung. Die Cloud nutzt ausschließlich ihren eigenen Lauf und ihre tatsächlich verfügbaren CPUs; sie setzt diese fremden Rechnungen nicht fort.

Der Branch enthält bereits einen bytegenau gebundenen Quellsnapshot mit Baum, Klassen, allen referenzierten LP-Zuständen, Zertifikaten und Berichten. `tools/prepare.py` prüft diese Eingaben vor ihrer Verwendung; `tools/audit.py` prüft Verfügbarkeit, LP-/Klassenbindung und vollständige Struktur. Diese Infrastrukturprüfung rechnet keine Ladungsminima frisch nach. Übernimm ihre Befunde und erstelle darauf basierend deinen eigenen reproduzierbaren Arbeitsstand. Prüfe die vollständige Erreichbarkeit ab jeder Wurzel. Knoten-IDs wurden nach zurückgenommenen Teilungen teilweise wiederverwendet; dieselbe ID beweist keine Identität der Klassen. Alte Hauptbäume und Archivbäume sind Referenzen, keine automatisch gültigen aktuellen Fronten.

## 3. Was die bisherigen Versuche tatsächlich ergeben haben

### 3.1 Die globale Regelbibliothek ist ein wichtiger neuer Ausgangspunkt

F/schranke fand nach den frühen Superhart-Piloten einen wirksamen Fortschritt: bereits gültige Punkt-/Regelbahnen aus vielen vorhandenen Zuständen gemeinsam verwenden und fehlende Spalten regelmäßig anhand reduzierter Kosten nachladen. Damit schlossen zahlreiche andere Fälle. Der alte pauschale Befund „mehr CG bringt nichts“ darf diesen konkreten Fortschritt nicht verdecken.

Für unsere drei Wurzeln reicht die Bibliothek bislang nicht zum Abschluss. Die früheren Wurzelketten lagen zuletzt ungefähr bei +0,03 bis +0,06 für f9_c4 und +0,08 für die beiden f10_c3-Fälle; dies sind NUMERISCHE Verlaufsbefunde, keine bewiesenen Leistungsgrenzen aller Level-1-Ladungen. Die aktuellen Bäume verwenden bereits stärkere Bibliothekszustände. Beginne deshalb nicht erneut mit den schwächeren Zuständen des ursprünglichen Prompts.

Übertragbar sind gültige Bahnen und Gewichte. Klassenminima eines engen Quellprofils sind nicht automatisch für ein anderes Zielprofil gültig. Berechne bzw. prüfe die Zielminima auf dessen vollständiger Domäne neu.

### 3.2 Reine Mehrprofil-Pools haben die harten Eltern nicht geschlossen

Die ursprünglichen Superhart-Piloten schlossen keinen der vorgeschriebenen vollständigen Testknoten. Für die drei hier relevanten historischen Tests betrug die vollständig enumerierte NUMERISCHE Sechsband-Poolabdeckung:

| Historischer Testknoten | ausgeschlossene Zählprofile / Grundmenge | Anteil |
|---|---:|---:|
| f10_c3 r.2.4.3 | 725.706 / 19.559.232 | 3,71030 % |
| f10_c3 r.1.5 | 18.860 / 14.669.424 | 0,12857 % |
| f9_c4 r.0.5.3.1 | 66.225 / 10.668.672 | 0,62074 % |

Exakte einzelne Profilblätter und partielle Mehrprofillisten existieren. Ihre Listen überlappen und verwenden teilweise andere Bandpartitionen. Addiere sie nicht ungeprüft und verwechsle eine geprüfte Teilliste nicht mit einer vollständigen Elternüberdeckung. Reine Vergrößerung derselben Gewichtspools ist kein begründeter erster Pilot.

### 3.3 Schmale Neigungsprofile sind scharf; die Überdeckung bleibt schwierig

VERIFIZIERT-EXAKT: Das enge Familie-1-Profil in f9_c4 schloss bei etwa −0,164; das enge Burns-Schatten-Profil in f10_c3 r.2.4.3 bei etwa −0,008. Diese Belege schließen genau ihre gebundenen Profile.

Mit Bibliothek ergab eine neuere NUMERISCHE Probe am letztgenannten Knoten: volles Nahprofil −0,0118; alle sechs Mid-Quadrate achsennah −0,0113; alle sechs geneigt +0,0052; die gemischten Zählkinder blieben offen. Das motiviert gezielte Bandgrenzen, beweist aber keinen Elternabschluss.

Die bekannten Beinahe-Konfigurationen liegen oberhalb T: Burns-Schatten ungefähr L−T = 0,02796; die beiden f9_c4-Familien ungefähr 0,074 beziehungsweise 0,086. Ihre exakt geprüfte Existenz liefert obere Schranken für die jeweiligen lokalen Minima. Sie liefert keine untere Seitenlängenschranke, keinen Starrheitsradius und keine Vollständigkeit der Familien.

Die frische Frontkarte F/schranke/analysis/superhart2/frontier_census.jsonl zeigt außerdem: Die offene Front besteht nicht ausschließlich aus dem Burns-Schatten. Im dokumentierten 64-Knoten-Zensus von r.2 lag nur ein Knoten bei ungefähr 0,028; fünf bei 0,047–0,057, 48 mindestens 0,07 darüber, und in zehn wurde bis zur Suchgrenze keine Konfiguration gefunden. Der Zensus für r.1 enthält weitere Burns-Schatten-Fälle. Ein erfolgloser lokaler Suchlauf ist kein Leerbeweis. Der fortlaufende Zensus ist auch keine vollständige Wurzelpartition.

### 3.4 Chiralität und D4-Faltung sind wesentliche Einschränkungen

BEWIESENER geometrischer Befund aus F/schranke: f10_c3 r.1 und r.2 dürfen nicht durch einfache Spiegelung identifiziert werden. hugR+ ist das Spiegelbild von hugL−, nicht von hugL+. Die Wurzeln repräsentieren unterschiedliche Händigkeiten. Jede Übertragung benötigt eine explizite gültige Vorzeichen-/Klassenabbildung.

Bei einem x/y-Schnitt eines symmetrischen kanonischen Stücks kann das größere Teilstück ein vollständiges Fundamentalgebiet enthalten. Das entsprechende Kind mit allen Quadraten darin enthält dann weiterhin sämtliche Elternpackungen. Achsenschnitte können sogar nur Kopien erzeugen. Prüfe die D4-Bildvereinigungen vor der Wahl eines solchen Schnitts.

Neigungsmediane bei 0,1°, 0,2° oder 1,4° trennten häufig nur exakt achsenparallele von minimal gekippten Lagen; nach Neu-Separation verschwand der scheinbare Gewinn. Sinnvolle Kandidaten sind unter anderem die bewährten Grenzen 11,8°, 20°, 28°, 36° und 41°, umgesetzt als exakte native Kettenschnitte.

### 3.5 Achsennaher Sättigungsrest: vorhandene Wandzählung, fehlende Innenkopplung

NUMERISCH: Ein großer f9_c4-Ast blieb wiederholt bei M = need. Vergrößerte
Budget-/Gewichtsgrenzen und andere Normierungen beseitigten diese Sättigung
nicht. Selbst eine exakt bewiesene LP-Optimalitätsgleichheit liefert keinen
geometrischen Gleichheitsfall: Die Relaxation darf unterschiedliche Lagen,
Neigungen und physische Wandbilder fraktional mischen. Ein gerundeter
Float-Wert bestätigt noch keine exakte Gleichheit. Ein Ausschluss verlangt
weiterhin den strikt geprüften Ladungswiderspruch.

BEWIESEN, vorhandener Autorenbeweis: Bei vier verschiedenen Eck-/Hugankern
in den angegebenen Klassen gilt m_W ≤ 2 für die gewöhnlichen Mid-Quadrate
an jeder tatsächlichen Wand W, unabhängig von ihrer Neigung. Der Satz steht
in F/superhart/MITTENKAPAZITAET_BEWEIS.md, die gemeinsame physische
Zuordnung in PHYSISCHE_PROFILE_BEWEIS.md. Diese allgemeine Wandzählung
muss nicht erneut erfunden werden. Sie setzt c+h=4 und alle dort genannten
Klassen-/Markerbedingungen voraus.

VERIFIZIERT-EXAKT, neue positive Rahmenbeispiele: Die Ergänzung
`P/results/axis-rest-20261005/data/axis_frame_count_sharpness.json`
enthält 62 rationale achsenparallele Rahmen, frisch von Python/Fraction
und unabhängig von JS/BigInt geprüft. Jede zulässige Wandzahl in {0,1,2}^4
mit fünf, sechs oder sieben Mid-Quadraten ist sowohl mit vier echten Ecken
als auch mit drei Ecken und einem Hug-R als reiner Rahmen realisierbar;
hinzu kommen die beiden maximalen Rahmen mit acht Mid. Diese Beispiele
haben keine Innenquadrate, behaupten keine 17er-Packung und erfüllen
nicht automatisch die zusätzlichen Lageklassen eines konkreten Knotens.
Eine strengere Zählgrenze folgt daher nicht allein aus den allgemeinen
Rahmenbedingungen. Sie benötigt konkrete Klassenlagen oder die Kopplung
an die Innenquadrate. Der neue Autorenbeweis und die beiden Rechenkerne
ersetzen keinen unabhängigen analytischen Audit; dessen Status ist OFFEN.

BEWIESEN: (5/4,5/4,5/4,5/4) ist das Mittel der vier zyklischen Bilder von
(2,1,1,1). Jede lineare Wandzahlbedingung, die alle vier Rahmenfälle zulässt,
lässt auch ihren Mittelwert zu. Die reine Zeile m_W≤2 entfernt deshalb
diese Mischung nicht. Erforderlich ist eine vollständige ganzzahlige
physische Fallunterscheidung oder eine zusätzliche gültige Kopplung.

Für f9_c4 sind alle 16 Wandzahlvektoren zu überdecken; die drei gemeinsamen
D4-Vertreter sind (2,1,1,1), (2,2,1,0) und (2,1,2,0), sofern die ganze
gemeinsame Symmetrie noch zulässig ist. Für die beiden f10_c3-Wurzeln mit
sechs Mid und einem fixierten Hug sind alle zehn Vektoren erforderlich;
hugR+ und hugL+ dürfen nicht ohne den passenden Vorzeichennachweis
identifiziert werden. Eine nur fallweise stärkere Ladung ist erst dann
ein Ganzknotenbeweis, wenn auch sämtliche übrigen Wand-/Klassenfälle
ausgeschlossen sind.

Der historische physische Rahmenpilot vom 05.10., 14:02, erreichte an der
f9_c4-Wurzel im Fall (2,2,1,0) mit allen Bildern der 412 aktiven Bahnen
ebenfalls M = need = 8. Ein weiterer Knotenpilot wurde wegen Kosten ohne
belastbaren Abschluss abgebrochen. Das bloße Entbinden unveränderter
Bilder bleibt kein belegter Durchbruch. Die Ergänzung behauptet keinen
neuen Wurzel- oder Pilotabschluss.

OFFEN: Ein konkreter anschließender Satz könnte aus den Innenklassen
erzwingen, dass bestimmte Wände höchstens ein Mid tragen, oder über eine
gemeinsame Trennachsen-/Abstandskette sämtliche übrigen Belegungen
ausschließen. Für sieben Mid würde bereits eine geometrisch bewiesene
Begrenzung auf zwei verschiedenen Wänden auf jeweils eins genügen:
Σm_W≤1+1+2+2=6<7. Unsere f10_c3-Ziele haben aber sechs Mid; dort reicht
dieser Schluss nicht. Eine reine Zählwiderspruchsroute bräuchte etwa drei
verschiedene Wände mit m_W≤1 (Summe höchstens fünf) oder gleichzeitig eine
Wand mit m_W=0 und eine andere mit m_W≤1 (ebenfalls höchstens fünf).
Die geometrischen Voraussetzungen all dieser Beispiele sind OFFEN und
dürfen nicht als gültige Zusatzzeilen eingesetzt werden.

### 3.6 Lokale Geometrie funktioniert; eine universelle Brücke fehlt

F/superhart enthält inzwischen unabhängig geprüfte rationale Polynomkarten, Projektionsketten, gemeinsame D4-/Kopienüberdeckungen, Normalformen und Enthaltenheitsübertragungen. Sie lieferten ganze tiefe Profilabschlüsse in einem zwischenzeitlich anderen Fokus. Das belegt die Nutzbarkeit dieser Bausteine, aber keinen Abschluss unserer drei Wurzeln oder ihrer historischen Piloten.

Die stärkeren lokalen Sätze allein beweisen noch nicht, dass jede hypothetische Packung unserer Restfront in einen ihrer zulässigen Kästen oder Kontaktfälle fällt. Genau diese vollständige geometrische Fallüberdeckung ist die zentrale offene Aufgabe. Ähnlichkeit zu einem bekannten Fenster genügt nicht.

## 4. Bewiesene Bausteine, die du gezielt einsetzen sollst

Prüfe zuerst, welche Voraussetzungen in den aktuellen Zielprofilen tatsächlich erfüllt sind:

1. Vier virtuelle Eckanker: Für alle drei ursprünglichen Wurzeln gilt c+h = 4. Die bewiesene Ankersättigung und das Wandpotential ergeben höchstens zwei Mid-Quadrate je tatsächlicher Wand. Für f9_c4 mit fünf Mid-Quadraten bleiben 16 Wandzahlvektoren, unter gemeinsamer D4-Symmetrie drei Vertreter: (2,1,1,1), (2,2,1,0), (2,1,2,0). Bei einem fest verankerten Hug in f10_c3 mit sechs Mid-Quadraten bleiben alle zehn zulässigen Wandzahlvektoren erhalten; reduziere sie nicht ohne zusätzlichen Symmetriebeweis auf drei Vertreter.

2. Neigungsabhängige Wandkapazität: Im Wandstreifen der Tiefe 4/5 gilt 2 n_N + 3 n_H ≤ 9 für N mit |tan(θ/2)| ≤ 1/100 und H mit 2/5 ≤ |tan(θ/2)| ≤ 21/50. Zwischenneigungen werden in dieser Zeile nicht gezählt. Ergänzende neuere Eck-/Wandregeln verlangen konkret besetzte und gegebenenfalls normalisierte Enden. Für f9_c4 sind vier echte Ecken vorhanden; beim Hug-Fall sind die Voraussetzungen an dessen Ecke gesondert zu prüfen.

3. Ecknormalformen: Die globale Eckbegradigung wurde bis zur Grenze |tan(θ/2)| ≤ 17/100 verstärkt. Sie ist eine existenzwahrende Ersatzoperation, keine Aussage über den ursprünglichen Winkel. Die Profilkomposition verlangt, dass die Zielstellung in der ursprünglichen Eckklasse zulässig ist. Eng geteilte Eckklassen erfüllen das nicht automatisch.

4. Signierte Paar-, Quadranten-, Wand- und Kontaktnormalformen: Nutze die neuesten Versionen der Beweise, mit allen Lage-, Höhen-, Vorzeichen-, Nachbarschafts- und Trennachsenbedingungen. Die stärkeren Paarformen reichen in bestimmten geometrischen Bereichen bis |t| ≤ 2/5; daraus folgt keine universelle Aufrichtbarkeit aller Rahmenquadrate. Normalisiere gegebenenfalls eine ausgewählte Unterpackung und schließe deren gesamten Endkasten aus. Eine solche lokale Unterpackungsargumentation verlangt keinen Erhalt der weggelassenen Quadrate während der Ersatzoperation.

5. Gemeinsame Geometrie: Rationale Bernstein-Paarkonflikte, wandhöhenabhängige Projektionsketten, gemeinsame x/y-Projektionen und Polynomkarten müssen alle möglichen Trennrichtungen sowie die vollständigen kontinuierlichen Eingangsboxen behandeln. Eine einzelne diskrete SAT-Belegung bezeichnet nur ein äußeres Fenster, keine reale Packung.

6. Profilenthaltenheit: Ein vollständig ausgeschlossenes größeres Profil kann kleinere Zielprofile schließen, wenn eine exakte Bijektion aller 17 Kopienplätze Boxen, Winkel und Vorzeichen passend enthält. Klassenbezeichnungen sind dafür unerheblich. Prüfe den größeren geometrischen Beleg im selben Batch frisch; eine alte PASS-Quittung allein ersetzt dies nicht.

7. Globale Ladungen: Vorhandene gültige Gewichte können sofort wiederverwendet werden, sofern die vollständigen Zielminima und die Klassenbindung geprüft werden. Bündele identische Minima in einem frischen Batch, ohne unterschiedliche Domänen gleichzusetzen.

## 5. Arbeitsstrategie: vollständige Restüberdeckung mit messbarem Nutzen

Zuerst Bestandsaufnahme und ausführlicher Plan, anschließend der aussichtsreichste begrenzte Pilot:

A. Rekonstruiere für jede der drei Wurzeln eine vollständige eigene Restpartition. Übernimm vorhandene exakte Abschlüsse mit sauberer Bindung. Fehlende Zustände, Kinder, Berichte oder ungeprüfte Blattarten bleiben ausdrücklich offen. Verwende eine disjunkte Front; zähle überlappende Eltern-/Nachkommenabschlüsse nicht mehrfach.

B. Ordne die Restprofile nach tatsächlichem Engpass: Burns-Schatten, andere Wand-/Ringmischung, f9_c4-Sättigung, fehlende physische Zuordnung oder bloßer Prüfrückstand. Nutze den neuen Zensus als Suchhilfe. Stelle r.1 und r.2 getrennt dar.

C. Prüfe zuerst günstige Übernahmen: vorhandene globale Gewichte, exakt leere Winkel-/Wandfälle und Enthaltenheit in bereits vollständig ausgeschlossenen größeren Profilen. Übertrage keinen engen Quellbeleg ohne Zielbindung.

D. Wähle einen Architekturpilot, der eine bisher offene vollständige Verpflichtung schließen kann. Im achsennahen entarteten Rest beginne mit der vorhandenen physischen Wandzählung aus §3.5 und einer nachgewiesenen Kopplung an die tatsächlichen Innenklassen. Erfasse die vollständigen 16 beziehungsweise zehn Wandzahlfälle, die zulässigen signierten Klassenbilder und alle Komplementfälle. Eine Zählauswahl muss alle tatsächlich möglichen Zuordnungen erhalten. Reine Wiederholung der Zeile m_W≤2 oder der unveränderten Bildentbindung ist kein neuer Pilot. Besonders relevant sind eine vollständige physische Wand-/Nachbarschaftszerlegung mit den bewiesenen Ankern, ein neuer analytischer Lokalisierungs- oder Normalformsatz mit geprüftem Komplement, oder ein gemeinsamer geometrischer Ausschluss eines ganzen größeren Klassenprofils. Für f9_c4 muss er konkret gegen die beobachtete Sättigung helfen; für beide f10_c3-Wurzeln muss er die passende Hug-Händigkeit erhalten.

E. Falls gewöhnliches Klassen-B&B als Teil der Methode dient, übernimm die jüngsten Suchbefunde: Ringteilungen sind häufig stark; sinnvolle Neigungsgrenzen haben Vorrang vor Kopie-Schnitten; Bibliotheksimport muss vor vorschnellem Band-Schnellteilen wirken. Beurteile Teilungen anhand aller Kinder und der gesamten Folgekosten, einschließlich exakter Blattprüfungen. Beurteile Rundengewinne anhand vergleichbarer vollständig separierter Werte bzw. dokumentierter Flach-Werte, nicht anhand einer bloßen unteren Schranke nach Auffrischung.

Die frischen Kostenmessungen zeigen bei f10_c3 95–97 % der Such-CPU in Runden, Median ungefähr 1.300–1.900 s je Runde, gegenüber 76–174 s für ein Start-LP; etwa 35 % der Teilungskinder schlossen schon beim Start-LP. Frühe Baumdiagnosen unterschätzten außerdem die Blattprüfkosten. Diese Größen sind NUMERISCHE Messwerte, keine allgemeine Laufzeitgarantie.

Wiederhole folgende Ansätze nur bei einer konkret neuen bewiesenen Einschränkung oder nachweislich anderen Überdeckungsmethode:

- andere Normierung oder bloß größere Budget-/Gewichtsgrenzen;
- konstante Wand-Paarladung Γ = 2;
- ungezielt mehr Spalten, weitere erschöpfte Runden, Strong Branching;
- ein Quadrat außerhalb eines Bands festhalten;
- Positionsgitter-Kapazitäten ohne gemeinsame Neigungs-/Geometrieinformation;
- Einquadrat-Wandschatten: Die zunächst gemeldeten Gewinne verschwanden bei vollständiger Separation und korrekter Behandlung erlaubter Berührung;
- reine Vergrößerung der alten Level-1-Mehrprofil-Pools;
- die unveränderten gemeinsamen Pose-/Paarladungsmodelle: Auch gekoppelte Wandpaare und bedingte Restladungen wurden inzwischen getestet und blieben offen;
- SAT-/MIP-Schleifen, die nur weitere lokale Fenster schließen, ohne den vollständigen Rest zu erfassen;
- das unveränderte physische f9_c4-Rahmen-LP.

Negative Pilotbefunde gelten für die konkreten getesteten Varianten. Behaupte daraus keine allgemeine Unmöglichkeit stärkerer Methoden.

## 6. Pilotmenge und Abnahme für genau diese drei Wurzeln

Die Pilotmenge besteht aus drei vollständigen historischen Verpflichtungen:

| Pilot | Phänomen | Historische Ausgangslücke, nur zum Vergleich |
|---|---|---:|
| f9_c4 r.0.5.3.1 | Familie 1 / breites Wand- und Innenprofil | +0,109731593 |
| f10_c3 r.1.5 | Burns-Schatten, hugR-Händigkeit | +0,125550097 |
| f10_c3 r.2.4.3 | Burns-Schatten, hugL-Händigkeit | +0,183620906 |

Diese Werte stammen aus dem alten Quellstand. Die IDs können inzwischen Teilungsknoten sein und ihre neuen LPs stärker. Binde jeden Pilot an einen expliziten Quellsnapshot und das vollständige ursprüngliche Klassenprofil; messe seinen tatsächlichen neuen Ausgangszustand. Ein Abschluss nur eines inzwischen engeren Frontkinds erfüllt den Pilot nicht.

Zusätzlich kontrolliere die Methode an der aktuellen Restfront: mindestens ein Burns-Schatten-Restprofil je Händigkeit sowie ein aktuell gesättigtes f9_c4-Profil. Die neuen Knoten aus frontier_census.jsonl dienen der Auswahl; prüfe ihre Klassen und aktuelle Zugehörigkeit vor der Verwendung. Ersetze die Pilotmenge nicht nachträglich durch drei leichter geschlossene Kinder.

G1 – NUMERISCH: Alle drei vollständigen Pilotverpflichtungen sind ausgeschlossen, einschließlich sämtlicher Nachkommen und Komplementfälle; Richtwert höchstens 20 zusätzliche CPU-h je Pilot. Bei geometrischen Verfahren zählt nur ein vollständig überdeckter Ausgangsbereich. Einzelne Profilgewichte, schmale Fenster oder mehrheitlich geschlossene Listen genügen nicht. Ein früher Erfolg an einem ganzen Pilot darf die begrenzte Erprobung an den übrigen beiden auslösen; breite Skalierung erst nach der Pilotabnahme.

G2 – VERIFIZIERT-EXAKT: Alle drei Pilotabschlüsse bestehen die passenden unabhängigen Python- und JS-Prüfer sowie die vollständige Klassen-/Teilungsbindung und den Baum-Replay. Die native Ladungsprüfung gilt für Ladungsblätter; neue geometrische Blätter benötigen ihre eigenen definierten Prüfer. PASS_PARTIAL genügt nicht.

G3 – begründete Skalierung: Schätze die zusätzlichen Gesamt-, Prüf- und Wanduhrkosten für genau die drei Wurzeln anhand vollständig geschlossener Piloten und einer repräsentativen Sichtung ihrer Restfront. Weise Entwicklung, Suche, Abbrüche, Wiederverwendung und Prüfung getrennt aus. Lokale Sekundenwerte oder große Ausschlussanteile allein tragen keine Wurzelhochrechnung.

Endziel: Alle drei ursprünglichen Wurzeln besitzen eine vollständige exakte Partition ohne offene Verpflichtung. Die Gates sind Meilensteine, kein Ersatz für dieses Endziel. Bei verfehltem Gate dokumentiere das negative Ergebnis und den konkret fehlenden Beweisschritt; liefere keine unbegründete Abschlusszeit.

## 7. Zertifikate, Übergabe und Lean

Je vollständig geschlossenem Originalknoten benötige ich:

- Wurzel-/Knoten-ID, genaue Quellklassen, Quellsnapshot und SHA-256;
- sämtliche Teilungen mit exakten Parametern und allen Kindern;
- je Blatt Zertifikat, dessen genaue Reichweite und SHA-256;
- frische Python- und unabhängige JS-Protokolle;
- Struktur-Replay mit null offenen Verpflichtungen;
- vollständige Herkunft aller übernommenen Regeln, Gewichte und Geometriekörper.

Ein globaler Abschluss muss die ganze Wurzel partitionieren. Eine Liste gefundener offener IDs oder lokal geschlossener Fenster ist keine solche Partition. Ein Hashmanifest bestätigt Dateibindungen, berechnet aber keine geometrischen Minima und ersetzt keinen frischen Geometriereplay.

Jede neue Regel, Einschränkung, Normalform, Teilung oder Blattart braucht eine exakte Definition und einen gesonderten Gültigkeitsbeweis. Bei notwendigen Normalformen prüfe die ganze Kette und den Ausschluss des vollständigen Endkastens. Bei SAT/UNSAT muss auch die geometrische Gültigkeit sämtlicher Eingangsrestriktionen und deren kontinuierliche Vollständigkeit feststehen. UNKNOWN, abgebrochene Suchen und partielle LRAT-Dateien sind keine Widerspruchszertifikate.

Die Lean-Sitzung liest die Belege später. Liefere ihr Voraussetzungen, exakte rationale Aussagen, endliche Überdeckungssemantik und klar benannte noch offene Anschlussstellen. Behaupte keinen fertigen Lean-Anschluss und keine belastbare Aufwandsschätzung, wenn sie nicht vorliegen. Änderungen in F/lean und F/lean_prep sind nicht Teil dieses Auftrags.

## 8. Pflichtlektüre und mitgelieferte Codequellen

Lies zuerst ausführlich:

- `P/results/axis-rest-20261005/README.md` und `ENTARTETER_ACHSENREST_BEWEISSTAND.md`; führe den netzfreien, nicht schreibenden Python-/JS-Replay der 62 positiven Rahmenbeispiele aus und prüfe die dort gebundenen unveränderten Grundquellen. Die Beispiele widerlegen eine strengere allgemeine Rahmenzählung, schließen aber keine 17er-Packung aus;

- F/superhart/RESULT.md vollständig, insbesondere die ursprünglichen Pool-/Geometriepiloten, den späteren lokalen Normalformfortschritt und das Schlussurteil zur fehlenden universellen Brücke;
- F/superhart/ANALYTISCH.md, HANDOVER.json, CURRENT_STATUS.json und HANDOVER_FOKUS.md; der zwischenzeitliche andere Fokus dient ausschließlich als Bausteinquelle;
- F/schranke/RESULT.md vollständig, besonders §2.2 und §9.5 bis zu den Nachträgen vom 05.10., 13:23 und 14:02;
- F/schranke/SCHRANKEN.md sowie die späteren Korrekturen früherer Schattenbefunde in RESULT.md;
- die drei aktuellen ft_*-Bäume, deren Gesamtprüfberichte und F/schranke/analysis/superhart2/;
- F/CONTEXT.md sowie bei Bedarf F/degen/RESULT.md, F/cellcap/RESULT.md, F/nextrun/ANALYSE_2026-10-01.md und F/gh/cloud_REPORT.md. Historische Status-, Rechner- und Budgetangaben darin sind nicht automatisch aktuell.

Besonders relevante Beweise unter F/superhart:

VIRTUELLE_ECKEN_BEWEIS.md, WANDPOTENTIAL_BEWEIS.md, MITTENKAPAZITAET_BEWEIS.md, PHYSISCHE_PROFILE_BEWEIS.md, WAND_NEIGUNGS_KAPAZITAET_BEWEIS.md, ECK_BEGRADIGUNG_BEWEIS.md, ECK_WANDKONTAKT_BEWEIS.md, ECK_CHIRALER_KONTAKT_BEWEIS.md, SIGNIERTE_RAHMEN_NORMALFORM_BEWEIS.md, QUADRANTEN_PAAR_NORMALFORM_BEWEIS.md, RAHMEN_QUADRANTEN_UND_WANDWINKEL_BEWEIS.md, GEMISCHTE_AUFWAERTSACHSE_BEWEIS.md, ECK_WAND_HOHE_NEIGUNG_BEWEIS.md, ZWEI_HOCHGENEIGTE_WANDQUADRATE_BEWEIS.md, NORMALFORM_KOMPOSITION_BEWEIS.md, KLASSENPROFIL_ENTHALTENHEIT_BEWEIS.md, TIED_D4_PROJEKTIONSBLATT_BEWEIS.md und BILDPRODUKT_BLATT_BEWEIS.md.

Alle folgenden Quellen befinden sich bereits in deinem eigenen vorbereiteten Runtime. Lies die Herkunft aus dem Manifest; passe nur Arbeitskopien an. Nützliche Quellen:

- F/schranke/tools/: tree_driver.py, node_ops.py, rulecg.py, sysbuild.py, split_choice.py, tree_audit.py, lib_build.py, wcheck.py, verify_classprofile_rules.py, export_rules.py, tree_certify.py und die aktuellen ft_*-Hilfen;
- F/schranke/code/: tbnb_certify.py, tied_lp.py, capped_lp.py, tbnb_cg.py und verify_box.js;
- F/superhart/tools/: physical_frame_lp.py, die rationalen Geometrie-/Normalformprüfer, verify_tied_projection_cover.py, profile_monotone_batch.py sowie verify_geometric_subtree.py und .js.

Verwende die tatsächlich vorhandenen neuesten Versionen und dokumentiere Kopierhashes. Eine historisch genannte Option ist keine Garantie, dass sie im aktuellen Treiber gleich funktioniert.

## 9. Cloud-Umgebung, Arbeitsgrenzen und Veröffentlichung

Arbeite ausschließlich in deinem eigenen Cloud-Lauf `P/work/` beziehungsweise `P/work-*/` und liefere neue Beweise, Zertifikate, Prüfprotokolle und Berichte nach `P/results/`. `P/sources/`, `P/payload/`, das Snapshot-Manifest und die ursprünglichen Dokumente bleiben unverändert. Der vorbereitete Lauf ist eine eigene Kopie; darin darfst du Code und Baumstände für genau die drei Zielwurzeln anpassen. Bewahre die ursprüngliche Klassen-/Quellbindung und dokumentiere jede Änderung. Kopiere keine neue Aufgabe aus historischen Dateien.

Die Schranke-Quellen innerhalb deines Runtime sind Arbeitskopien, keine laufende fremde Sitzung. Du darfst dort die für deinen Pilot benötigten Programme anpassen oder in einen eigenen Unterordner kopieren. Ändere keine anderen Arbeitsbereiche des Repository, keine alten Quellen und keine master-/team-/Lean-Dateien.

Die operative Umgebung kommt ausschließlich aus `P/work/env.sh`:

```bash
source research/cloud-superhart-20261005/work/env.sh
cloud_use_superhart
# Für einen eigenen vorbereiteten Zielbaum alternativ:
cloud_use_tree ft_f9_c4
cloud_use_tree ft_f10_c3r1
cloud_use_tree ft_f10_c3r2
```

Nutze `$PY` und `$KLEDDAMAG_SRC` aus dieser Umgebung. Die Runtime-Codekopien haben angepasste Dateipräfixe; Python-/Node-Dateileser lösen zusätzlich alte Dateinamen innerhalb unveränderter Belegdaten auf. Belegbytes und mathematische Prüfbedingungen bleiben dabei unverändert. `work/PREPARE_REPORT.json` bindet die reine Codepfad-Anpassung. Neue Programme sollen unmittelbar portable Pfade verwenden.

Der Branch enthält die benötigten Kleddamag-Basiseingaben, native Python-/JS-Kerne, vorhandene globale Regelbibliotheken, lokale Geometriebausteine und vendorte SAT-Solverquellen. Die in `P/requirements.txt` deklarierten Pythonpakete darfst du in einer eigenen Cloud-venv einrichten; das ist Teil dieser Arbeitsumgebung. Neue externe mathematische Datensätze oder zusätzliche Downloads/Installationen außerhalb dieser deklarierten Einrichtung benötigen meine ausdrückliche Freigabe unter Angabe von Quelle, Dateiname und Größe. Replays laden nichts aus dem Netz nach.

Keine Mac-Verzeichnisse, alten venv-Pfade, Server-IP-Adressen, SSH-Verbindungen oder fremden Rechenplätze verwenden. Keine fehlenden Daten einfach durch alte Serverpfade ersetzen. Melde eine belegte Eingabelücke und arbeite parallel an den verfügbaren, davon unabhängigen Aufgaben weiter. Die aktuellen Zielbäume haben im Export keine fehlenden referenzierten LP-Zustände; noch fehlende oder nicht frisch geprüfte Blattzertifikate bleiben trotzdem offene Beweisverpflichtungen.

Alle Caches und temporären Dateien liegen im eigenen Cloud-Lauf. Numerische Bibliotheks-Threads sind auf eins gesetzt; HiGHS verlangt zusätzlich ausdrücklich `threads=1` pro LP-Instanz und eine Kontrolle der tatsächlichen Parallelität. Begrenze Prozesse nach verfügbaren CPUs, Speicher und verbleibender Wanduhr, nicht nach der historischen Serverplatzverteilung.

- Nur HiGHS; kein Gurobi. Keine Lizenzdateien oder Zugangsdaten lesen, ausgeben oder kopieren.
- Nur eigene, eindeutig registrierte PIDs beenden; kein pkill oder pgrep -f mit Mustern.
- Verwende keine alten Watcher, STOP-Dateien, PID-Dateien oder Treiberstarts als Cloud-Autostart.
- Neue Ergebnisse darfst du auf diesem Auftragsbranch als nachvollziehbare Commits liefern und, bei vorhandener Cloud-Schreibberechtigung, pushen. Kein Force-Push, kein Push auf main, kein Merge und keine Veröffentlichungen außerhalb dieses Repository. Sitzungstranskripte werden nicht veröffentlicht.
- Vor aktuellen Zeitangaben date ausführen; CPU und Wanduhr unterscheiden. Entwicklung, eigene Abbrüche, Suche und Prüfung mitrechnen. Historische Budgets anderer Sitzungen sind keine Cloud-Freigabe.
- Keine Python-Optimierung mit -O bei assert-basierten Prüfern. Unveränderliche Eingangsdaten und ursprüngliche SHA-Bindungen bewahren; bloße Dateiumbenennung macht keine neue mathematische Aussage.
- Evidenzstufen strikt verwenden: BEWIESEN / VERIFIZIERT-EXAKT / NUMERISCH / VERMUTUNG / OFFEN. Trenne analytischen Beweis, unabhängigen arithmetischen Replay, Strukturprüfung und tatsächlich geprüften Geltungsbereich. Ein neuer theorem-tragender analytischer Schritt benötigt vor seiner Übernahme einen unabhängigen Audit; fehlt er, kennzeichne dies ausdrücklich.

## 10. Erwartete erste Antwort und Ergebnis

Beginne mit einem ausführlichen, quellenbezogenen Plan. Er muss enthalten:

1. Den mit dem Branch-Manifest und Handoff-Audit abgeglichenen Stand genau dieser drei Wurzeln und die gewählten Quellbindungen.
2. Eine Diagnose je Wurzel, einschließlich der unterschiedlichen Hug-Händigkeiten und des f9_c4-Sättigungsasts.
3. Die vorhandenen Beweisbausteine, ihre konkret nachzuweisenden Voraussetzungen und den fehlenden vollständigen Überdeckungsschritt.
4. Den ersten begrenzten Pilot mit Messgrößen, Kostenrahmen, Abbruchregel und exaktem Zertifikatspfad.
5. Die weitere Reihenfolge bei Erfolg beziehungsweise bei erneutem Stillstand sowie die tatsächlich verfügbare Parallelität innerhalb des Budgets.

Danach arbeite selbstständig an dem gewählten Pilot. Pflege `P/results/RESULT.md` laufend; kopiere nur die fertigen oder klar partiellen, reproduzierbaren Belege aus dem Lauf nach `P/results/`, einschließlich des nötigen Codes und der genauen Startbefehle. Nach dem ersten messbaren Ergebnis gib eine kurze Zwischenmeldung mit einer Tabelle über die drei Piloten: Ausgangszustand, neuer vollständig geprüfter Umfang, ganzer Pilot geschlossen?, offene Verpflichtungen, CPU Suche/Prüfung und Status G1–G3. Kennzeichne noch nicht bearbeitete Piloten ausdrücklich.

Am Ende liefere entweder die drei vollständig exakt geschlossenen Wurzelbäume samt Prüfprotokollen oder den erreichten partiellen Stand mit vollständiger Restpartition, allen gültigen Teilzertifikaten und einer klaren Erklärung des noch fehlenden Beweisschritts. Weitere lokale Fenster, unveränderte LP-Schleifen oder hohe Ausschlussprozente ersetzen den verlangten vollständigen Abschluss nicht.
