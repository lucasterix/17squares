# Superharter Kern – Ergebnis und Prüfprotokoll

Stand der früheren Serverbilanz: 2026-10-03 03:46:21 CEST. **Die Arbeit wurde auf erneuten Nutzerauftrag lokal fortgesetzt.** §§1–23 bewahren die Serverphase; die fortgesetzte analytische Arbeit folgt ab §24. Aktueller Nachtrag: 2026-10-04 01:52:03 CEST, unmittelbar vorher mit `date` gelesen. Die neueren Abschnitte sind für den aktuellen Forschungsstand maßgeblich.

## 0. Auftrag, Grenzen und derzeitiges Urteil

Ursprünglicher Auftrag: die 14 Wurzelfälle aus `AUFTRAG.md`, mit G1–G3. **Aktuelle ausdrückliche Nutzerpriorität: f11_c3 und f10_c4 (Burns-Wurzeln).** E1 wird als Beweiskontext gelesen. Der Arbeitsplan für den geänderten Fokus steht in `PLAN_F11C3_F10C4.md`.

**Aktueller Stand: G1 NICHT ERREICHT, 0/5 Testknoten vollständig geschlossen; der dokumentierte lokale Pilot liefert keinen Gesamtbeweis. Alle 14 Wurzelfälle bleiben durch diese Arbeit offen.** Bewiesene Wandpotential-, Anker-, Mittenkapazitäts- und Posevereinigungssätze sowie exakt geprüfte lokale Karten liegen vor. Ein globaler Knotenausschluss folgt daraus noch nicht. Python-, JS- und Replay-Prüfungen der Serverphase gelten für einzelne Profile und partielle Mehrprofillisten; G2 für ganze Testknoten und G3 bleiben OFFEN.

Die frühere Serverübergabe steht in `HANDOVER.json`. Der aktuelle lokale Registerstand steht in `CURRENT_STATUS.json`. Die neuesten vollständigen lokalen Profilabschlüsse und die gebundenen partiellen Wurzelpartitionen stehen ab §96; die bestätigte Abschlussbilanz und die verbleibende Beweislücke stehen in §104. Weiterhin null vollständige Abschlüsse der ursprünglich vorgegebenen fünf G1-Testknoten. Fremde Treiber, Wächter und Daten wurden nicht verändert. Die fortgesetzte lokale Arbeit benutzt keine Server und keine Unteragenten; es erfolgen keine Installation oder Veröffentlichung.

**Rechenrahmen:** SSH zu `204.168.253.23` funktioniert als root mit dem vorhandenen Schlüssel `~/.ssh/s17_hetzner_ed25519`. Der Rechner meldet 32 logische CPUs, cpuset `0-31`, ungefähr 132 GB RAM. Fremde Rechen- und Prüfprozesse laufen dort. Drei Stunden entsprechen daher höchstens **96 CPU-h bei vollständiger alleiniger Nutzung**. Die freigegebenen 300 CPU-h sind eine Obergrenze, keine in diesem Zeitfenster verfügbare Kapazität. Tatsächlich nutzbare CPU-Zeit wird gemessen und kann deutlich niedriger sein. Keine weitere Maschine wird für eigene Rechnungen vorausgesetzt.

Die lokale vorgegebene Python-Umgebung startet: Python 3.12.13; numpy, numba und highspy importieren. Kein Exit 137 im Vorbereitungstest. Caches liegen unter `superhart/`.

Lokale Schreibgrenze: ausschließlich dieser Ordner. Die Rechnung lief im unabhängigen Remote-Spiegel `/root/superhart/`. Auch dort alle eigenen Ausgaben, temporären Dateien und Caches in diesen Ordner; keine Verweise auf fremde schreibbare Logs, Plätze oder Cacheverzeichnisse. Fremde Umgebungen und Kleddamag werden nur gelesen. Kein Gurobi, keine Installation, kein Download bis zum lokalen CaDiCaL-Piloten; dessen autorisierte Quellenkopie bleibt ausschließlich in F/superhart, keine Veröffentlichung.

## 1. Quellen und belastbare Ausgangsdaten

Ausgewertet: `F/CONTEXT.md`; `F/schranke/RESULT.md`, insbesondere Regeln/Prüfer und §9.5–11; `F/nextrun/ANALYSE_2026-10-01.md` §1.2–1.4 und §3.4; `F/cellcap/RESULT.md`; `F/degen/RESULT.md`; `F/gh/cloud_REPORT.md`; die relevanten Teilungs-, LP-, Profil-, Überdeckungs- und Prüfermodule.

Wichtiger neuer Quellenstand: Der Schranke-Bericht enthält bereits den Nachtrag 02.10., 23:53. „Bänder zuerst“ wurde inzwischen für alle 14 Wurzeln gestartet. Auf dem zugewiesenen Rechner existieren `bf2/` und `bf_g20/` mit neun Wurzelbäumen je Verzeichnis. Baumfelder `running` sind keine Bestätigung, dass ein Prozess noch läuft. Diese Ansätze werden nur gelesen und nicht erneut gestartet.

Zum Quellen-Snapshot waren die direkt lesbaren Remote-Bäume für vier Testknoten verfügbar. Für `f10_c3 r.0.5` stammt der gelesene Stand aus `schranke/agg/state`; Originalpfade seiner LP-Zustände müssen beim Kopieren aufgelöst werden. Einen fehlenden Zustand ersetzt kein erfundener Warmstart.

Schnappschüsse:

- `data/pilot_local_snapshot.json`: Klassen, Ausgangspfade und lokale Baumstruktur.
- `data/remote_preflight_snapshot.json`: Remote-Klassen und Lücken, SHA-256 der gelesenen Bäume, verfügbare LP-Pfade, Fräs- und Bandbaumstände.
- `data/lemma_constants.json`: rationale Nachprüfung der Konstanten des Sehnenlemmas. PASS für Bandanfang, Kosinusschranke und strenge Länge über T; ausdrücklich kein Geometrie- oder Teilbaum-Zertifikat.

**Historischer Ausgangsstand, NUMERISCH, fremde Rechnung:** Die Lücken sind aus den vorhandenen Zuständen übernommen. „Offen“ in dieser Tabelle bedeutet `pending` oder `running` im Schnappschuss, nicht einen neuen eigenen Befund.

| Testknoten | Ausgangslücke | Nachkommen / nicht abgeschlossen | eigener Ansatz: Lücke danach | vollständig geschlossen? | eigene LPs / CPU |
|---|---:|---:|---|---|---|
| f10_c3 r.2.4.3 | +0,183621 | 40 / 34 | noch nicht gemessen | OFFEN | 0 / kein Pilot |
| f10_c3 r.1.5 | +0,125550 | 24 / 19 | noch nicht gemessen | OFFEN | 0 / kein Pilot |
| f9_c4 r.0.5.3.1 | +0,109732 | 6 / 6 | noch nicht gemessen | OFFEN | 0 / kein Pilot |
| f10_c3 r.0.5 | +0,124795 | 46 / 37 | noch nicht gemessen | OFFEN | 0 / kein Pilot |
| f10_c2 r.4.4.3 | +0,102877 | 40 / 34 | noch nicht gemessen | OFFEN | 0 / kein Pilot |

Der Fräs-Pilot `f10_c3 r.2.5.2` ist im gelesenen Remote-Stand noch offen: 120 Nachkommen; 34 Teilungen, 12 LP-Ausschlüsse, 7 leere Knoten, 61 pending und 6 running. Er ist kein belegter vollständiger Ausschluss und keine belegte Beschleunigung.

**VERIFIZIERT-EXAKT laut fremdem Prüfbericht:** Die schmalen F1- und Bprof-Profilknoten schließen. Das bedeutet nicht, dass ihre Eltern oder alle Zählvektoren schließen.

**NUMERISCH laut fremdem Bericht:** Ein F1-Gewicht deckt 105/5 488 000 Zählvektoren; ein Bprof-Gewicht 40/4 704 000. Das spricht gegen eine ungezielte Sammlung einiger weniger Profilgewichte. Ansatz A muss nachweislich wesentlich größere Mengen je neuem LP erfassen.

## 2. Ansatz A – adaptive Gewichtsüberdeckung

### 2.1 Idee und Gültigkeit – BEWIESEN

Eine Elternklasse k wird an exakten Kettenindizes in Bänder b zerlegt. Es gelten ganzzahlige Zählungen `n[k,b] >= 0` und `sum_b n[k,b] = n[k]`. Randüberlappungen werden durch eine feste Wahl der Zuordnung aufgelöst; die gewöhnlichen t-Teilungen überdecken alle Möglichkeiten. Das D4-Klassenmodell wird beibehalten.

Für jedes gültige nichtnegative Ladungsgewicht w liefern die bestehenden exakten Prüfer Klassenminima Γ[k,b](w) und Budget M(w). Für jede Packung mit diesem Zählvektor gilt

`sum_(k,b) n[k,b] Γ[k,b](w) <= M(w)`.

Ein Pool von Gewichten schließt den Elternknoten genau dann, wenn **für jeden überdeckungsrelevanten Zählvektor** mindestens ein Gewicht die strenge Gegenungleichung beweist, oder der Vektor mit einem gültigen Leertest ausgeschlossen ist. Eine endliche Disjunktion gültiger Ausschlüsse ist gültig. Sie verlangt kein gemeinsames robustes Gewicht.

Ein Pool kann einen Zählvektor, dessen vollständiges Profil-LP weiterhin offen ist, nicht durch reine Buchführung schließen. Überdeckung spart wiederholte LPs; sie ersetzt keine fehlende geometrische Stärke.

### 2.2 Ausführung

1. Klassen und erforderliche LP-Zustände als echte Kopien isolieren; SHA-256, Quelle, Parameter und Kopierzeit protokollieren. Schreibpfade der kopierten Module prüfen. Keine fremden Startskripte übernehmen oder ausführen, die `S`, Slots oder Caches auf `schranke` setzen.
2. Pro Testknoten die vorhandenen relevanten Gewichte einsammeln: Eltern, schmale Profile und bereits gerechnete Bandkinder. Der Elternvektor dient nur als Kontrolle; seine Wirkungslosigkeit wird nicht erneut erforscht.
3. Mit einer groben, klassenspezifischen Bandzerlegung beginnen. Vorhandene 20°-Ergebnisse wiederverwenden; bei F1 Wand-/Innenverengungen berücksichtigen. Nur an nachweislich ungedeckten Profilen die feineren Grenzen 11,8/20/28/36/41° verwenden. Persistierte Grenzen sind Kettenindizes und rationale Endpunkte, keine Float-Gradwerte.
4. Bandminima einmal je `(Systemhash, Gewicht, Box, Kettenstück)` berechnen. Zählmengen blockweise oder als Bitmengen führen; keine dichte Matrix „Millionen Profile × alle Gewichte“ dauerhaft speichern.
5. Ungedeckte Profile vollständig bestimmen. Enumeration ist für wenige Millionen kleiner Zählvektoren möglich; bei größerer Menge dient HiGHS-MIP ausschließlich als Suchhilfe. Ein Float-MIP-Status `infeasible` zählt niemals als Überdeckungsbeweis.
6. Neue LPs an ungedeckten Profilen rechnen. Zunächst Warmstart aus Stützzeilen und vorhandene aktive Regeln, unveränderte Normierungspolitik ohne Eck-Normierung. Weder zusätzliche CG-Runden noch alternative Normierungen bilden einen eigenen Suchansatz.
7. Erst wenn ein Profil schließt, ein benachbartes Gewichts-LP versuchen: Das Ausgangsprofil behält eine positive Sicherheitsmarge; für eine kleine explizite Nachbarschaft wird die kleinste Marge maximiert. Die Klassen-/Band-Separation muss auch nach dieser Gewichtsänderung vollständig nachlaufen. Große Nachbarschaften können wieder am robusten Eltern-LP scheitern; deshalb nur lokal und adaptiv erweitern.
8. Nach jedem neuen Gewicht sofort alle Zählprofile nachbewerten. Gezählt wird der **zusätzliche** Ausschluss pro CPU-Zeit. Schließen nur isolierte Profile, ist das ein negatives Ergebnis für A, selbst wenn deren LP-Marge gut aussieht.
9. Restprofile entweder durch gültige Teilungen bearbeiten oder den Ansatz abbrechen. Es gibt keinen Status „geschlossen“, solange ein Zählvektor ungeprüft bleibt.

Teilweise zugewiesene Zählblöcke können billig ausgeschlossen werden: Für ein Gewicht lässt sich die kleinste Summe `sum nΓ` unter Zählsummen und ganzzahligen Unter-/Obergrenzen je Klasse durch Auffüllen der billigsten Bänder exakt berechnen. Ist schon diese Summe größer als M, gilt der Ausschluss für den ganzen Block. Die vollständige Blocküberdeckung wird unabhängig nachgespielt.

### 2.3 Frühe Entscheidung

Alle fünf Knoten bekommen einen kurzen ersten Pilot. F1 und `r.2.4.3` sind die ersten beiden technischen Kontrollfälle, weil dafür schließende Profilgewichte bekannt sind. Sie ersetzen nicht die Prüfung der übrigen drei Knoten.

Der erste messbare Zwischenbericht enthält für alle fünf Knoten: Ausgangslücke, Lücken der tatsächlich gerechneten Profile, Gesamtzahl und Restzahl der Zählvektoren, Poolgröße, zusätzliche Abdeckung je LP, vollständiger Abschluss ja/nein, CPU und Prüfstand.

Die größte Lücke ausgewerteter Restprofile ist **keine** obere Schranke für unbewertete Profile. Das wird ausdrücklich getrennt. Bei vollständiger Überdeckung ist stattdessen die kleinste exakte positive Ausschlussmarge über die ganze Menge anzugeben.

**Abbruch A:** Kein Vollabschluss, wenn die Überdeckung weiter nur einzelne Nachbarprofile gewinnt oder schwerste gezielt gerechnete Profile trotz vollständiger Separation offen bleiben. Zunehmende Poolgröße allein ist kein Fortschritt. Nach dem begrenzten Erstpilot geht es dann zu B/C statt zur Millionenzählung mit eigenen LPs.

## 3. Ansatz B – Neigungssehnensatz und Wandzuordnung

### 3.1 Konkretes Lemma – BEWIESEN, elementares geometrisches Argument

Sei D = 4/5. Betrachte alle Einheitsquadrate mit Zentrum im Abstand höchstens D von einer festen Containerwand. Die zur Wand parallele Linie im Abstand D schneidet jedes dieser Quadrate im Inneren. Ihre Schnittintervalle haben disjunkte Innere und liegen auf einem Segment der Länge T. Daher ist die Summe ihrer Sehnenlängen höchstens T.

Für die untere Wand seien `(x,y)` das Zentrum, `c = cos θ`, `s = sin θ`, mit kanonischer Neigung `0 <= θ <= 45°`. Spiegelungen ändern die Sehnenlänge nicht. Containment erzwingt `y >= (c+s)/2`; wegen Wandnähe gilt `y <= D`. Für `d = D-y` ist also `0 <= d <= D-(c+s)/2`.

Die horizontalen Querschnittsbedingungen für u = X-x sind

`|c u + s d| <= 1/2` und `|-s u + c d| <= 1/2`.

Aus dem Schnitt dieser zwei Intervalle folgt, bei s = 0 direkt und sonst durch Vergleich ihrer Endpunkte, die untere Schranke

`ell(θ) >= 1/c` für `c >= D`,

`ell(θ) >= (c+s-D)/(c s)` für `c <= D`.

Begründung: Bis `d = (c-s)/2` ist die Länge 1/c; danach fällt sie linear. Das größte zulässige d liefert das Minimum. Die Fallgrenze ist genau `c = D`.

Im zweiten Fall setze q = c+s. Dann lautet die Schranke `2(q-D)/(q²-1)`. Ihre Ableitung hat das Vorzeichen von `-q²+2Dq-1 < 0`, weil D < 1. Wegen `q <= sqrt(2)` ist sie mindestens `2 sqrt(2) - 8/5`.

Folglich hat **jedes** wandnahe Quadrat Sehnenlänge mindestens 1. Für Quadrate mit `c <= 500/613` gilt sogar

`ell >= 613/500 = 1,226`.

Im ersten Fall folgt das aus 1/c; im zweiten gilt `2 sqrt(2)-8/5 > 613/500`, denn `sqrt(2) > 1413/1000` und `1413² < 2·1000²`.

Die Grenze liegt unter der vorhandenen 36°-Bandgrenze. Für den exakten Kettenanfang `t = 1949/6000` lässt sich `c = (1-t²)/(1+t²) <= 500/613` durch reine rationale Rechnung prüfen; größere reale t bis tan(π/8) behalten die Ungleichung.

**Folgerung:** Wenn vier Quadrate einer Wand zugeordnet sind, können höchstens zwei davon im so definierten hohen Neigungsband liegen. Drei hohe und ein weiteres ergäben mindestens

`3·613/500 + 1 = 2339/500 = 4,678 > T`.

Dies ist eine neigungsbewusste Verschärfung der bestehenden Wandkapazität. Der Beweis verwendet volle Einheitsquadrate, nicht geschrumpfte LP-Kerne. Die gemessene Wirkung steht in §§11–13 und §17.2: endliche Aussonderungen, aber kein ganzer Elternabschluss und kein LP-Gewinn.

### 3.2 Verwendung im Pilot

Die genaue Zuordnung auf vier physische Wände und vier Ecken wird als endliches notwendiges Zählmodell geführt. Eckquadrate belasten zwei angrenzende Wände. D4-Bilder und mehrdeutige Grenzzuordnungen müssen vollständig erhalten bleiben; aus gefalteten Klassen darf keine bestimmte Wandverteilung angenommen werden.

Erster Test: Für ungedeckte Bandzählvektoren prüfen, ob überhaupt eine zulässige Wand-/Eckzuordnung existiert, unter Lemma A, Eckkapazität und dem neuen Sehnensatz. Nur nach vollständig exakt geprüfter Unmöglichkeit ist der Zählvektor geometrisch leer. Keine pauschale Rundung fraktionaler Wandmassen.

Weitere rationale Band-Sehnenuntergrenzen können denselben Beweis nutzen. Sie werden erst aufgenommen, wenn die Diagnose eine konkrete Verletzung zeigt. Positionsgitter und runde Regionen werden nicht wiederholt.

Neue Leertests werden als eigener Typ dokumentiert und erhalten eine unabhängige endliche Kontrolle. Falls eine LP-Zeile statt eines Leertests genutzt wird, braucht ihr rationaler Dual denselben separaten Beleg. Die alten Prüfer dürfen Zusatzbedingungen nicht stillschweigend als Basisregeln behandeln.

**Abbruch B:** Kein relevanter Anteil der ungedeckten Profile scheidet aus oder der dadurch reduzierte A-Pilot bleibt offen. Keine Ausweitung auf unbewiesene Breiten-/Nachbarschaftsbehauptungen.

## 4. Ansatz C – lokaler geometrischer Ausschluss mit vollständigem Komplement

**Gültigkeit des Ansatzes:** Gewöhnliche rationale x/y/t-Teilungen überdecken Fenster und Komplement. Innerhalb ausreichend kleiner Fenster können Containment und paarweise Nichtüberlappung mit Intervall-Trennachsen geprüft werden. Eine Verzweigung über alle möglichen Trennachsen muss vollständig sein; ein einzelnes beobachtetes Kontaktwort ist kein Einschlusssatz.

**Nicht als Beweis verwendbar:** Ein exakt geprüftes Beispiel bei T+0,028, T+0,074 oder T+0,086 ist eine obere Schranke für das kleinste L in seiner Klasse. Es liefert keine positive untere Schranke und keinen Starrheitsradius. Aus „der Optimierer findet nichts Besseres“ folgt kein lokaler Ausschluss.

Vorgehen nur nach Auswertung des bestehenden Fräs-Piloten und gezielter Diagnose des A/B-Rests:

1. Ein kleines rationales Fenster wählen; alle D4-Zuordnungen und wiederholten Klasseninstanzen behalten.
2. Im Fenster zuerst vorhandene scharfe Band-LPs einsetzen. Nur verbleibende kleine Bereiche mit einem kopierten lokalen Intervall-/Trennachsenprüfer bearbeiten.
3. Unmöglichkeit exakt zertifizieren, inklusive Klassenbindung und aller Verzweigungen. Ein SEMI-Burns-Beleg darf nicht auf einen verformten f10_c3-Knoten übertragen werden, dessen Hypothesen er nicht erfüllt.
4. Alle Komplementkinder schließen. Das Fenster allein ist kein G1-Ergebnis.

Geometrische Ausschlüsse werden im Bericht gesondert ausgewiesen. Für G1 wird die vorgegebene Messlatte nicht durch eine neue Erfolgsdefinition ersetzt: jeder Zweig braucht LP-Ausschluss oder einen gültigen Leernachweis. Ein neuer geometrischer Leernachweis verlangt seine eigene exakte Definition und G2-Prüfung.

**Abbruch C:** Der Fräsbaum produziert überwiegend neue offene Komplementfälle, die Instanzaufzählung wächst unbeherrscht oder die lokale Unmöglichkeit bleibt unbewiesen. Dann einen konkreten Rest mit Größen, Hypothesen und Kosten als Architekturproblem dokumentieren.

Level-2/Paarladungen werden erst bewertet, wenn A–C G1 nicht erreichen. Innerhalb des kurzen Fensters wäre ein neuer Paar-Sweep mit zwei unabhängigen Prüfern kein belastbar zugesagter Abschluss.

## 5. Zertifikate und G2

### 5.1 Bevorzugter Pfad: unveränderte Geometrieprüfer

Für jedes Poolgewicht ein Klassenprofil-Zertifikat mit **allen** benötigten Bandklassen exportieren, auch denen, die im ausschließenden Zeugenprofil Anzahl 0 haben. Die gelesenen Python- und JS-Prüfer akzeptieren solche Nullzählungen und berechnen dennoch deren Minima. Damit können beide vorhandenen Geometrieprüfer die ganze Koeffiziententabelle nachrechnen, ohne einen neuen geometrischen Sweep.

Der Zeugenvektor muss selbst gültig sein und strikt schließen; er ist keine Behauptung über die übrigen Profile. Leere Bandklassen werden ausdrücklich mit einem Leertest behandelt; `None` ist kein beliebig großes Minimum.

Die zunächst geplante neue Hülle heißt **Mehrprofil-Blatt**. Sie enthält:

- Version, exaktes T, Basiszertifikat-Hash und Bindung an die Elternklassen;
- exakte Bandpartition je Klasse, Zählsummen, feste Reihenfolge der Unterklassen;
- Poolzertifikate mit relativen Pfaden und SHA-256;
- vollständige Zählüberdeckung als explizite Listen oder lückenloser endlicher Zählentscheidungsbaum;
- Zuordnung jedes abgedeckten Zählvektors/-blocks zu einem Poolgewicht;
- gesonderte gültige Leertests und ihre Referenzen;
- Prüfresultate und kleinste strenge ganzzahlige Marge.

Jede zugewiesene Gruppe muss tatsächlich die Ungleichung ihres Gewichts erfüllen. Es reicht nicht, nur die Vereinigung ausgegebener Listen zu zählen. Die Zählmenge wird aus den Elternklassen neu konstruiert; Lücken, ungültige Zählungen und falsche Klassensummen werden abgelehnt.

### 5.2 Drei getrennte Nachweise

1. Python `verify_classprofile_rules.py`: Basis, Regeln, Ketten, Minima und Budget jedes Poolgewichts.
2. Unabhängig JS `verify_box.js`: dieselben Minima/Budgets bitgleich; zusätzliche Poolhüllenprüfung mit BigInt für strenge Zählungleichungen und vollständige Überdeckung.
3. Baum-Replay: gewöhnliche Teilungen weiterhin mit `tbnb_certify.replay`; zusätzlich explizite Prüfung des neuen Blatttyps und seiner virtuellen t-Teilung. Der vorhandene Replay behandelt Nicht-Teilungen nur als Blätter. Dass er einen unbekannten Status besucht, ist **kein** Nachweis für dessen Gültigkeit.

Fallback bei kleiner Ausgabe: vollständige gewöhnliche t-Teilbaumstruktur ausgeben und die bestehenden Blattzertifikate verwenden. Bei sehr großer Ausgabe die Mehrprofil-Hülle samt BEWIESENem Überdeckungssatz ausliefern, statt Millionen Einzel-LPs zu verlangen.

Notwendige Negativkontrollen für die neue Hülle: fehlender Zählvektor, falsche Bandsumme, verschobene Bandgrenze, ungültiger Zertifikat-Hash, falsche Elternbindung, nicht strenge Marge 0 sowie manipulierter Geometrie-Leertest. Das sind sinnvolle Prüfungen des neuen Vertrauenspfads.

**G2 erreicht erst:** alle Poolgewichte und Leertests geprüft, vollständige Überdeckung geprüft, Teilbaumstruktur und Bindungen geprüft, keine ungeprüften neuen Blätter. Ein Float-G1 ohne diese Resultate bleibt ausdrücklich NUMERISCH.

## 6. Budget, Reihenfolge und Abbruchsteuerung

Planungsbudget unter der realen Drei-Stunden-Grenze: zunächst **bis etwa 60 CPU-h**, abhängig von verfügbarer Kapazität; keine Zusage, dass fremde Last diese Nutzung zulässt. Die 300-CPU-h-Grenze wird nicht ausgeschöpft, indem nach Ablauf unbeaufsichtigt weitergerechnet wird.

| Arbeit | vorgesehene eigene CPU-Obergrenze | Bedingung |
|---|---:|---|
| Isolierung, Quellen-/Prüfpfad und kurzer A-Pilot über alle fünf Knoten | 10 h | sofort nach dieser Planung |
| A vertiefen oder gezielter A+B/C-Pilot | 12 h | messbarer Fortschritt oder diagnostizierter Rest |
| vollständiger G1-Abschluss der aussichtsreichsten Knoten | 24 h | mindestens ein Burns-Schatten weiter priorisiert |
| exakte Nachprüfung, Überdeckung, Replay und begrenzte Reparatur | 10 h | früh mit ersten schließenden Gewichten beginnen |
| G3, Übergabepaket und Abschlussprotokoll | 4 h | G3 nur bei G1; Dokumentation immer |
| **Summe** | **60 h** | zusätzlich harte Wanduhrgrenze |

Die CPU jedes Testknotens wird über alle eigenen Ansätze kumuliert; **höchstens 20 CPU-h je Knoten**. Export und Prüferkosten werden zusätzlich separat und im Gesamtaufwand ausgewiesen. Wiederholungen, abgebrochene LPs, Worker-Unterprozesse und bereits verbrauchte eigene CPU gehören in die Buchführung. Fremde Vorarbeit wird als solche genannt.

Anfangs zwei eigene Einthread-Worker; weitere Worker nur bei tatsächlich freier CPU/RAM-Kapazität. Eigene Jobs brauchen keine `schranke/slots`. Jeder Prozess erhält registrierte PID, Knotenzuordnung und Budget. Beendet werden ausschließlich eigene explizite PIDs. Parallelität betrifft Rechenprozesse, keine Agentendelegation.

Grobe Wanduhrplanung relativ zum Arbeitsbeginn: Vorbereitung zuerst; erster Messbericht nach dem kurzen A-Pilot; dann ein gezielter Methodenwechsel statt drei gleichzeitiger großer Forschungsbaustellen; die letzte Phase für Prüfung und Übergabe reservieren. Exakte Blattprüfungen laufen bereits hinter ersten Ausschlüssen her. Spätestens vor dem Ende keine neuen Aufgaben mehr starten, deren verbleibende Kosten die Prüfreserve verbrauchen.

Ein eigener Supervisor misst reale verbrauchte CPU und verbleibende Wanduhr. Er senkt die gestartete Arbeit bei fremder Last, berücksichtigt Kinderprozesse und liefert bei Budgetende eine vollständige Restliste. Ein laufender Job ist kein erzieltes Gate.

## 7. G1–G3 und Hochrechnung auf 14 Wurzeln

**G1:** Mindestens drei der fünf Testknoten vollständig geschlossen, darunter mindestens einer aus `f10_c3 r.2.4.3` oder `r.1.5`. Alle Zählfälle und alle etwaigen Lage-/Fensterkomplemente berücksichtigt. Eigene CPU je Testknoten höchstens 20 h. Ein schließendes Saatprofil oder ein hoher Prozentwert genügt nicht.

**G2:** Die vollständigen G1-Teilbäume bestehen Python, unabhängige JS-Prüfung und Replay einschließlich neuer Blattdefinitionen.

**G3:** Erst anschließend aus Messungen extrapolieren. Die fünf Testknoten sind keine fünf vollständigen Wurzeln. Deshalb nicht deren Durchschnitt mit 14 multiplizieren.

Pro Wurzel die bestehende offene Front in disjunkte Teilknoten bzw. nachgewiesen gemeinsam behandelbare Bereiche zerlegen. Für jeden Bereich die passende gemessene Schwierigkeit, nötige Gewichte/LPs, Zertifikat- und Prüfkosten ansetzen. Gemeinsame Gewichte dürfen wiederverwendet werden; Klassenminima für andere Boxen müssen erneut gültig bestimmt werden.

`C_Wurzel = C_Import/Start + sum C_disjunkte_Restbereiche + C_Zertifikate + C_Replay + Reparaturreserve`.

Median- und vorsichtige obere Schätzung nebeneinander; unbekannte Übertragbarkeit ausdrücklich OFFEN. Die Wanduhrschätzung verwendet gemessene effektive CPU-Leistung und Speichergrenze, nicht nur nominell 32 CPUs. Den Zielwert unter 40 CPU-h pro Wurzel gegen die **vollständige** Summe prüfen. Vergangene fremde Kosten bleiben getrennt von den zusätzlich erwarteten Kosten.

Bei erfülltem G1, aber einer Prognose deutlich über 40 CPU-h pro Wurzel, ist die Methode ein begrenzter Teilbaumgewinn und noch keine Lösung für den gesamten Kern. Keine ungesicherte Skalierung.

## 8. Übergabe und Lean

Pro geschlossenem Testknoten: Elternklassen, vollständiges eigenes Teilbaum-/Mehrprofil-Zertifikat, Pooldateien mit SHA-256, Python-Protokolle, JS-Protokolle mit Minimaabgleich, Überdeckungsprotokoll, Replayprotokoll, Quellenmanifest und eigene CPU-Aufstellung. Alles in `superhart/`; fremde Bäume werden nicht umgeschrieben.

Bei A dürfte Lean vor allem einen endlichen Zählüberdeckungssatz und die Bindung an vorhandene Ladungsblätter benötigen. Das ist eine strukturelle Aufwandseinschätzung, keine Zusage über die vorhandene Lean-API. Bei B kommt das Sehnenlemma samt Wandzuordnung hinzu. Bei C müssen alle lokalen Intervall-/Trennachsen-Nogoods und ihre Vollständigkeit formal angeschlossen werden. D hätte erheblich größeren Prüf- und Formalisierungsumfang.

**Empfehlung:** A in kurzer, messbarer Form beginnen; bei schlechter Abdeckung B gezielt an den Restprofilen testen. C nur dort, wo eine konkrete lokale Restregion entsteht und das Komplement bezahlbar bleibt. Scheitern A–C unter G1, klar das Gate verfehlt melden, inklusive Tabelle aller fünf Knoten, CPU, vollständig verbliebener Restmenge und nächstem nötigen geometrischen Einschlusssatz.

## 9. Laufendes Urteil

| Ansatz | Idee gültig? | Wirkung gemessen? | G1 | G2 | G3 |
|---|---|---|---|---|---|
| A: Mehrprofil-Überdeckung | BEWIESEN, endlicher Ladungs-/Zählbeweis | ja, §§10–12, 16–17; weitere Varianten laufen | bisher 0/5 | exakte Teillisten und Profilpfade; kein ganzer Testknoten | OFFEN |
| B: Wandsehnen-Kapazität | BEWIESEN in §§3, 11, 13 | ja, exakte Zählung und direkte LPs | verfehlt: 0/5 | Zählprüfungen exakt; kein ganzer Testknoten | OFFEN |
| C: Fenster plus vollständiges Komplement | gültige Teilungen; lokale Ausschlüsse separat zu beweisen | bestehender Fräsbaum und Gate diagnostiziert, §15 | kein Vollpilot / kein Abschluss | OFFEN | OFFEN |
| D: Level-2 | nur Reserveidee | nicht begonnen | OFFEN | OFFEN | OFFEN |

Die folgenden Abschnitte enthalten die eigenen Messungen. Dieses Dokument stellt bislang keinen Abschluss des mathematischen Auftrags dar.

## 10. Erster eigener Messbericht – Ansatz A, NUMERISCH

Rechenbeginn nach Nutzerfreigabe am 03.10.2026; Startzeit aus `date` 00:55:35 CEST. Aktuelle Zeit vor diesem Eintrag mit `date` gelesen. Unabhängiger Remote-Ordner `/root/superhart`, echte Kopien von Code, Daten und sieben LP-Zuständen; Quellenhashes in `data/SOURCE_*_SHA256.txt` im Remote-Spiegel. Keine fremden Prozesse oder Plätze verändert.

Bandpartition: exakte Kettenindizes `[0,620,1949,2243,2486]`, entsprechend ungefähr 0/11,8/36/41/45°. Alle Zählvektoren dieser Partition wurden numerisch nachbewertet. Pro Knoten zunächst Elterngewicht und vorhandenes F1-/Bprof-Gewicht, danach ein neues LP auf dem am schlechtesten gedeckten Zählprofil.

| Testknoten | vorher M−need | danach: vollständiger Float-UB−need am **gewählten Profil** | Poolabdeckung vorher → danach | gesamter Knoten zu? | neue LPs | CPU des abgeschlossenen Erstpiloten |
|---|---:|---:|---:|---|---:|---:|
| f10_c3 r.2.4.3 | +0,183621 | −0,146732 | 40 → 480 / 4 704 000 | nein | 1 | 0,039 h |
| f10_c3 r.1.5 | +0,125550 | −0,374119 | 0 → 1 803 / 3 763 200 | nein | 1 | 0,059 h |
| f9_c4 r.0.5.3.1 | +0,109732 | −0,229835 | 105 → 1 210 / 5 488 000 | nein | 1 | 0,071 h |
| f10_c3 r.0.5 | +0,124795 | −0,169180 | 0 → 220 / 1 344 000 | nein | 1 | 0,035 h |
| f10_c2 r.4.4.3 | +0,102877 | −0,292990 | 0 → 10 708 / 9 408 000 | nein | 1 | 0,050 h |

Die CPU umfasst die erste vollständige Poolnachbewertung, das eigene Profil-LP und die erneute vollständige Poolnachbewertung. Laufende Folgepiloten, exakte Prüfungen und Fehlversuche sind zusätzlich zu buchen. Die Profil-LPs haben `status=excluded` nach vollständigem Float-Minimatest. Ihre früheren LP-Zielwerte liegen teilweise deutlich tiefer, weil der Ausschluss schon vor endgültiger LP-Konvergenz feststeht; deshalb steht in der Tabelle der konservative UB aus den vollständig nachgerechneten Minima.

**Urteil:** G1 noch nicht erreicht (0/5 vollständig). Gezielt gerechnete Gewichte sind besser als bloßes Übertragen, decken bisher aber weiterhin kleine Mengen. Der Nachbarschaftspilot soll messen, ob diese Mengen deutlich verbreitert werden können. Ein Fehler in der neuen Sweep-Auswertung (verschachtelte Rückgabelisten) wurde vor Fortsetzung korrigiert; die fehlgeschlagenen Läufe liefern keine Evidenz und zählen als zusätzlicher Aufwand.

Zusätzliche Suche gestartet: ganzzahliges Pricing auf sechs schmalen Bändern für Nicht-Eckklassen. Eckklassen bleiben vollständig breit; dies ist eine konservative Klassenvergrößerung, keine neue Normierung. Eine Float-MIP-Infeasibilität wird ausdrücklich nur als numerischer Kandidat für Überdeckung behandelt, niemals als exaktes Zertifikat. Erste geometrische Blattprüfungen für die fünf schließenden Teilprofile laufen mit den bestehenden Python- und JS-Prüfern.

## 11. Eigener Sehnen-Zählpilot – Ansatz B

**BEWIESEN, globale notwendige Regel.** Sei q=f+c die Gesamtzahl der Wandinzidenzen: jedes Eckquadrat hat zwei, jedes andere Rahmenquadrat eine. Sei H die Zahl der hohen Wandinzidenzen, wobei „hoch“ die kanonische Neigung ab Kettenindex 1949 bezeichnet. Jede Wand trägt höchstens vier Quadrate (Lemma A, alternativ bereits aus der Sehnenuntergrenze 1 und T<5). Tragen m4 Wände genau vier Quadrate, folgt q≤12+m4 und daher m4≥q−12. Nach §3 trägt eine solche Wand höchstens zwei hohe Quadrate; jede andere höchstens drei. Somit H≤12−m4 und insgesamt **H≤min(q,12,24−q)**.

Eckquadrate werden dabei zweimal gezählt, Nicht-Eck-Rahmenquadrate einmal. Es wird keine konkrete Wandzuordnung aus den gefalteten Klassen behauptet. Die Bedingung ist für jede zulässige physische Zuordnung notwendig und darf daher als geometrischer Leertest verwendet werden. Die Boxvoraussetzungen und die rationale Schwelle werden vom unabhängigen Zählprüfer kontrolliert.

Die vollständige Vierband-Zählmenge des Erstpiloten wurde mit Python enumeriert. Eine unabhängige JS-Prüfung benutzt BigInt und erzeugende Polynome: n Quadrate in zwei niedrigen und zwei hohen Bändern haben bei h hohen Quadraten genau (h+1)(n−h+1) Kompositionen; bei Ecken wird der Exponent verdoppelt. Beide Rechnungen ergeben dieselben vollständigen Histogramme.

| Testknoten | q / H-Obergrenze | vollständige Zählmenge | geometrisch leer | verbleiben | Knoten vollständig zu? |
|---|---:|---:|---:|---:|---|
| f10_c3 r.2.4.3 | 13 / 11 | 4 704 000 | 145 600 (3,095 %) | 4 558 400 | nein |
| f10_c3 r.1.5 | 13 / 11 | 3 763 200 | 116 480 (3,095 %) | 3 646 720 | nein |
| f9_c4 r.0.5.3.1 | 13 / 11 | 5 488 000 | 224 000 (4,082 %) | 5 264 000 | nein |
| f10_c3 r.0.5 | 13 / 11 | 1 344 000 | 49 280 (3,667 %) | 1 294 720 | nein |
| f10_c2 r.4.4.3 | 12 / 12 | 9 408 000 | 0 | 9 408 000 | nein |

**VERIFIZIERT-EXAKT:** rationale Konstanten und vollständige ganzzahlige Zählungen, `data/chord_count_probe.json` und `data/chord_count_verify_js.json` (`PASS_INDEPENDENT_INTEGER_COUNT`). Python-Zählung insgesamt ungefähr 0,3 CPU-s. Dies ist keine vollständige LP-Überdeckung. Die verbleibende LP-Lücke wurde durch diesen separaten Leertest nicht verändert oder neu optimiert.

**Urteil:** B allein erreicht G1 nicht. Eine genauere endliche Wand-/Eckzuordnung kann stärker sein; ihr Nutzen ist noch OFFEN. Die Regel eignet sich als zusätzlicher exakter Leertest, derzeit ohne belegten ausreichenden Einfluss auf die harten Reste. Lean benötigt das elementare Sehnenlemma, die Wandinzidenz-Zählung und den endlichen ganzzahligen Test.

## 12. Nachbarschaftsgewichte und adaptive Suche – Ansatz A

Messstand mit `date` am 03.10.2026 01:38:26 CEST gelesen. Ein Nachbarschafts-LP verlangt ein gemeinsames Gewicht für das Saatprofil und jede Verschiebung eines Quadrats in ein anderes Band derselben Nicht-Eckklasse. Eckklassen bleiben breit. Alle Platzierungsbedingungen werden wie im gewöhnlichen Klassen-LP separiert; der gemeinsame Überschuss ist nur eine Suchzielfunktion.

| Testknoten | Status Nachbarschafts-LP | schlechtester Überschuss unter 13 Nachbarprofilen | globale Vierband-Poolabdeckung | CPU LP + Nachbewertung | ganzer Knoten zu? |
|---|---|---:|---:|---:|---|
| f10_c3 r.2.4.3 | konvergiert | +0,274030 | 14 523 / 4 704 000 | 923,704 + 56,565 s | nein |
| f9_c4 r.0.5.3.1 | Budget erreicht | −0,027229 | 1 691 / 5 488 000 | 924,464 + 69,932 s | nein |

**NUMERISCH:** Der Burns-Nachbarschaftspilot schließt alle 13 verlangten Profile. Der Familie-1-Pilot schließt sein Saatprofil, jedoch nicht alle Nachbarn. Die globale Abdeckung ist die Vereinigung von Eltern-, Referenzprofil-, eigenem Saat- und Nachbarschaftsgewicht; vollständige Enumeration, keine Hochrechnung aus Stichproben.

Die sechsbandige adaptive Suche verwendet Integer-Pricing und pro ungedecktem Profil ein gewöhnliches neues LP mit allen geerbten Regelspalten. Bis zum genannten Messstand sind alle abgeschlossenen ausgewählten Profile ausgeschlossen, aber für jeden der fünf Elternknoten existieren weitere ungedeckte Profile. **G1 weiterhin 0/5.** Laufende Berichte stehen in `data/adaptive_*.json` und werden abschließend mit vollständiger Poolzählung ausgewertet.

Zusätzlich gestarteter Effizienzpilot `persistent_pool.py`: Platzierungszeilen und HiGHS-Basis bleiben zwischen Zählprofilen erhalten. Die größte Nicht-Eckklasse wird wie bisher normiert; entsprechend ändern sich die Gamma-Schranken und die Zielfunktion. Die Separation verwendet die tatsächlichen Gamma-Werte aller Klassen. Ein vollständiger Minimatest entscheidet jeden Ausschluss. Neue mathematische Ungleichungen werden hierbei nicht angenommen.

Die fünf Saatprofile des Erstpiloten bestehen inzwischen **VERIFIZIERT-EXAKT** Python und JS mit identischen Klassenminima und Überschüssen. Ihre Eltern bleiben offen; Replay und vollständige Bindung der Profilpfade werden separat ergänzt. Daraus folgt noch kein G2 für einen Testknoten.

## 13. Genauere Wandzuordnung und direkte Winkel-Zähl-Ladungen – Ansatz B

**BEWIESEN, endlicher Zuordnungstest.** Jeder physische Eckplatz ist leer, niedrig oder hoch belegt. Ein belegter Eckplatz trägt dieselbe Winkelkategorie auf seine beiden angrenzenden Wände. Für jede Wand werden weitere niedrige/hohe Nicht-Eck-Rahmenquadrate zugeteilt. Die notwendigen Bedingungen lauten Gesamtzahl≤4 und **500·niedrig+613·hoch≤2337**; die rechte Seite ist floor(500T). Hügelklassen und besondere x-Lagen werden hierbei absichtlich nicht eingeschränkt. Der Test ist deshalb eine konservative Relaxation jeder realen Packung.

Falls keine Verteilung der gegebenen hC hohen Eckquadrate und hS hohen Seitenquadrate existiert, ist das Profil geometrisch leer. Python verwendet eine DP über die vier Wände. Der unabhängige JS-Prüfer zählt direkt alle 3⁴ Eckfärbungen und alle vier Wandbelegungen auf; die vollständigen Vierband-Profilzahlen berechnet er mit BigInt-Polynomen. Beide Verfahren stimmen bitgenau überein.

| Testknoten | exakt leere Vierband-Zählprofile | Anteil | verbleiben | ganz geschlossen? |
|---|---:|---:|---:|---|
| f10_c3 r.2.4.3 | 204 400 / 4 704 000 | 4,345 % | 4 499 600 | nein |
| f10_c3 r.1.5 | 163 520 / 3 763 200 | 4,345 % | 3 599 680 | nein |
| f9_c4 r.0.5.3.1 | 358 400 / 5 488 000 | 6,531 % | 5 129 600 | nein |
| f10_c3 r.0.5 | 76 160 / 1 344 000 | 5,667 % | 1 267 840 | nein |
| f10_c2 r.4.4.3 | 0 / 9 408 000 | 0 % | 9 408 000 | nein |

**VERIFIZIERT-EXAKT:** `wall_assignment_probe.json` und `wall_assignment_verify_js.json`, Status `PASS_DIRECT_WALL_ENUMERATION`. Die neue Blattdefinition lautet „kein zulässiger Eintrag (hC,hS) in der exakt rekonstruierten Wandzuordnungstabelle“. Sie erfordert §3s Sehnenlemma, Eckkapazität (zwei Zentren in [1/2,D]² hätten Abstand²≤2(D−1/2)²<1), korrekte Eck-/Seitenklassenzuordnung und die vollständige endliche Aufzählung. Der Vergleich der zwei Programme ersetzt nicht diese geometrische Grundlage.

**BEWIESEN, zweite globale Zählregel.** Bei q>12 existiert eine mit vier Quadraten belegte Wand. Nach §3 sind darunter mindestens zwei niedrig geneigte Quadrate. Sie sind zwei verschiedene Rahmenquadrate, auch wenn sie Ecken belegen. Daher ist die Zahl hoher Rahmenquadrate höchstens f−2. Zusammen mit §11 gilt also hC+hS≤f−2 und 2hC+hS≤min(q,12,24−q).

Direkter LP-Pilot `angular_capacity_lp.py`, für alle fünf Eltern gestartet: Für jede der beiden Regeln α·n≤b wird ein nichtnegativer Multiplikator λ eingeführt. Ein Elternklassenminimum lautet min über die niedrige/hohe Teilklasse von Γ_band(w)+λ·α_band. Die Gesamtkappe ist M(w)+λ·b. **Gültigkeit:** Für jede tatsächliche Packung summieren sich die neuen Winkel-Ladungen zu höchstens λ·b, während jedes Quadrat mindestens das angegebene Elternminimum trägt. Ein strenger Überschuss ist daher ein gültiger Ausschluss; eine numerische Suchlösung müsste anschließend mit rationalen λ und exakten Bandminima geprüft werden.

Im bisherigen Float-Suchverlauf bleiben beide Multiplikatoren bei allen fünf Eltern null; die positive Eltern-Lücke besteht fort. Abschließende Minima und CPU stehen in §17.2. Diese LP-Auswertung ist **NUMERISCH**, kein neuer exakter Elternabschluss.

## 14. Gewöhnliche Profilpfade und Prüfung

Die fünf Saatprofile haben jetzt jeweils einen gewöhnlichen t-Teilbaum in `data/partial_*hard_I0.json`. Jede Teilung ist exakt `[i,"t",cut]`, und sämtliche Zählgeschwister werden ausdrücklich angelegt. Ein Geschwister ohne Ausschluss bleibt `pending`.

`tools/profile_replay.py` verwendet `tbnb_certify.replay(partial=True)`, bindet die rekonstruierten Blattboxen und Kettenenden rational an das Zertifikat, prüft Zertifikat-/JS-Eingabehashes und gleicht die Python-/JS-Minima und Überschüsse ab.

| Profil | Python | JS / Minimaabgleich | Replay / Klassenbindung | exakter Überschuss (Einheiten 10⁻⁹) | offene Geschwisterfront |
|---|---|---|---|---:|---:|
| A0hard, f10_c3 r.2.4.3 | PASS | PASS / identisch | PASS_PARTIAL | 140 849 607 | 20 |
| A1hard, f10_c3 r.1.5 | PASS | PASS / identisch | PASS_PARTIAL | 367 947 737 | 30 |
| A2hard, f9_c4 r.0.5.3.1 | PASS | PASS / identisch | PASS_PARTIAL | 225 578 971 | 36 |
| A3hard, f10_c3 r.0.5 | PASS | PASS / identisch | PASS_PARTIAL | 163 781 314 | 22 |
| A4hard, f10_c2 r.4.4.3 | PASS | PASS / identisch | PASS_PARTIAL | 285 513 741 | 25 |

**VERIFIZIERT-EXAKT:** je ein Profilblatt plus gültiger gewöhnlicher Teilungspfad. **OFFEN:** alle fünf vollständigen Eltern. Kein neuer Blatttyp wird vom vorhandenen Replay stillschweigend als gültig angesehen. Diese Tabelle ist kein G2-Abschluss eines Testknotens.

## 15. Auswertung C: bestehender Fräs-Pilot und Lokalisierung

Quellenstand am 03.10.2026 01:56:09 CEST nach `date`, ausschließlich gelesen und in eigene Dateien kopiert. Der fremde Fräs-Pilot f10_c3 r.2.5.2 bleibt offen: 120 Nachkommen, 35 Splitknoten inklusive Pilot-Eltern, 12 LP-Ausschlüsse, 7 leere, 61 pending und 6 running. `running` ist ein gespeicherter Zustand und belegt nicht, dass der Prozess jetzt aktiv ist.

Eigene Diagnose `C_localization_probe.json`: Kein offenes Blatt in den fünf derzeitigen fremden Testteilbäumen erreicht das Lokalisierungs-Gate des vorhandenen `burns_leaf.py` (acht besetzte Klassen mit Boxbreite≤0,12 und Winkelbreite≤8°).

| Testknoten | offene Blattfront im gelesenen Quellbaum | lokalisierte Klassen je Blatt | für vorhandenes SEMI/g10-Gate geeignet |
|---|---:|---:|---:|
| f10_c3 r.2.4.3 | 34 | 0 | 0 |
| f10_c3 r.1.5 | 19 | 0 | 0 |
| f9_c4 r.0.5.3.1 | 6 | 0 | 0 |
| f10_c3 r.0.5 | 37 | 0 | 0 |
| f10_c2 r.4.4.3 | 34 | 0 | 0 |

**Urteil:** Der vorhandene lokale Erzeuger ist auf dieser Front derzeit nicht unmittelbar einsetzbar. Das Gate ist eine technische Auswahlbedingung, kein Unmöglichkeitssatz über andere geometrische Methoden. Es wurde kein SEMI-Burns-Zeuge mit falschen Hypothesen übertragen und kein eigener geometrischer Ausschluss behauptet. C wurde hinsichtlich des vorhandenen Fräsbaums und seiner konkreten Anwendungsvoraussetzungen ausgewertet; ein neuer lokaler Starrheitsbeweis um den Burns-Schatten bleibt **OFFEN**. Die bekannten Beispiele oberhalb T liefern ihn nicht.

## 16. Exakte Mehrprofil-Teilliste – Definition und Beweis

**BEWIESEN.** Der neue Typ `partial_multi_profile_cover_v1` besteht aus Elternklassen, einer gaplosen Bandpartition je Elternklasse, einem gewöhnlichen exakt geprüften Ladungszertifikat, dessen vollständigen Klassenminima Γ_j und Budget M, sowie einer Liste von Zählindizes. Für jede Elternklasse wird n in die Anzahl ihrer Bänder komponiert; die Reihenfolge ist lexikographisch mit aufsteigender erster Koordinate, die letzte Elterngruppe läuft am schnellsten. Ein Index steht damit eindeutig für einen nichtnegativen ganzzahligen Vektor, dessen Gruppensummen genau die Elternzahlen sind.

Die Liste enthält genau diejenigen Indizes, für die **Σ n_j Γ_j > M** gilt. Für jeden solchen Vektor führt eine endliche Kette gewöhnlicher t-Teilungen zu den betreffenden Klassen. Jedes Quadrat trägt mindestens sein Bandminimum; die gesamte Ladung einer Packung ist höchstens M. Der strenge Überschuss schließt das betreffende Profil daher aus. Außerhalb der Liste wird kein Ausschluss behauptet. Ein Elternabschluss folgt erst, wenn die Liste alle zulässigen Vektoren enthält oder die übrigen anderweitig exakt ausgeschlossen sind.

**Prüfpfad:** `pool_leaf_package.py` kontrolliert die vollständigen Bandketten, Klassenboxen, Gruppensummen und Zertifikathashes und enumeriert mit int64 (vorher geprüft: 17M<2⁶³). `verify_pool_leaf.js` benutzt unabhängig BigInt, rekonstruiert jede Komposition, prüft die gesamte Liste sowie die Bindung an den Quell-Snapshot, die Python-/JS-Minima und die Zertifikat-/Eingabehashes. Die alte Baum-Replay-Funktion wird nicht zur Prüfung eines unbekannten Pool-Blatts missbraucht. Der Saatprofilpfad desselben Gewichts wird zusätzlich durch gewöhnliches `tbnb_certify.replay` geprüft.

Erstes Paket: `data/f10_c3_AP0_robust_multi_profile.json`, Eltern f10_c3 r.2.4.3, vier Bänder für Nicht-Eckklassen, **breite ungeteilte Eckklasse**. Von 235 200 Profilen sind **687 VERIFIZIERT-EXAKT ausgeschlossen**, 234 513 bleiben offen. Der kleinste strenge Überschuss der Liste beträgt 225 392 Gewichtseinheiten bei Skala 10⁹. Status `PASS_BIGINT_PARTIAL_MULTI_PROFILE_COVER`; `full_node_closed=false`.

Die acht Negativkontrollen (`data/pool_negative_controls.json`) verwerfen fehlende Zählvektoren, unberechtigte Ausschlüsse, geänderte Minima, verschobene Bandgrenzen, falsche Hashes, falschen Elternabschluss und zwei Formen falscher Elternzahlen, darunter eine mit weiterhin insgesamt 17 Quadraten. Bei jedem JS-Start wird zusätzlich die strenge Bedingung an Überschuss 0 kontrolliert.

**Lean-Empfehlung:** Die Mehrprofil-Teilliste braucht einen endlichen Kompositions-/Indexsatz und den vorhandenen Ladungs-Widerspruch; keine neue geometrische Axiomatik. Diese Einschätzung betrifft die Form des Nachweises, nicht eine bereits erfolgte Lean-Implementierung. G2 für einen vollständigen Testknoten bleibt OFFEN.

## 17. Abgeschlossene Folgepiloten – NUMERISCH

### 17.1 Nachbarschaftsradius zwei

| Testknoten | verlangte Profile | alle durch ein Gewicht zu? | schlechtester echter Überschuss | globale Vierband-Poolabdeckung | CPU LP / Poolnachbewertung |
|---|---:|---|---:|---:|---:|
| f10_c3 r.2.4.3 | 85 | ja, konvergiert | +0,143908 | 28 239 / 4 704 000 (0,600 %) | 1 207,440 / 77,088 s |
| f9_c4 r.0.5.3.1 | 85 | nein, Budget | −0,131931 | 1 691 / 5 488 000 (0,0308 %) | 1 241,167 / 83,179 s |
| f10_c3 r.0.5 | 55 | ja, Budget mit gültigem Float-Gewicht | +0,092947 | 7 820 / 1 344 000 (0,582 %) | 1 212,805 / 54,186 s |

Die erste Poolzeile enthält zusätzlich das Radius-eins-Gewicht; die Familie-1-Zeile ebenfalls. Es ist keine Summation über überlappende Ausschlüsse. Ganze Elternknoten sind in allen drei Fällen OFFEN. Radius drei, Radius vier und der warm gestartete Familie-1-Lauf sind abgeschlossen; Ergebnisse in §20.

### 17.2 Direkte Winkel-Zähl-LP-Zeilen

| Testknoten | Lücke vorher M−need | danach C−ΣnΓ aus vollständigen Float-Minima | Multiplikatoren | Status | CPU |
|---|---:|---:|---|---|---:|
| f10_c3 r.2.4.3 | +0,183621 | +0,183787 | 0 / 0 | konvergiert, offen | 638,526 s |
| f10_c3 r.1.5 | +0,125550 | +0,135230 | 0 / 0 | Budget, offen | 1 874,429 s |
| f9_c4 r.0.5.3.1 | +0,109732 | +0,109771 | 0 / 0 | konvergiert, offen | 1 392,203 s |
| f10_c3 r.0.5 | +0,124795 | +0,124900 | 0 / 0 | konvergiert, offen | 589,971 s |
| f10_c2 r.4.4.3 | +0,102877 | +0,103259 | 0 / 0 | konvergiert, offen | 723,397 s |

Die Nachher-Spalte ist der Ladungsdefizit in der verwendeten Normierung, nicht ein behaupteter LP-Optimalwert des Budget-Laufs. Unterschiede der Bandketten-Anker und konservativer Vollminima erklären kleine Abweichungen von den vorherigen LP-Werten. Es gibt keinen messbaren Ausschlussgewinn durch diese beiden Zählzeilen. Alle fünf Eltern bleiben offen; **B erreicht G1 nicht**.

### 17.3 Wiederverwendung von Zeilen und Basis

Der erste gemeinsame LP-Test erreichte bei Burns und Familie 1 nach 642,524 bzw. 617,468 CPU-s nur sein Profilbudget. Die letzten echten relativen Überschüsse waren −0,007160 bzw. −0,011884. Am dritten Knoten schlossen drei Profile, ein viertes blieb nach 631,120 CPU-s offen.

Gegenkontrolle der beiden ersten konkreten Profile mit frischen gewöhnlichen LPs: Burns schließt nach 512,4 CPU-s (voller UB−need=−0,053378), Familie 1 nach 424,4 CPU-s (−0,034072). Das weist auf ein Effizienzproblem des ersten gemeinsamen LPs hin, nicht auf geometrisch unmögliche Ausschlüsse dieser Profile.

Verbesserter Effizienzpilot: Bei Profilzahl null wird Gamma=0 gesetzt und die Klasse während der Separation übersprungen. **Gültigkeit:** Nichtnegative Ladungen haben immer das gültige Minimum 0; der Nullbeitrag beeinflusst die Profil-Zielfunktion nicht. Suchmargen werden nur für besetzte Klassen verlangt. Für die spätere Poolüberdeckung werden alle unbesetzten Bandminima genau einmal zusätzlich ermittelt. Die drei verbesserten Läufe erreichten ebenfalls nur einzelne Profile: Burns erster Schritt zu, zweiter bei Budget offen (624 CPU-s, relative Marge −0,001732); Familie 1 erster Schritt bei Budget offen (632,94 CPU-s, −0,006020); r.0.5 erster Schritt zu, nächster bei Budget offen (614,09 CPU-s, −0,006897). Keine ausreichende Effizienzsteigerung und kein Elternabschluss.

Korrektur der adaptiven Statussteuerung: Ein gewöhnliches LP kann vor seiner vorgesehenen Robustheitsnacharbeit das Budget erreichen, obwohl sein abschließender vollständiger Minimatest bereits ausschließt. Genau das trat bei A2mip6 auf (relativer echter Überschuss +0,000135435). Die adaptive Suche entscheidet nun ausschließlich nach diesem Vollminima-Kriterium; `budget` allein wird nicht als offenes Profil gezählt. Bisherige Dateien bleiben nachvollziehbar erhalten, die fortgesetzten Berichte enthalten das zusätzliche Feld `full_minimum_margin`.

## 18. Betriebsprotokoll und verbleibender Auftrag

Alle Forschungs- und Zertifikatsdateien liegen im eigenen lokalen `superhart/` bzw. Remote `/root/superhart`. Der eigene Monitor erfasst registrierte PIDs samt Kindern, CPU nach Pilot und die harte Wanduhrgrenze. Die Zuordnung wurde um Winkel-LPs, Nachbarschafts- und Effizienzpiloten ergänzt. Frühe abgeschlossene Diagnosen und kurze direkte Prüfprozesse werden zusätzlich anhand ihrer Protokolle gebucht.

Ein Hintergrund-Shellaufruf legte kurzzeitig ausschließlich die eigene Registrierungszeile `738231 gather_exact` in `/root/own_pids.txt` an. Die Datei bestand nur aus dieser Zeile, wurde entfernt, und beide eigenen Prozesse wurden korrekt unter `/root/superhart/own_pids.txt` registriert. Es wurden dadurch keine fremden Inhalte verändert. Dies war eine korrigierte Abweichung von der isolierten Ablage.

**Aktueller Gesamtstand:** 0/5 Testeltern vollständig geschlossen; G1 nicht erreicht, G2 für ganze Testknoten nicht erreicht, G3 noch nicht zulässig. Exakte einzelne Profilblätter, exakt geprüfte Mehrprofil-Teillisten und bewiesene/geprüfte geometrische Zählregeln liegen vor. Die Forschung ist beendet; eine Hochrechnung oder Skalierung auf die 14 Wurzeln wird nicht durch bloße Teilprofil-Erfolge ersetzt.

## 19. Kompakte Stützfunktion für Nachbarschaftsgewichte

**BEWIESEN, endliche Optimierungsidentität.** Ein Nachbar eines Saatzählvektors liegt in Radius r, wenn er durch höchstens r Verschiebungen einzelner Quadrate in ein anderes Band derselben Elternklasse erreichbar ist. Die minimale Verschiebungszahl ist Σ_i max(saat_i−nachbar_i,0); Gruppensummen bleiben unverändert.

Sei für jeden Saatquadratsplatz u in Band i der Verlust δ_u=G_i−min_{j in derselben Elterngruppe}G_j≥0. Nach höchstens r Verschiebungen kann die Gesamtsumme höchstens um die Summe der r größten positiven δ_u sinken. Diese Schranke wird erreicht: Man verschiebt genau die ausgewählten Plätze in ein Band mit dem kleinsten G. Ein Platz mit positivem δ liegt nicht bereits in einem solchen Minimalband; deshalb heben sich dabei keine Entnahmen und Zugänge auf. Der resultierende ganzzahlige Zählvektor liegt tatsächlich im Radius r.

Für jede nichtnegative Schwelle τ gilt Σ_der_r_größten δ≤rτ+Σ_u max(δ_u−τ,0). Wählt man τ zwischen dem r-ten und dem nächstgrößeren Wert, wird Gleichheit erreicht; für r=0 bzw. r≥Anzahl der Plätze verwendet man die Randfälle τ=maxδ bzw. τ=0. Folglich ist der schlimmste Verlust genau

`min_{tau>=0} [r*tau + sum_i saat_i*max(G_i-min_j G_j-tau,0)]`.

Das LP verwendet je besetztem Saatband i eine Variable h_i≥0 mit `tau+h_i>=G_i−G_j` für jedes Zielband j derselben Gruppe. Es verlangt `eta<=sum_i saat_i*G_i−M−r*tau−sum_i saat_i*h_i` und maximiert eta. Damit ersetzt eine kompakte lineare Form die vielen dicht besetzten Nachbarprofil-Zeilen. Der Satz gilt sowohl für Saatprofile mit nur einem besetzten Band je Klasse als auch für gemischte Saatprofile.

`check_support_formula.py` vergleicht die Identität in **640 exakt ganzzahlig enumerierten Fällen**, einschließlich gemischter Saatprofile und negativer Such-G-Werte: `PASS_EXHAUSTIVE_INTEGER_SUPPORT_FORMULA`. Der Beweis oben, nicht die Fallzahl, begründet die allgemeine Gültigkeit.

Diese Änderung dient der Suche und fügt dem geometrischen Beweis kein Axiom hinzu. Jedes ausgegebene Gewicht wird weiterhin durch vollständige reale Float-Klassenminima auf sämtlichen verlangten Nachbarprofilen kontrolliert; exakte Überdeckungen verwenden anschließend ausschließlich die integeren Γ und M der vorhandenen Geometrieprüfer.

Eine Mehrquellen-rsync-Kopie legte während der abschließenden Übergabe eigene Dateien vorübergehend zusätzlich im Wurzelordner `/root/superhart/` ab. Die Daten wurden anschließend in die richtigen Unterordner gespiegelt. 573 identische eigene Duplikate wurden nach Hashvergleich mit ihren erhaltenen Kopien entfernt (`data/delivery_duplicate_cleanup.json`). Es wurden keine fremden Pfade verändert; die endgültigen Manifeste werden nach dieser Korrektur geprüft.


Die HiGHS-Umgebungsvariablen allein verhinderten einen internen Threadpool nicht. Dies wurde bei den letzten LPs festgestellt. Die eigenen kopierten HiGHS-Module setzen jetzt zusätzlich `threads=1`; noch laufende eigene LP-Arbeiter wurden explizit je Prozess auf einen CPU-Kern begrenzt (`data/thread_caps.json`). Die Prozess-CPU-Messung enthält alle Threads. Für die früheren Läufe wird keine wörtliche Ein-Thread-Ausführung behauptet. Fremde Module und Prozesse wurden nicht angepasst.

## 20. Abgeschlossene weitere A-Varianten – NUMERISCH

Ein Nachbarschaftsüberschuss ist `ΣnΓ−M` aus vollständigen Float-Minima: positiv schließt jedes verlangte Profil, negativ lässt mindestens eines offen. Budget bedeutet hier keinen bewiesenen LP-Optimalwert.

| Test | Variante | Nachbarn | Saatüberschuss | schlechtester Nachbar | CPU s | Status |
|---|---|---:|---:|---:|---:|---|
| 0 | radius3 | 385 | +0.309412707 | +0.046991073 | 540.596 | converged |
| 3 | radius3 | 210 | +0.348132840 | +0.097348404 | 1289.883 | converged |
| 0 | support4 | 1360 | +0.252646539 | -0.032162800 | 674.571 | converged |
| 3 | support4 | 630 | +0.278215318 | +0.024456573 | 1649.814 | converged |
| 2 | support2 | 85 | +0.199245175 | +0.009749760 | 1810.030 | budget |
| 2 | radius2warm | 85 | +0.266495538 | +0.073378079 | 2567.788 | converged |
| 0 | centroid | 1986 | +0.000087044 | -0.000168963 | 910.505 | budget |
| 1 | centroid | 71 | -0.155935405 | -0.223574084 | 931.874 | budget |
| 2 | centroid | 1731 | -0.048869184 | -0.164680605 | 915.028 | budget |
| 3 | centroid | 1641 | -0.071622953 | -0.269114939 | 886.605 | budget |
| 4 | centroid | 76 | +0.067331320 | +0.010622451 | 1085.442 | budget |
| 0 | uniform8 | 71 | +0.064391983 | +0.001023277 | 868.325 | budget |
| 2 | uniform8 | 66 | -0.070192699 | -0.169043923 | 912.241 | budget |
| 3 | uniform8 | 66 | -0.076093718 | -0.137995817 | 891.713 | budget |

Die Pilotnummern 0–4 folgen der Reihenfolge der fünf Testknoten. `support4` und `support2` nutzen die bewiesene kompakte Stützfunktion; `radius2warm` dieselbe Radius-zwei-Zielmenge mit geerbten gültigen Platzierungszeilen. `centroid` verteilt die Zählung möglichst gleichmäßig auf sechs Nicht-Eck-Bänder (Radius zwei bei 0/2/3, Radius eins bei 1/4). `uniform8` benutzt die Kettenpartition `[0,419,843,1275,1720,2183,2486]` mit ungefähr 8°-Bändern, Radius eins. Die Ecken bleiben in diesen Varianten breit.

Keiner dieser Piloten schließt einen vollständigen Testelternknoten. Größere Nachbarschaftslisten sind kein Beleg für entsprechend große globale Überdeckung.

## 21. Endbilanz der vollständigen numerischen Poolzählungen

Gemeinsame Partition aller abgeschlossenen Gewichte je Test: Nicht-Eck-Bänder `[0,620,1057,1495,1949,2243,2486]`, Ecke ungeteilt. Bei Gewichten mit anderer Partition wurden die tatsächlichen Klassenminima für diese gemeinsame Partition neu berechnet; es wurden keine Minima unzulässig übertragen. Alle Zählvektoren wurden enumeriert. Sicherheitsbedingung: `max_w(ΣnΓ(w)/M(w)−1)>10⁻⁵`. Das bleibt NUMERISCH. Die bislang getrennten B-Leertests sind in diesen A-Zahlen nicht als Ausschlüsse eingerechnet.

| Testknoten | Ausgangslücke M−need | A-Pool: ausgeschlossen / alle | Anteil | Rest | schlechteste relative Poolmarge | vollständig zu? | adaptive Profil-LPs / Poolgewichte | beobachtete CPU h |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| f10_c3 r.2.4.3 | +0.183621 | 725,706 / 19,559,232 | 3.71030 % | 18,833,526 | -0.000250238 | nein | 15 / 27 | 4.318 |
| f10_c3 r.1.5 | +0.125550 | 18,860 / 14,669,424 | 0.12857 % | 14,650,564 | -0.001341491 | nein | 8 / 12 | 1.677 |
| f9_c4 r.0.5.3.1 | +0.109732 | 66,225 / 10,668,672 | 0.62074 % | 10,602,447 | -0.001452374 | nein | 11 / 22 | 6.324 |
| f10_c3 r.0.5 | +0.124795 | 101,369 / 4,191,264 | 2.41858 % | 4,089,895 | -0.008901891 | nein | 12 / 26 | 5.111 |
| f10_c2 r.4.4.3 | +0.102877 | 9,870,395 / 117,355,392 | 8.41069 % | 107,484,997 | -0.001339902 | nein | 22 / 26 | 2.569 |

Die Poolmarge ist relativ zum Budget des jeweiligen Gewichts und deshalb nicht unmittelbar von der absoluten Ausgangslücke abzuziehen. Nach A gibt es keinen einzigen gemeinsamen Wert M−need für den ganzen Elternknoten. Jeder `final_census_*_final.json` enthält einen konkreten ungedeckten Zählvektor mit allen Einzelgewichtsmargen rekonstruierbar. Das belegt den Rest des gefundenen Pools, nicht die geometrische Realisierbarkeit des Vektors oder die Unmöglichkeit anderer Gewichte.

Beobachtete eigene Prozess-CPU einschließlich Prüfungen: **21.379 CPU-h**, davon **1.381 CPU-h** nicht nach Test zugeordnet. Die frühen fünf Saat-LPs sind separat mit insgesamt 0,254 CPU-h protokolliert; sehr kurze direkte Diagnosen und Prozessenden können der 5-s-Abtastung entgehen. Diese Zahlen werden nicht als exakte Gesamt-CPU oder nachträglich bewiesene Obergrenze ausgegeben. Die beobachteten Einzelaufwände liegen weit unter 20 CPU-h; das geforderte Abschlusskriterium fehlt trotzdem. Der letzte unvollendete eigene adaptive LP wurde vor der Übergabe angehalten und liefert keinen übernommenen Ausschluss.

**G1: NICHT ERREICHT, 0/5. G2: NICHT ERREICHT für ganze Testknoten. G3: keine belastbare Hochrechnung für vollständige Wurzeln.** Aus Restgrößen und Teilgewinnen lässt sich weder eine endliche Abschlusszeit noch <40 CPU-h je Wurzel ableiten. Es wurde keine Skalierung auf die 14 Wurzeln begonnen. Die freigegebenen 300 CPU-h wurden nicht ausgeschöpft; das Wanduhrfenster begrenzt die Fortsetzung.

## 22. Exakte Teilergebnisse und Übergabe

**VERIFIZIERT-EXAKT:** 16 eigene Profilgewichte mit Python PASS, unabhängigem JS PASS, identischen ganzzahligen Klassenminima und gewöhnlichem t-Replay samt Zertifikatsbindung. Davon besitzen 11 eine vollständig enumerierte, mit BigInt geprüfte Mehrprofil-Teilliste. Alle enthalten `full_node_closed=false`.

| Gewicht | Saatüberschuss (Skala 10⁹) | exakte Mehrprofil-Liste / Grundmenge | Rest | Python / JS / Replay |
|---|---:|---:|---:|---|
| f10_c2_A4hard_I0 | 285,513,741 | nur Saatprofilpfad | 25 offene Geschwister | PASS / PASS / PASS_PARTIAL |
| f10_c3_A0hard_I0 | 140,849,607 | nur Saatprofilpfad | 20 offene Geschwister | PASS / PASS / PASS_PARTIAL |
| f10_c3_A1hard_I0 | 367,947,737 | nur Saatprofilpfad | 30 offene Geschwister | PASS / PASS / PASS_PARTIAL |
| f10_c3_A3hard_I0 | 163,781,314 | nur Saatprofilpfad | 22 offene Geschwister | PASS / PASS / PASS_PARTIAL |
| f10_c3_AP0_radius2 | 359,083,092 | 1,244 / 235,200 | 233956 | PASS / PASS / PASS_PARTIAL |
| f10_c3_AP0_radius3 | 309,412,153 | 1,262 / 235,200 | 233938 | PASS / PASS / PASS_PARTIAL |
| f10_c3_AP0_robust | 434,630,167 | 687 / 235,200 | 234513 | PASS / PASS / PASS_PARTIAL |
| f10_c3_AP0_support4 | 252,645,919 | 1,094 / 235,200 | 234106 | PASS / PASS / PASS_PARTIAL |
| f10_c3_AP3_radius2 | 313,049,138 | 392 / 67,200 | 66808 | PASS / PASS / PASS_PARTIAL |
| f10_c3_AP3_radius3 | 348,132,383 | 1,310 / 67,200 | 65890 | PASS / PASS / PASS_PARTIAL |
| f10_c3_AP3_support4 | 278,214,844 | 1,230 / 67,200 | 65970 | PASS / PASS / PASS_PARTIAL |
| f9_c4_A2hard_I0 | 225,578,971 | nur Saatprofilpfad | 36 offene Geschwister | PASS / PASS / PASS_PARTIAL |
| f9_c4_AP2_radius2 | 60,118,275 | 7 / 156,800 | 156793 | PASS / PASS / PASS_PARTIAL |
| f9_c4_AP2_radius2warm | 266,495,078 | 667 / 156,800 | 156133 | PASS / PASS / PASS_PARTIAL |
| f9_c4_AP2_robust | 104,500,411 | 38 / 156,800 | 156762 | PASS / PASS / PASS_PARTIAL |
| f9_c4_AP2_support2 | 199,245,158 | 162 / 156,800 | 156638 | PASS / PASS / PASS_PARTIAL |

Die Listen überlappen. Ihre Ausschlusszahlen werden nicht addiert. Exakte Vierband-Listen und numerische Sechsband-Pools besitzen verschiedene Grundmengen. Keine exakte Teilliste ist ein vollständiges Mehrprofil-Blatt für einen Testknoten.

`HANDOVER.json` enthält alle Zertifikatpfade, SHA-256, Python-/JS-Protokolle, ordinary Teilbäume, Replay-Berichte, Poollisten und die fünf numerischen Restzeugen. `SHA256SUMS.txt` bindet die fertiggestellten Artefakte; `tools/final_handover.py` prüft zusätzlich ihre gegenseitigen Hash- und Minima-Bindungen. Die zugrundeliegende Geometrie wird durch die gespeicherten unabhängigen Prüfergebnisse belegt, nicht allein durch das Manifest. Quellenstände sind als eigene Kopien erhalten; fremde Originalbäume wurden nicht verändert.

Die Vereinigung kompatibler exakter Vierband-Listen wurde zusätzlich unabhängig in JS geprüft. `diagnostic_union_of_exact_partial_lists_v1` ist eine Diagnose, kein neuer geometrischer Blatttyp: Die endliche Vereinigung gültiger Ausschlussmengen ist gültig (§2.1), und jede Zuordnung auf einen Zählindex muss dieselben Eltern und Bandgrenzen benutzen. Der Prüfer kontrolliert Paket- und Prüfberichtshashes, identische Indexräume und die vollständige Mengenvereinigung.

| Testknoten | exakte Vereinigung / Grundmenge | Rest | Status |
|---|---:|---:|---|
| f10_c3 r.2.4.3 | 1,384 / 235,200 | 233,816 | PASS, partiell |
| f9_c4 r.0.5.3.1 | 667 / 156,800 | 156,133 | PASS, partiell |
| f10_c3 r.0.5 | 1,320 / 67,200 | 65,880 | PASS, partiell |

## 23. Empfehlung und offener Architekturwechsel

**Gemessene Empfehlung:** Die getestete Level-1-Poolstrategie A nicht auf alle 14 Wurzeln skalieren. Selbst gezieltes Integer-Pricing, gemeinsames Gewicht für Nachbarn und zentrale Saatprofile lassen sehr große Restmengen. Die bewiesenen B-Kapazitäten reichen weder als Leertest noch als LP-Zeile. Das ist ein negatives Ergebnis für diese konkreten Varianten, kein allgemeiner Unmöglichkeitssatz über A oder B.

**OFFEN:** C braucht zunächst einen bewiesenen Einschluss potentieller Packungen in hinreichend kleine Lage-/Neigungscharts oder eine deutlich stärkere lokale geometrische Konsistenz. Der gelesene Fräsbaum ist offen, und keines der fünf Quellfronten erfüllt das vorhandene Acht-Klassen-Lokalisierungsgate. Ein Beispiel bei L>T liefert keinen Starrheitsradius und keinen unteren Seitenlängenbeweis. Ein neuer geometrischer Ausschluss müsste das gesamte Fenster und sein Komplement überdecken, alle möglichen Kontakte bzw. Trennachsen erhalten und die Klassenhypothesen exakt binden. Level 2 / neue Paarladungen wurden in dieser Sitzung nicht implementiert.

**Zertifikat/Prüfer/Lean:** Die vorhandene Mehrprofil-Hülle ist implementiert und an mehreren exakten Teilpaketen geprüft. Für Lean genügt hierfür ein endlicher Kompositions-/Indexsatz plus der bestehende Ladungswiderspruch; der geometrische Kern ändert sich nicht. Für die neuen Wandzählungen sind der Sehnenbeweis und die endliche Wand-/Eckzuordnung zu formalisieren. Die elementaren Beweise und unabhängigen Python/JS-Zähltabellen liegen vor. Für einen neuen C-Einschlusssatz fehlen Hypothesen und Pilotmessungen; daher ist keine belastbare CPU-, Implementierungs- oder Lean-Aufwandsschätzung möglich. Erst ein solcher Pilot mit vollständigem Abschluss mindestens eines Burns-Schatten-Falls würde eine erneute G1- und anschließende G3-Bewertung tragen.

## 24. Analytisch geometrische Fortsetzung nach Abschalten der Server

Neuer Nutzerauftrag: lokal ohne Rückfragen bis zu einer bewiesenen Lösung weiterarbeiten. Die erste Endbilanz und ihre 422 Dateien sind unverändert unter `history/computational_20261003/` eingefroren. Der ausführliche neue Plan und die gesonderten Gültigkeitsargumente stehen in `ANALYTISCH.md`. Zuerst allgemeine rationale Trennachsen-/Farkas-Karten am Burns-Schatten, dann der gesonderte Nachweis der vollständigen Kern-/Komplementüberdeckung. Die Gesamtaufgabe bleibt **OFFEN**; bislang ist kein neuer ganzer Testknoten abgeschlossen.

## 25. Allgemeine lokale Quadratkarten: vollständiger exakter Pilot

**BEWIESEN:** Rationale Halbwinkelparametrisierung, vollständige acht gerichtete Trennachsenoptionen, positive Polynomialkombinationen mit rational eingeschlossenem Taylorrest und symmetrische Verkleinerungen. Der gesonderte Beweis und die genaue Zertifikatssemantik stehen in `GEOMETRIE_BEWEIS.md`. Alle Referenzwerte definieren lediglich wörtliche rationale Karten; ihre Packungseigenschaft wird nicht angenommen.

**VERIFIZIERT-EXAKT:** Alle fünf Karten mit Positionsradius 1/20 und Halbwinkelparameter-Radius 1/200 schließen. Ein eigenständiger Python-Replay und der unabhängige JS-Prüfer rekonstruieren Geometrie, alle verworfenen Optionen, Fallüberdeckung und jede rationale Abschlusskombination. Die Prüfberichte binden die Zertifikate mit SHA-256. Dateinamen: `data/poly_chart_<index>_p1_20_t1_200_n17.json`, dazu `_python_verify.json` und `_js_verify.json`.

| Index / Testknoten | Lücke des Klassenknotens vorher | geschlossene / offene Kartenblätter | Such-CPU s | ganzer Testknoten geschlossen? |
|---|---:|---:|---:|---|
| 0 / f10_c3 r.2.4.3 | +0,183621 | 2272 / 0 | 98,141 | nein |
| 1 / f10_c3 r.1.5 | +0,125550 | 5968 / 0 | 208,103 | nein |
| 2 / f9_c4 r.0.5.3.1 | +0,109732 | 4 / 0 | 13,492 | nein |
| 3 / f10_c3 r.0.5 | +0,124795 | 164 / 0 | 19,112 | nein |
| 4 / f10_c2 r.4.4.3 | +0,102877 | 20 / 0 | 13,135 | nein |

Eine Kartenkombination hat keinen mit dem Ladungs-LP vergleichbaren Wert M−need. Die letzte Spalte ist ausdrücklich keine G1-Closure. Die Klassenknoten lassen weitere Winkel, Orte und Bildzuordnungen zu.

**BEWIESEN, §3a des Geometriebeweises:** Eine gemeinsame affine Zeile für mehrere Optionen entsteht, indem derselbe lineare Zielausdruck in jeder erhaltenen Option mit eigenen positiven Multiplikatoren nach oben beschränkt wird; das Maximum dieser Grenzen gilt für ihre Vereinigung. Die Prüfer bestätigen alle Optionen. Das ist keine ausgesuchte Referenztrennachse.

Diese gemeinsamen Zeilen reduzieren die beiden Schatten-Karten auf jeweils eine Abschlusskombination. Sie tragen bereits auf acht Quadraten, Beschriftung `[0,1,3,5,6,7,14,15]`, mit vollständig freien übrigen Quadraten. `data/poly_chart_{0,1}_p1_20_t1_200_n8_union.json`: Python und JS PASS, **VERIFIZIERT-EXAKT**, Such-CPU 3,105 bzw. 2,905 s. Index 0 schließt auch mit Positionsradius 1/10 und gleichem Winkelradius: 13 Blätter, 3,423 s, Python und JS PASS. Ein gleichzeitiger Winkelradius 1/100 bleibt offen (24 geschlossen, 46 offen); dieser größere Ausschluss wird nicht behauptet.

Die Fünfquadrat-Kerne sind ebenfalls **VERIFIZIERT-EXAKT**: Index 2 mit `[0,1,5,6,14]`, vier Blättern; Index 3 mit `[4,5,7,9,13]`, acht Blättern; Index 4 mit `[0,4,5,6,9]`, vier Blättern. Such-CPU jeweils etwa 1,1 s. Index 3 schließt zusätzlich bei Positionsradius 1/10 und Winkelradius 1/100 (12 Blätter, Python/JS PASS). Bei Index 2 schließen die verdoppelten Radien nicht; bei Index 3 bleiben Positionsradius 1/5 und Winkelradius 1/50 offen.

`data/poly_negative_controls.json` dokumentiert elf erwartete Prüferreaktionen: fehlende Kinder/Optionen, negative oder falsche Multiplikatoren, veränderte Radien, falsche Zielseite und eine unzulässige Behauptung über den ganzen Testknoten werden verworfen. Eine Karte mit einer tatsächlich gültigen Einquadratpackung wird als offen angenommen; ihr gefälschter Ausschluss wird verworfen.

**G1/G2 für ganze Testknoten: weiterhin 0/5. G3: keine belastbare Hochrechnung für ganze Wurzeln.** Der lokale Prüf- und Zertifikatskern ist implementiert. Für Lean sind die in `GEOMETRIE_BEWEIS.md` getrennten Geometrie-, Taylor-, positiven Kombinations- und endlichen Überdeckungssätze erforderlich; der Einschlusssatz ist ein zusätzliches geometrisches Problem und fehlt noch.

## 26. Globaler Eckabstand und neigungsbewusste Eckflügelzählung

**BEWIESEN:** `ECKENABSTAND_BEWEIS.md` beweist ohne Referenz ein neigungsabhängiges Wandabstandslemma neben einer besetzten Ecke. Aus Inkreisdistanz, stärkerer Trennachsen-Zentrumsdistanz und der Subadditivität von ω−1 folgt

`R(θ)=1/2+sqrt(((1+ω(θ))/2)²−9/100)`.

Der einfache rationale Abstand 1453/1000 folgt bereits durch Quadrieren. Vier Eckquadrate besetzen alle vier Ecken; dann darf die gesamte Mid-Klasse notwendig verengt werden. Bei c Ecken und h Hug-Quadraten gilt ferner: höchstens `2(4−c)−h` Mid-Quadrate dürfen in den verbleibenden Eckflügeln liegen. Jeder Flügel hat nach einem strengen Diagonaltest Kapazität 1.

**VERIFIZIERT-EXAKT:** Direkte Trennachsen- und Bernsteinprüfungen verschärfen das analytische Abstandslemma. Acht rationale Winkelüberdeckungen besitzen zusammen 107 geschlossene Blätter, kein offenes Blatt. Beide unabhängigen Replays bestätigen alle vier Vorzeichenquadranten. Sie benötigen keine LP-Multiplikatoren. `data/corner_band_table.json` bindet die einzelnen Zahlen und Berichte.

| Halbwinkelbetrag | garantierter ausgeschlossener Abstand bis einschließlich | Blätter |
|---|---:|---:|
| gesamtes Band [0,20711/50000] | 1,499 | 50 |
| [1/20,1/10] | 1,522 | 18 |
| [1/10,3/20] | 1,550 | 11 |
| [3/20,1/5] | 1,584 | 6 |
| [1/5,1/4] | 1,624 | 6 |
| [1/4,3/10] | 1,673 | 8 |
| [3/10,7/20] | 1,692 | 4 |
| [7/20,20711/50000] | 1,702 | 4 |

Alle Radien sind kleiner als 1,71. Der vergrößerte Flügel `[D,1,71]×[1/2,D]` hat quadrierte Diagonale 9181/10000<1; die gleiche Flügelzählung gilt deshalb auch für diese Tabelle. Fünf gezielte JS-Negativkontrollen verwerfen falsche Radien, Konstanten, Blattgrenzen und unvollständige Quadranten/Teilungen. Ein zu optimistischer Kandidat 1,676 im Band ab 1/4 wurde **nicht** übernommen: Die rationale Zweiquadratstellung in `data/corner_band_5_rejected_radius_witness.json` widerlegt ihn. Der korrekte Radius 1,673 ist vollständig geprüft.

**NUMERISCHER Pilot, Index 2:** Die Verengung mit 1453/1000 und erneute LP-Optimierung bringt keinen messbaren Gewinn: vorher +0,109731593306, nachher +0,109731593306; 47 Iterationen, 432,1 Prozess-CPU-s. Ein erster längerer Warmstart wurde an seiner eigenen expliziten PID beendet und liefert kein übernommenes Ergebnis. Prüfbarer Zustand des abgeschlossenen zweiten Versuchs: `state/f9_c4_corner_tight_2_support_I0.pkl`, Bericht `logs/corner_tight_2_support.log`.

Auch die stärkere Winkelabstandstabelle erhöht beim bestehenden Gewicht die Mid-Minimalladung nicht (Γ≈1, Abweichung <10⁻¹¹); die Lücke bleibt +0,109732. Die Suche nach zwei günstig geladenen Wandquadraten in den neuen Zentraldomänen findet weiterhin ein Paar mit Kernladungssumme 2,000000000002. Das ist eine endliche numerische Kandidatensuche, kein bewiesenes Paarminimum, und liefert keinen Ansatz für einen positiven Ladungsgewinn.

Die durch die Flügelzählung vollständigen Zentral-/Randzählfälle umfassen für die fünf Piloten nur 3, 3, 1, 6 bzw. 6 Kinder. Die Auswertung mit dem jeweiligen bestehenden Gewicht ist vollständig beendet: Kein Kind schließt; die zentralen und beiden Randminima bleiben jeweils Γ≈1. Dies ist eine Gewichtsprüfung, keine Neuoptimierung aller Kinder.

| Testknoten | alte Lücke | Lücke mit bestehendem Gewicht nach Winkelabstand | Zählfälle | Auswertungs-CPU s | ganzer Knoten geschlossen? |
|---|---:|---:|---:|---:|---|
| f10_c3 r.2.4.3 | +0,183621 | +0,183621 | 3 | 18,108 | nein |
| f10_c3 r.1.5 | +0,125550 | +0,125550 | 3 | 28,940 | nein |
| f9_c4 r.0.5.3.1 | +0,109732 | +0,109732 | 1 | 13,959 | nein |
| f10_c3 r.0.5 | +0,124795 | +0,124795 | 6 | 17,795 | nein |
| f10_c2 r.4.4.3 | +0,102877 | +0,102877 | 6 | 21,033 | nein |

Dateien `data/corner_angle_eval_{0,1,3,4}_edges.json` und `data/corner_angle_eval_2.json`. Der letzte Bericht verwendet die einzige zulässige Zentraldomäne. Bloße Einsparung von Zählfällen oder ein gültiges neues Lemma ist kein Gate-Erfolg. Als gesonderter begrenzter Pilot folgt die Neuoptimierung der stärksten winkelabhängigen Domäne für Index 2.

## 27. Breite physische Slots und gemeinsames Paarmuster

**NUMERISCH:** Bei festgehaltenen Referenzwinkeln und ausdrücklich angenommenen gerichteten Paarmustern bleiben die 17-Quadrat-Modelle auch ohne enge Positionsfenster über T. Die Modelle verwenden physische Rahmen-/Ringplätze; die Ergebnisse sind bedingte Musterdiagnosen. Die numerischen Seitenminima für Indizes 0, 2, 3, 4 sind 4,701159, 4,751684, 4,748895 und 4,768905. Das beweist keine Winkel- oder Bildzuordnung eines allgemeinen Klassenprofils.

Die vollständig geometrisch erzeugten Slotkarten mit freien Paaroptionen und schmalen Winkelbändern wurden begrenzt ausgerollt. Indizes 0 und 2 mit bewiesenem Sortieren austauschbarer Plätze schließen 3336 bzw. 3279 Fallblätter; 45 bzw. 46 Budgetblätter bleiben offen. Such-CPU 366,1 bzw. 375,0 s. Es gibt in diesen Läufen keine fertig ausgewerteten offenen Endwörter, aber viele noch nicht abgearbeitete Fortsetzungen. Das ist **OFFEN**, nicht ein Abschluss und nicht eine Hochrechnung.

Ein versuchsweiser Pool benutzt nur jene gewählten Paaroptionen, deren Farkas-Zeilen tatsächlich einen positiven Multiplikator tragen. Der gefundene Pool deckt nicht alle Optionswörter. Er ist als Diagnose gespeichert und wird nicht als geprüftes Ausschlussblatt eingesetzt. Seine frühen großen Ausrollungsdateien wurden durch kompakte Diagnosen ersetzt; Ergebniszahlen der ersten begrenzten Ausrollungen bleiben in den Logs erhalten.

Gemeinsame Wand-/Ordnungshypothesen werden nun auch bei Optionsverwerfungen und gemeinsamen Zeilen benutzt; der azyklische Gültigkeitsbeweis steht in `GEOMETRIE_BEWEIS.md` §4. Die beiden begrenzten neuen Ausrollungen ergeben weiterhin keinen ganzen Ausschluss: Index 0 hat 9253 geschlossene und 35 Budgetblätter, Index 2 hat 9275 geschlossene und 37 Budgetblätter; Such-CPU 734,3 bzw. 732,2 s. Die breiten Slotkarten sind weiterhin **OFFEN**. Ein kleiner Achtquadrat-Kontrollkern mit diesem erweiterten Prüftyp besteht Python und JS; vier frühere unabhängige Union-/Ordnungskontrollen werden wie erwartet verworfen. Die großen partiellen Karten werden nicht als fertige Hauptbaumblätter benutzt.

## 28. Globale Zählschranke für stark geneigte Mid-Quadrate

**BEWIESEN:** Die Ergänzung in `ECKENABSTAND_BEWEIS.md` beweist Kapazität 1 pro physischer Wand für zentrale Mid-Quadrate mit Halbwinkelbetrag mindestens 193/500. Die Schwelle liegt bei etwa 42,21°. Neben besetzten Ecken gilt in diesem Band der rationale Abstand 8529/5000. Dessen vier vollständige Winkelblätter sind **VERIFIZIERT-EXAKT** in Python und JS (`corner_band_steep.json`). Die beiden Projektionsobergrenzen sind streng kleiner als 1; `steep_capacity.json` und der unabhängige JS-Bericht prüfen die rationalen Konstanten.

Mit der Flügelzählung folgt `N_mid,steil≤4+2(4−c)−h`. Die fünf Knoten besitzen die Grenzen 5, 5, 4, 6 und 6. In den ersten vier muss mindestens ein Mid-Quadrat unter der Schwelle liegen. **NUMERISCH:** Die vorhandenen Dualmassen oberhalb der Schwelle sind nur 0,283, 0,245, 0,119, 0,559 und 0,322; die neue Gesamtzählzeile trifft diese konkrete Dualmischung nicht. Deshalb wird kein ungemessener LP-Gewinn behauptet.

Die separate Neuoptimierung des stärksten neigungsabhängigen Eckabstands an Index 2 bleibt ebenfalls offen. Der erste Lauf endet nach positivem LP-Wert bei einem korrigierten Serialisierungsfehler; sein Log bewahrt die Optimierung, aber kein vollständiger Ergebniszustand wird übernommen. Der Wiederherstellungslauf liefert einen gültig dokumentierten **NUMERISCHEN** unteren Optimierungswert: M=5,109712066295 nach einer Iteration, also Lücke +0,109712, 107,443 Prozess-CPU-s. Die anschließend berechneten Minima schließen nicht. Weitere Zeilen können diesen positiven Min-LP-Wert nur erhöhen; mit diesen Spalten ist daher kein numerischer Ausschluss zu erwarten. Datei `data/corner_union_lp_2.json`, Zustand `state/corner_union_lp_2.pkl`, Log `logs/corner_union_lp_2_recovery.log`. Kein exaktes Ladungsblatt wird behauptet.

## 29. Direkte geometrische Posevereinigungen statt einzelner Marginaldomänen

**BEWIESEN:** `POSE_BEWEIS.md` definiert orientierte rationale Poseboxen und beweist Kapazität 1 für eine Vereinigung, deren sämtliche Boxpaare einschließlich Selbstpaaren auf allen acht Trennachsen ausgeschlossen sind. Der rationale Koordinatenwechsel `(x,y)=(p−q,p+q)` ermöglicht längere geneigte Regionen. Dieser Satz ist global und braucht keine Referenzfensterannahme. Die D4-Bahn einer solchen Vereinigung besitzt die Zusatzladungskappe 8η. Ihr eingeschriebener Rechtecksweep ist gesondert begründet.

**VERIFIZIERT-EXAKT:** Zwei Vereinigungen mit 99 und 161 Poseboxen bestehen unabhängige Python-/JS-Replays über 4950 bzw. 13041 Paare. Zertifikate `data/pose_clique_cells_2_diagonal_capacity.json` und `data/pose_cells_2_full_capacity.json`. Die Berichte binden identische SHA-256. Dies sind Kapazitätssätze, keine geschlossenen Testknoten. Sechs geometrische Negativkontrollen prüfen fehlende Paare/Selbstpaare, veränderte Grenzen, Radien und Kapazität.

**NUMERISCHER Pilot, Index 2:** Eine direkte endliche Poseclique am bestehenden PR7-Dualzeugen hat bei Eindringmarge 0,02 Masse 1,101427. Die vollständig geprüfte große Posevereinigung deckt davon Masse 1,099490. Ein einzelnes eingeschriebenes Rechteck pro Zelle verliert zu viel: Preis 0,707719 je Bild. Zusätzliche, rational auf Zugehörigkeit geprüfte Rechtecke um Quelllagen heben den Preis auf **1,100910** je Bild bei Kappe 1. Das ist eine positive Bepreisung um 0,100910, noch kein Ausschluss. Die Quelllagen dienen der Rechteckwahl; ihre Packungseigenschaft wird nicht benutzt. Die vollständige Neuoptimierung endet mit unveränderter positiver Lücke +0,109731593306 und Zusatzgewicht η=0; 45 Iterationen, 619,867 Prozess-CPU-s (`data/pose_feature_lp_2.json`). Der Burns-Pilot endet nach drei Iterationen mit derselben positiven unteren Lücke +0,183620905570 und η=0; 72,304 Prozess-CPU-s (`data/pose_feature_lp_0.json`). Beide liefern keinen Ausschluss.

| Testknoten | Lücke vorher | Posezusatzladung: Messung | ganzer Knoten geschlossen? |
|---|---:|---|---|
| f10_c3 r.2.4.3 | +0,183621 | Preisüberschuss +0,061798; optimiert ≥+0,183621, η=0 | nein |
| f10_c3 r.1.5 | +0,125550 | noch nicht gemessen | OFFEN |
| f9_c4 r.0.5.3.1 | +0,109732 | Preisüberschuss +0,100910; optimiert +0,109732, η=0 | nein |
| f10_c3 r.0.5 | +0,124795 | noch nicht gemessen | OFFEN |
| f10_c2 r.4.4.3 | +0,102877 | noch nicht gemessen | OFFEN |

G1 bleibt 0/5, G2 für ganze Knoten und G3 bleiben OFFEN. Für Lean sind ein endlicher Posevereinigungs-Kapazitätssatz und die Bindung der Zusatzladung an die Winkelzellen erforderlich. Ein vollständiger neuer Ladungsexport und exakter Klassenminimaprüfer werden erst bei numerischem Gewinn umgesetzt; die bereits geprüften Kapazitätssätze bleiben davon unabhängig gültig.


Die ebenfalls exakt geprüfte Burns-Vereinigung `data/pose_cells_0_full_capacity.json` umfasst 127 Zellen und 8128 Paare. Eine Vergrößerung der Familie-1-Vereinigung erhöht ihre summierte latente Boxvolumina um etwa Faktor 6; alle 13041 Paare bleiben in Python und JS streng ausgeschlossen (`pose_cells_2_grown_capacity.json`). NUMERISCH deckt das vergrößerte Gebiet am ursprünglichen Dualzeugen Masse 1,101298 je Bild; am neu optimierten Dualzeugen nur 0,768969<1. Eine erneute identische Einspaltenoptimierung wird daraus nicht als Fortschritt abgeleitet. Drei andere Testknoten wurden mit dieser Posezusatzladung nicht neu optimiert.

## 30. Gemeinsame physische Rahmenprofile und bildweise Gewichte

**BEWIESEN:** `PHYSISCHE_PROFILE_BEWEIS.md` trennt den elementaren Wandkapazitätssatz, die vollständige gemeinsame D4-Fallüberdeckung und den Ladungssatz für einzelne Regelbilder. Bei vier besetzten Ecken und fünf Mid-Quadraten gibt es genau 16 Wandzahlvektoren und drei gemeinsame Symmetriefälle. Ein unabhängiger JS-Replay prüft die vollständige endliche Vereinigung samt rationalen Inkreis-/Wandkonstanten (`physical_c4_mid5_wall_counts_js_verify.json`); die geometrischen Zuordnungen stehen gesondert im Beweis. **VERIFIZIERT-EXAKT** bezeichnet hier die endliche Überdeckung, keinen Knotenausschluss.

Innenklassen behalten ihre ursprünglichen chiralen Bildstücke. Die Wandzahlprofile fixieren tatsächliche gemeinsame Rahmenzahlen; sämtliche Neigungen bleiben frei. Der Pilot startet mit 8108 einzeln gewichteten Bildern der aktiven Quellbahnen. Das ist eine gültige Spaltenrestriktion. Ein positiver Pilotwert beweist keine Wirkungslosigkeit aller weiteren Bilder.

Der erste kalte Simplexlauf liefert nach einer Iteration den noch nicht vollständig separierten Wert M=3,48739 bei need=4, wird danach auf eigener expliziter PID abgebrochen und liefert keinen Zustand und keinen Ausschluss. Der neue Lauf nutzt nur für die Startbasis vorübergehend fixierte Quellgewichte; anschließend sind alle Bildgewichte frei. Jede tatsächliche Ausschlussbehauptung verlangt vollständige Minima und exakte Python-/JS-Prüfung.

| Testknoten | Lücke vorher | gemeinsame physische Profile: Stand | ganzer Knoten geschlossen? |
|---|---:|---|---|
| f10_c3 r.2.4.3 | +0,183621 | Ecke-/Hug-Fallüberdeckung noch offen | OFFEN |
| f10_c3 r.1.5 | +0,125550 | Ecke-/Hug-Fallüberdeckung noch offen | OFFEN |
| f9_c4 r.0.5.3.1 | +0,109732 | drei vollständige Wandzahlfälle definiert; erster begrenzter LP positiv | OFFEN |
| f10_c3 r.0.5 | +0,124795 | noch nicht gemessen | OFFEN |
| f10_c2 r.4.4.3 | +0,102877 | noch nicht gemessen | OFFEN |

G1 weiterhin 0/5; G2/G3 für ganze Knoten OFFEN. Falls die drei Familie-1-Fälle schließen, ist der verbleibende Zertifikatsaufwand ein Export der bildweisen Gewichte, exakte signierte Stückminima und ein endlicher gemeinsamer Profil-Replay. Die vorhandenen gewöhnlichen Profilprüfer können diese neue Semantik noch nicht bestätigen. Für Lean werden zusätzlich die globale Zuordnung und die endliche D4-Überdeckung gebraucht; ein Laufzeitversprechen wird vor der ersten vollständigen Messung nicht gegeben.


Der reduzierte Pilot mit den 100 nach Quellbudget größten freigegebenen Bahnen endet nach drei Iterationen positiv: M=4,020625839393, need=4, somit untere Lücke +0,020626; 1713 Spalten, 14428 Zeilen, 260,759 Prozess-CPU-s (`physical_frame_2_2210_u100.json`). Weitere Platzierungszeilen können den Wert bei denselben Spalten **und denselben Suchgrenzen** nicht senken; Lockerungen einer dual wirksamen Budget-/Gewichtsgrenze können ihn dagegen senken. Diese Lücke hat eine andere Normierung als die ursprüngliche +0,109732 und darf nicht unmittelbar davon abgezogen werden. Der vollständig ungruppierte Pilot mit 8108 Spalten erreicht unter den kurzen Simplex-/IPM-Grenzen kein neues Optimum; `physical_frame_2_2210_primal.json` meldet LP_TIMEOUT, 198,339 Prozess-CPU-s, ausdrücklich keine aktuelle Optimierungsschranke. Die anderen beiden Wandzahlfälle werden dadurch nicht als ausgeschlossen oder getestet gewertet.

## 31. Analytisches Wandintervallpotential

**BEWIESEN:** `WANDPOTENTIAL_BEWEIS.md` zeigt für beliebige Quadratneigungen und alle Wandtiefen bis D=4/5 die horizontale Abstandsschranke `|Δx|≥q(α)+q(β)`, mit `q=(1−sin α(D−h(α)))/(2cos α)`. Daraus folgen disjunkte eindimensionale Wandintervalle, eine summierbare Breitenregel und eine Kapazität-1-Regel für jeden einzelnen Intervallpunkt. Das Argument behält sämtliche gerichteten Trennachsen und beide Winkelchiralen. Zwei rationale Faktorisierungen und positive Bernsteinpolynome überdecken den gesamten Winkelbereich.

**VERIFIZIERT-EXAKT:** `wall_potential.json` besteht unabhängige Python-/JS-Rekonstruktionen mit gleichem SHA-256. Es ist ein globaler geometrischer Hilfssatz, kein Testknotenblatt. Vier veränderte Konstanten/Identitäten/Positivitätsaussagen werden vom unabhängigen JS-Prüfer wie erwartet verworfen (`wall_potential_negative_controls.json`).

**NUMERISCH:** Die reine Summenladung besitzt Kappe 4T=18,702120. Ihre Massen an den fünf Original-Dualzeugen sind 13,586392; 13,583925; 13,526937; 13,562828; 12,520002. Sie liefert dort keinen positiven Preis. Am gemeinsamen physisch verteilten Familie-1-Zeugen sind auch die vier endpunktverschärften Summenladungen unter ihrer Wandkappe T. Dagegen haben einzelne Wandintervallpunkte numerische Maximalmassen 1,447871; 1,401651; 1,017599; 1,000000. Diese ersten Preise benutzen die jeweilige Mittelneigung; vollständige rationale Winkeluntergrenzen werden gesondert geprüft, bevor sie als neue LP-Spalten dienen.

| Testknoten | Lücke vorher | Wandpotential-Pilot | vollständig geschlossen? |
|---|---:|---|---|
| f10_c3 r.2.4.3 | +0,183621 | Summenladung nicht positiv bepreist | nein |
| f10_c3 r.1.5 | +0,125550 | Summenladung nicht positiv bepreist | nein |
| f9_c4 r.0.5.3.1 | +0,109732 | Summenladung nicht positiv; Punktregel numerisch positiv, Winkeluntergrenzen laufen | OFFEN |
| f10_c3 r.0.5 | +0,124795 | Summenladung nicht positiv bepreist | nein |
| f10_c2 r.4.4.3 | +0,102877 | Summenladung nicht positiv bepreist | nein |

G1 weiterhin 0/5. Kein Ladungs- oder Hauptbaumzertifikat für die neue Punktregel wird vor vollständiger Minimaprüfung behauptet. Die ausführliche analytische Herleitung enthält bereits die für eine spätere Lean-Formalisation nötigen endlichen Rechenidentitäten und den Intervallsatz.


Die konservative Bepreisung mit rationalen Untergrenzen auf allen 622 Winkelzellen behält die positiven Punktpreise: Wandmassen 1,447871; 1,401651; 1,017599; 1,000000. Es wurde keine Mittelwinkel-Ladung als allgemeine Winkeluntergrenze übertragen. Das kleinste verwendete q ist 0,488173. Der vollständige neue LP-Pilot verwendet 60 rationale Intervallpunkte, einschließlich eines groben Netzes und aus dem alten Dualzeugen gewählter Punkte. `WANDPOTENTIAL_BEWEIS.md` §5 begründet ihre verkleinerten geschlossenen Trigger und die vollständige Ereigniszerlegung. Der neue Pilot `physical_frame_2_2210_wallpoints` läuft; ein numerischer Gewinn wird erst nach seiner vollständigen Separation gemeldet. Ganze Knoten bleiben OFFEN.


**Suchgrenzen-Audit:** Der erste Punkt-LP endet bei M=4,024915219013 mit einem Punktgewicht an der Grenze 2. Er darf deshalb nicht als negatives Urteil über das unbeschränkte Gewichtssystem verwendet werden. Die früh-positive Abbruchregel der eigenen `code/capped_lp.py`-Kopie verlangt ab jetzt ausdrücklich `not lp.binding()`; fremder Code wurde nicht verändert. Neue Ergebnisberichte speichern Budgetgrenze, Gewichtsgrenze und beide relevanten Dualwirkungen. Ein Wiederholungspilot mit Budget 1200 und Gewichtsgrenze 20 läuft. Zusätzlich wird die vollständige bildweise Spaltenmenge mit längeren, begrenzten IPM-Aufrufen geprüft. Es wird kein ungetesteter Gewinn und kein G1-Abschluss behauptet.

Für den früheren reduzierten Pilot ohne Punktregeln zeigt ein gesonderter numerischer Dualaudit keine Gewichtsgrenzenbindung (max w=1,9235<2); an 1148 freien positiven Gewichten liegt die rekonstruierte Budgetdualwirkung innerhalb etwa 3,1·10⁻⁷ von null. Dies ist ein Floataudit, keine exakte Dualschranke. Die Punktregelpreise wurden für die tatsächlich gerundeten rationalen Punkte nochmals direkt aus allen gespeicherten Zeilen überprüft: Die höchsten Preise 1,447871 und 1,428773 bleiben erhalten (`wall_point_rounding_audit.json`).


Der Punktpilot mit vergrößerten Suchgrenzen endet ebenfalls positiv: M=4,026068771786, need=4; 838,957 Prozess-CPU-s. Budgetdual und sämtliche aktiven Gewichtsgrenzenduale sind null (`physical_frame_2_2210_wallpoints_cap1200.json`). Damit schließt dieses reduzierte Spaltensystem den Wandzahlfall nicht. Im größeren Pilot mit allen 8168 Spalten einschließlich 60 Punktregeln liegen die ersten drei noch nicht vollständig separierten Optimierungswerte bei 3,64354; 3,71785; 3,75410. Dies ist kein Ausschluss und wird nicht als G1 gewertet.

**BEWIESEN / VERIFIZIERT-EXAKT:** Der Wandintervallsatz wurde auf alle Tiefen D∈[4/5,5/4] erweitert (`WANDPOTENTIAL_BEWEIS.md` §6). Die affine D-Abhängigkeit der beiden Faktorisierungspolynome, Endpunkt-Bernsteinschranken und 16 positive q-Intervalle sind unabhängig in Python und JS bestätigt (`wall_potential_family.json`). Damit können globale Winkel-/Wandpunktladungen auch nahe Innenquadrate erfassen und direkt auf ursprüngliche gebundene Knoten angewendet werden. Die ersten Preise am physischen Dualzeugen bleiben positiv, bringen aber bei tiefen Streifen bislang keine größere Bepreisung als der flache Streifen. Eine vollständige Bepreisung aller fünf ursprünglichen Knoten läuft, bevor neue LPs gestartet werden.


## 32. Virtuelle Ankersättigung für c+h=4

**BEWIESEN:** `VIRTUELLE_ECKEN_BEWEIS.md` zeigt für einen streng inneren Marker s<1 und Wandtiefe 6/5: Jedes Eck- und jedes Hug-Quadrat trifft zwei der acht virtuellen Markerregeln. Bei c+h=4 schöpfen diese vier verschiedenen Quadrate alle acht Kapazitäten aus; sämtliche anderen Quadrate müssen alle Marker-Posegebiete meiden. Es wird keine unbewiesene gemeinsame Eckzuordnung oder Referenzhypothese verwendet. Die verbotene Posemenge ist D4-invariant und darf deshalb auch gebundene kanonische Innenklassen verengen.

**VERIFIZIERT-EXAKT:** `virtual_anchor_constants.json` bindet die zuvor geprüfte Potentialfamilie. Die positive rationale h+q-Faktoridentität und strengen Marker-/Hug-Konstanten sind unabhängig in Python und JS rekonstruierbar. Dies ist ein globaler Hilfssatz, kein Ganzknotenabschluss.

**NUMERISCH:** Am ersten Burns-Schatten-Knoten ändern die vollständig ausgewerteten Klassenminima des vorhandenen Gewichts sich nicht; Überschuss ΣnΓ−M bleibt −0,183620905585. Es wurden 8089 rationale Winkel-/Lagekastenstücke numerisch gesweept; Prozess-CPU 82,267 s (`virtual_anchor_probe_0.json`). Die weiteren anwendbaren Knoten 1,2,4 laufen. Knoten 3 hat c+h=3 und erhält keinen Sättigungsausschluss. G1 bleibt 0/5.

Die gebundenen virtuellen Punktpreise vor der Verengung sind für Indizes 0,2,3 positiv: bester Preis je Bild 1,180128 bei D=1; 1,110613 bei D=4/5; 1,048113 bei D=1. Für Indizes 1,4 liegt der beste Preis innerhalb Float-Rundung bei 1. Die Werte sind Bepreisungen einzelner Dualzeugen, keine LP-Lücken und keine Ausschlüsse (`wall_strip_tied_source_pricing.json`).


Die zusätzlichen Anker-Konstanten bestehen beide unabhängigen Prüfer mit gleichem SHA-256; vier Negativkontrollen verwerfen Marker s=1, nur drei Anker, einen falschen Faktor und einen falschen Familienhash (`virtual_anchor_negative_controls.json`). Alle vier vollständigen Fixgewichtsprüfungen sind beendet:

| Testknoten | ursprüngliche Lücke | Lücke nach Ankersperre mit bestehendem Gewicht | Klassen-/Winkelkastenstücke | CPU s | ganzer Knoten geschlossen? |
|---|---:|---:|---:|---:|---|
| f10_c3 r.2.4.3 | +0.183621 | +0.183621 | 8089 | 82.267 | nein |
| f10_c3 r.1.5 | +0.125550 | +0.125550 | 8089 | 122.513 | nein |
| f9_c4 r.0.5.3.1 | +0.109732 | +0.109732 | 9333 | 115.831 | nein |
| f10_c3 r.0.5 | +0,124795 | nicht anwendbar: c+h=3 | — | — | OFFEN |
| f10_c2 r.4.4.3 | +0.102877 | +0.102877 | 8711 | 96.288 | nein |

Die Minima bleiben unverändert. Dennoch schneidet die Verengung positive Zeilen der jeweiligen alten Dualzeugen ab: Massen 1,751371; 0,847371; 0,884907; 0,408800 für Indizes 0,1,2,4, jeweils in 3,4,4,1 Zeilen (`virtual_anchor_removed_dual_mass.json`). Deshalb folgt ein begrenzter vollständiger Neuoptimierungspilot an Index 0. Er benutzt gültige aktive native Spalten, unveränderte Eck-/Hug-Klassen und die vollständigen neuen Domänenminima für sämtliche anderen Klassen. Ein neuer ursprünglicher Testknotenabschluss wird erst bei tatsächlichem vollem Minimatest gemeldet.


Die vier Anker-Neuoptimierungen sind beendet. Sie verwenden gültige aktive Spalten, volle ursprüngliche Winkelketten und die bewiesenen Sperrdomänen; die positiven Abbrüche sind Optimierungsschranken auf den bereits gelösten Platzierungszeilen. Die protokollierten Budget-/Gewichtsgrenzenduale sind null.

| Testknoten | Lücke vorher | untere LP-Lücke nach Ankersperre | CPU s | ganzer Knoten geschlossen? |
|---|---:|---:|---:|---|
| f10_c3 r.2.4.3 | +0.183620906 | +0.183491730 | 21.855 | nein |
| f10_c3 r.1.5 | +0.125550097 | +0.125549155 | 41.270 | nein |
| f9_c4 r.0.5.3.1 | +0.109731593 | +0.109731593 | 35.646 | nein |
| f10_c3 r.0.5 | +0,124795 | nicht anwendbar: c+h=3 | — | OFFEN |
| f10_c2 r.4.4.3 | +0.102877156 | +0.102877156 | 28.544 | nein |

**Urteil:** Diese konkrete globale Verengung erfüllt G1 nicht (0/5). G2/G3 für ganze Knoten bleiben OFFEN. Ihre geometrische Gültigkeit und die unabhängig geprüften Konstanten bleiben erhalten; weitere identische Neuoptimierungen werden nicht als Fortschritt verfolgt.

## 33. Vollständige Ladungslokalisierung vor gemeinsamer Geometrie

**BEWIESEN:** `LADUNGSLOKALISIERUNG_BEWEIS.md` leitet aus B−ΣnΓ die notwendige Kernladungsschwelle für jedes einzelne Quadrat sowie gemeinsame Überschussgrenzen her. Eine vollständige Anordnungsüberdeckung niedriger Ladungsgebiete kann damit die bislang fehlende globale Poseeingrenzung liefern. Der geometrische Konfliktgraph muss alle physischen Bilder und die ursprünglichen Klassenanzahlen behalten.

**NUMERISCH:** Ein neuer Sweep exportiert alle niedrigen y-Läufe je x-Ereignis, statt nur K ausgewählte Minima. Zwölf zufällige vorzeichenbehaftete Rechteckanordnungen stimmen in jeder offenen Ereigniszelle mit direkter Auswertung überein. Dies ist eine Softwarekontrolle, kein exakter Beweis. Der erste Größenpilot benutzt nur jedes 32. Winkelintervall; er ist ausdrücklich keine vollständige Winkelüberdeckung und liefert keinen Knotenausschluss.


**NUMERISCH:** Der vollständige bildweise Spaltenpilot endet begrenzt nach zehn noch groben Separationsrunden bei M=3,781122515234, need=4; 3457,487 Prozess-CPU-s. Die vollständige Minimumprüfung scheitert. Der zweite Kostenpilot erhält den primären Wert bis +0,002 und senkt die Ladungskosten von etwa 1199,86 auf 23,679152. Auch dieses Gewicht schließt nicht: Der bereits grobe obere Minimum-Summenwert hat relativen Überschuss −0,152933; 170,105 Prozess-CPU-s. Dateien `physical_frame_2_2210_full_wallpoints_ipm.json` und `physical_frame_2_2210_full_lex.json`. Ein einzelner physischer Wandzahlfall ist deshalb weiterhin OFFEN. Es folgt eine begrenzte Separation über alle 622 Winkelintervalle und alle physischen Stücke, mit derselben sekundären Kostenwahl. Keine neue Ladungsregel und kein Ausschluss wird daraus ungeprüft abgeleitet.

Die direkte globale Wandmarkerregel bei Tiefe 1 ergibt am ursprünglichen Burns-Knoten 0 auch mit dem aus dem Dualzeugen bepreisten rationalen Marker keinen Gewinn: untere LP-Lücke +0,183620905570, Zusatzgewicht 0, 16,485 Prozess-CPU-s (`global_wall_marker_lp_0_priced.json`). Der Vorläufer mit s fast 1 ist getrennt bewahrt und ergibt denselben positiven Wert. Beide sind NUMERISCHE Spaltenpiloten, kein geometrischer Gegenbeweis zur gültigen Regel.

**NUMERISCH:** Die volle Ladungslokalisierung an Knoten 0 ist beendet: sämtliche 622 Winkelintervalle je Klasse, kein Exportüberlauf. Insgesamt 28.293.311 niedrige Anordnungsrechtecke wurden konservativ in 14.712 Klassen-/Winkel-/Lagekacheln einschließlich aller physischen D4-Bilder zusammengefasst; 240,145 Prozess-CPU-s (`charge_pose_grid_0_g40_a18_s1.json`). Gewichte, Γ und Ereignisrechnung sind hier noch Float. Damit ist keine exakte Überdeckung behauptet. Ein ganzzahliger gemeinsamer HiGHS-Pilot benutzt nun diese Gebiete, die fünf Klassenanzahlen, die gemeinsame Ladungsüberschussgrenze und neigungsabhängige Konfliktcliquen. Seine Geometrie ist eine kontinuierliche konservative Überapproximation der Kacheln; rationale Kanten- und Ladungsreplays fehlen noch.


Der erste gemeinsame HiGHS-Ganzzahlpilot erreicht unter 90 s Solvergrenze keine ganzzahlige Stellung und keinen Ausschluss; 179,836 Prozess-CPU-s einschließlich Graph-/Cliquenaufbau (`charge_pose_grid_0_g40_a18_s1_assignment.json`). Ein direkter Zensusführer liefert dagegen eine zulässige **diskrete** Belegung: 17 Klassenkacheln, keine universellen Paarüberlappungen, gemeinsame Ladungsüberschussuntergrenze 0,005604<0,183621. Das ist ausdrücklich keine tatsächliche Packung. Damit genügt der vollständige Paar-Konfliktgraph dieser groben Kacheln nicht. Größere gemeinsame geometrische Ausschlüsse sind erforderlich.

Der breite, achtquadratische Kachelkartenpilot endet nach Memoisierung unverändert rationaler Taylorfehler mit 1 geschlossenem und 325 offenen Blättern; 113,078 Prozess-CPU-s. Die vorherige langsamere Implementierung wurde auf eigener PID 21603 nach protokollierten 797,54 CPU-s beendet; sie liefert keinen vollständigen Zustand. Die zweite, vollständig bildweise LP-Separation lief auf eigener PID 20091 nach mindestens 919,77 CPU-s ohne neuen Optimierungswert aus und wurde beendet. Der kleinere Budgetpilot endet mit LP_TIMEOUT, ebenfalls ohne neuen gültigen Optimierungswert. Ihre Logs bleiben bewahrt; kein Fehlerlauf wird als negativer mathematischer Ausschlussbeweis benutzt.

## 34. Maximal zwei Mid-Quadrate je physischer Wand

**BEWIESEN:** `MITTENKAPAZITAET_BEWEIS.md` verbindet gesättigte virtuelle Eckmarker bei Tiefe 6/5 mit der stärkeren Paarabstandsschranke gewöhnlicher Mid-Quadrate bei Tiefe 4/5. Drei Mid-Quadrate benötigen Abstand >48/25, die Marker lassen nur Abstand <T−2s−4/5. Die rationale Widerspruchsmarge ist 44469904395449/10^15>0. Dies liefert ohne Winkelannahmen höchstens zwei Mid-Quadrate je tatsächlicher Wand bei c+h=4.

**VERIFIZIERT-EXAKT:** `two_mid_per_wall.json` mit SHA-256 `2fd67dffdcb79ec48f617c552b7fe1122dacc4279489d9301a02c15c3ca42754` besteht unabhängige Python-/JS-Konstanten- und Abhängigkeitsreplays. Die neue Untergrenze q_{4/5}>12/25 besitzt 16 rationale positive Bernsteinintervalle. Alle Wandzählvektoren sind unabhängig vollständig geprüft: m=5:16, m=6:10, m=7:4. Vier veränderte Polynomial-/Zähl-/Widerspruchs-/Hash-Zertifikate werden wie erwartet verworfen.

Die Voraussetzung trifft vier der fünf Testknoten (0,1,2,4) und elf der vierzehn Wurzeln. Sie trifft nicht f9_c3 r.0, f10_c2 r.3 oder f10_c3 r.0. Bei genau einem Hug kann dessen kanonisches positives Bild durch eine **gemeinsame** D4-Abbildung fixiert werden. Die drei echten Ecken liegen dann an den übrigen drei virtuellen Ecken; die ganze Packung hat vier verschiedene Anker. Der erste begrenzte physische Burns-Pilot behält alle zehn Wandzahlfälle als vollständige mögliche Überdeckung, misst aber zunächst nur den nahen Fall (2,1,1,2). Innenklassen behalten ihre vollständigen chiralen Bildvereinigungen; der Hug selbst bleibt positiv in seiner kanonischen Box.

G1 bleibt 0/5. Die neue globale Kapazität verringert die Anzahl gemeinsamer Fälle; sie ist allein kein Ausschluss. Ein bestandener physischer Fall würde einen neuen signierten Stückminimaprüfer und einen vollständigen gemeinsamen Anker-/Wandzählreplay benötigen. Für Lean sind der vorhandene Ankersättigungssatz, der Wandabstandssatz und eine endliche Summe zweier Abstandsschranken ausreichend für dieses neue Hilfslemma; Ganzknoten- und G3-Aufwand bleiben OFFEN.


Der erste c=3,h=1-Pilot endet ebenfalls offen: physisches Wandzahlprofil (2,1,1,2), M=4,129106727069, need=4, daher untere LP-Lücke +0,129107; 1478 Spalten, 10265 Zeilen, 107,646 Prozess-CPU-s. Die Budget-/Gewichtsgrenzenduale sind null. Die Normierung unterscheidet sich vom ursprünglichen Klassen-LP; die Werte werden nicht als unmittelbare Differenz interpretiert. Die neun anderen Wandzahlfälle sind ungetestet (`physical_burns_0_2112_u100.json`). Eine vollständige Überdeckung des ursprünglichen Knotens wird nicht behauptet.

| Testknoten | ursprüngliche Lücke | neue physische Rahmenmessung | ganzer Knoten geschlossen? |
|---|---:|---|---|
| f10_c3 r.2.4.3 | +0,183621 | ein c3/h1-Fall: untere Lücke +0,129107 bei need=4 | nein |
| f10_c3 r.1.5 | +0,125550 | c3/h1-Überdeckung bewiesen; numerisch ungetestet | OFFEN |
| f9_c4 r.0.5.3.1 | +0,109732 | ein c4-Fall: reduzierte Spalten positiv; große Spalten ohne bestandene Minima | nein |
| f10_c3 r.0.5 | +0,124795 | c+h=3, neue Sättigungsfolge nicht anwendbar | OFFEN |
| f10_c2 r.4.4.3 | +0,102877 | c2/h2-Ankerverteilung noch nicht implementiert | OFFEN |

G1 weiterhin 0/5; G2 für Ganzknoten und G3 OFFEN. Die gemeinsame c3/h1-Überdeckung ist in `PHYSISCHE_PROFILE_BEWEIS.md` §5 präzisiert. Weitere identische reduzierte Rahmen-LPs werden vor einem neuen geometrischen Gewinn nicht skaliert.

## 35. Gruppenkarten mit erzwungenem gemeinsamen Kontext

Die breite Kachelkarte benötigt gemeinsame Gruppenausschlüsse. Das Entfernen weit getrennter entbehrlicher Paarbedingungen verkleinert den achtquadratischen Optionsbaum auf 34 geschlossene und 32 offene Blätter; 10,789 Prozess-CPU-s. Die zuvor mit sämtlichen Paaren gerechnete breite 17-Karte endet begrenzt mit 23 geschlossenen und 312 offenen Blättern; 301,585 Prozess-CPU-s. Beide schließen nicht.

**BEWIESEN:** `GEOMETRIE_BEWEIS.md` §7 erlaubt bereits eindeutig erzwungene Nachbarschaftsoptionen im gemeinsamen Kontext neuer Optionsverwerfungen und Vereinigungszeilen. Die optionalen Referenzen werden in der Beweisreihenfolge geprüft, nur zu bereits singulären Paaren, ohne doppelte Verweise. Beide unabhängigen Replays wurden entsprechend erweitert. Dies ist eine konkrete Erweiterung der lokalen Zertifikatssemantik, keine ungeprüfte numerische Zusatzannahme. Die breiten Acht-/Siebzehn-Karten werden damit begrenzt bewertet. Ein örtlicher Erfolg wäre weiterhin nur ein Gruppenausschluss; die vollständige globale Überdeckung müsste separat zugehen.


Der HiGHS-PDLP-Pilot endet mit LP_TIMEOUT, ohne neuen primären Optimierungswert: 410,185 Prozess-CPU-s (`physical_frame_2_2210_full_sep_pdlp.json`). Eine einzelne implementierte sekundäre Gewichtswahl ersetzt die volle Separation nicht. Aus diesem numerischen Stillstand wird kein Beweis zur prinzipiellen Leistungsgrenze bildweiser Ladungen abgeleitet.

Die Kontext-Erweiterung besteht beide unabhängigen Replays an einer geschlossen erhaltenen Acht-Karte mit ausdrücklich ergänzter, bereits geometrisch erzwungener Kontextoption: SHA-256 `d2e1766ed67d2306eb5189b4da9d4ba63a35976dcfbc531c014f405ac5604661` (`forced_context_semantics_control.json`). Dieser Kontrollfall benutzt zusätzliche Nullmultiplikatoren und bestätigt die neue Semantik; er ist kein neu geschlossenes breites Fenster. Die breite Acht-Karte bleibt mit 34 geschlossenen und 32 offenen Blättern offen; beide Replays bestätigen denselben SHA-256 `97cbfbf68c229db37d38f87569b101bb2740337c3da774d40ecab0c4b9011f3d`. Die breite Siebzehn-Karte mit erweitertem Kontext endet begrenzt mit 54 geschlossenen und 262 offenen Blättern, 301,148 Prozess-CPU-s. G1 bleibt 0/5.

## 36. Echte Kapazität-2-Posevereinigungen

**BEWIESEN:** `POSE_KAPAZITAET2_BEWEIS.md` zeigt die globale Kapazität zwei für eine Vereinigung selbstüberlappender Poseboxen, deren exakt geprüfter Konfliktgraph keinen unabhängigen Dreiersatz besitzt. Der Zusatztrigger ist binäre Vereinigungsmitgliedschaft. Die D4-Bahn besitzt Budget 16η. Eine lückenlose endliche Komplement-Dreiecksprüfung und rationale geometrische Kanten bleiben Voraussetzungen.

**NUMERISCHER Suchpilot:** Der Ansatz folgt erst nach den weiterhin unter G1 gebliebenen Überdeckungs-, Winkel-/Wand- und lokalen Gruppenverfahren. Er sucht endliche gewichtete Posemengen mit dreiecksfreien, **nichtbipartiten** Komplementen. Bipartite Komplemente sind bloße Vereinigungen zweier Kapazität-1-Cliquen und zählen nicht als neuer Gewinn. Zuerst wird der neu optimierte Familie-1-Dualzeuge und dann der ursprüngliche Burns-Schatten-Dualzeuge untersucht. Kontinuierliche Boxen und exakte Zusatzladungen werden erst bei positiver Bepreisung erzeugt. Es wird noch kein neuer Kapazitätskandidat oder Knotenausschluss behauptet.

**NUMERISCH:** Der neue Familie-1-Dualzeuge liefert als besten echten Kapazität-2-Kandidaten Masse 1,996821 (nicht positiv), 122,343 Prozess-CPU-s. Der ursprüngliche Burns-Schatten-Dualzeuge liefert Masse 2,116958 auf 937 endlichen Quelllagen, 120,404 Prozess-CPU-s. Nach Entfernen von Masse 0,019939 verbleiben 787 Quelllagen mit Masse 2,097019; die kontinuierliche Boxüberdeckung benötigt 235 Poseboxen und 60,512 Prozess-CPU-s. Diese Preise betreffen Quellen und ersetzen die Klassen-Neuoptimierung nicht.

**VERIFIZIERT-EXAKT:** Die globale Kapazität zwei dieser kontinuierlichen Vereinigung besteht Python und unabhängig JS: SHA-256 `a15e7bb47f101d3ab8e90edf7f848219c7d1a3f8c109ef0bba5d22d0b3e6a0a1`, 235 Selbstpaare und 23.860 Konfliktkanten. Alle geometrischen Überlappungen sind streng; beide Graphreplays finden keinen unabhängigen Dreiersatz. Datei `data/pose_capacity2_cells_0_capacity.json`. Die rationale Zeugenerzeugung samt internem Replay benötigt 29,575 Prozess-CPU-s; der zusätzliche Python-Replay 14,764. Das Zertifikat setzt ausdrücklich `whole_test_node_closed=false`.

Der konservative eingeschriebene Trigger wird nun gegen den Burns-Dualzeugen bepreist. Erst danach folgt gegebenenfalls eine vollständige Neuoptimierung des ursprünglichen Knotens. G1 bleibt 0/5; G2 für ganze Knoten und G3 OFFEN. Ein Lean-Hilfssatz benötigt den rationalen Überlappungsreplay, den endlichen Komplement-Dreiecksfreiheitsreplay und den elementaren Zuweisungsbeweis aus `POSE_KAPAZITAET2_BEWEIS.md`.


Die konservative Zusatzladung besitzt am ursprünglichen Burns-Dualzeugen positiven NUMERISCHEN Preis 2,104426 je Bild (Kappe 2), 9,028 Prozess-CPU-s. Trotzdem beendet die vollständige Klassen-Neuoptimierung den gültigen positiven LP-Pilot ohne Gewinn: M=6,183620905570, need=6, η=0; 82,837 Prozess-CPU-s. Der alternative Dualzeuge umgeht die einzelne neue Vereinigung. Dies ist kein globaler Leistungsgrenzenbeweis für Kapazität-2-Pools. Eine identische einzelne Spalte wird nicht erneut gerechnet.

Vier negative Kontrollen (fehlendes Selbstpaar, gefälschte Stützweite, unabhängiges Tripel, falsche Kapazität) werden sowohl von Python als auch JS verworfen; eine gültige fünfboxige Untervereinigung besteht beide Replays. Der ungerade Komplementzyklus [1,4,0,19,3] ist zusätzlich unabhängig in JS an den Hauptzertifikats-Hash gebunden geprüft. Die große Vereinigung ist deshalb keine bloße Partition in zwei Einzelcliquen.


## 37. Gemeinsame Polynomsumme und bewegliche Kartenboxen

**BEWIESEN:** `POLYNOMSUMME_BEWEIS.md` begründet eine gemeinsame rationale Monomschranke der zuerst algebraisch summierten positiven Kontakt-/Wandpolynome. Ihre Multiplikatorsuche ist eine konvexe HiGHS-LP mit Hilfsvariablen; nur der rationale Replay bestätigt einen Schluss. Die optionale Zertifikatsmethode `aggregate_monomials_v1` ist in beiden unabhängigen Prüfern implementiert.

**VERIFIZIERT-EXAKT:** Die schmale Burns-Achtkarte schließt weiterhin in einem Blatt, 3,260 Prozess-CPU-s Suche, Python und JS stimmen im SHA-256 `f41e22fc47a12bb6e58128b25771f8351fbb74ebb8ca640fde2e6464a8b04944` überein (`aggregate_control_B0_n8.json`). Dies ist eine Semantikkontrolle eines früher bereits geschlossenen Fensters. Die breite Achtkarte bleibt mit 6 geschlossenen / 32 offenen Blättern offen, 52,927 Prozess-CPU-s; beide Replays SHA-256 `0f6a6f73642acfa8797606b07b967372b967944d645f898622ed1bcf5d3cd316`. Die breite volle Siebzehnkarte endet begrenzt mit 6 / 41, 301,483 Prozess-CPU-s; beide Replays SHA-256 `daec5b4be7a187136924f9e4a2ff8a2fd4b0383c08f5899d39658367d16833b9`. Weniger Blätter sind wegen anderer Baumstruktur und Budget kein Maß einer vollständigen Überdeckung. Eine andere Fünf-Untergruppe (0,1,3,5,6) bleibt mit 4 / 28 offen; sie ist nicht die früher geschlossene F1-Untergruppe (0,1,5,6,14).

**BEWIESEN:** `KARTENKONTRAKTOR_BEWEIS.md` erlaubt einseitige Koordinatenschranken, Verschiebung des Zentrums, erneute rationale Rekonstruktion der globalen Zeilen und vollständige Boxteilungen innerhalb eines bestehenden Optionszweigs. Nach außen gerundete neue Grenzen müssen die exakt bewiesenen notwendigen Intervalle enthalten. Die neuen Knotentypen werden von beiden Replays unterstützt. Ein begrenzter Pilot verfeinert nun alle noch offenen Zweige der breiten Siebzehnkarte. Dies ist weiterhin ein lokaler Kartenversuch, kein ganzer Testknoten.


**VERIFIZIERT-EXAKT:** Die neue bewegliche Box-/Kontraktorsemantik besteht eine positive Acht-Kartenkontrolle mit einem echten einseitigen Koordinatenschritt und einer vollständigen Boxteilung, SHA-256 `6595f559cdf65ae23ac2c7efefabeb4661508e3d722b4f3075d41ccbd22a12a7`. Python und JS verwerfen vier Manipulationen: unzulässige neue Intervallgrenze, nicht innerer Schnitt, fehlendes Teilkind, unbekannte Schrankenmethode (`chart_refine_controls.json`). Diese Kontrolle ist kein neu ausgeschlossenes breites Fenster.

Ein zusätzlicher rein numerischer Spaltenpreis untersucht fehlende einzelne Bahnbilder am schon gerechneten physischen Rahmen-LP. Er löst noch kein weiteres LP: Das Ziel ist, die zuvor sehr große vollständige Bildmatrix durch tatsächlich positiv bepreiste Einzelbilder zu ersetzen. Die geometrischen Regeln sind unverändert gültig; nur ihre nichtnegativen Bildgewichte werden freigegeben. Diese Messung ist von der früheren ungezielten Vermehrung gebundener Spalten zu unterscheiden. Ohne positive fehlende Bilder wird kein neuer Optimierungslauf gestartet.


**NUMERISCH:** Die bildweise Spaltenbepreisung zeigt erhebliche fehlende Einzelbilder: F1 im physischen Fall (2,2,1,0) maximal 2,004152 bei Budget 1, 16.925 positiv bepreiste fehlende Bilder unter 55.176 geprüften, 4,065 Prozess-CPU-s. Burns-Fall (2,1,1,2): maximal 1,828005, 8.770 fehlende positive Bilder unter 32.484, 2,141 Prozess-CPU-s. Beide Quellen besitzen Budgetdual null. Triggervektoren auf dem positiven Support werden für die Auswahl dedupliziert. Ein begrenzter F1-Pilot fügt höchstens 40 tatsächlich unterschiedliche positiv bepreiste Einzelbilder hinzu; alle ursprünglichen aktiven Variablen und Platzierungszeilen bleiben erhalten. Erst volle Winkel-/Stückminima entscheiden einen Fallabschluss; sämtliche weiteren physischen Fälle bleiben als notwendige globale Überdeckung erhalten.

| Testknoten | ursprüngliche Lücke | Kapazität-2-Versuch | ganzer Knoten geschlossen? | gemessene Prozess-CPU s |
|---|---:|---|---|---:|
| f10_c3 r.2.4.3 | +0,183621 | exakter globaler Hilfssatz; Neuoptimierung unverändert +0,183621 | nein | >=317,120, JS-/Kontrollunterprozesse zusätzlich |
| f10_c3 r.1.5 | +0,125550 | ungetestet | OFFEN | — |
| f9_c4 r.0.5.3.1 | +0,109732 | echter endlicher Kandidat am neuen Dualzeugen: Masse 1,996821, nicht positiv | nein | 122,343 |
| f10_c3 r.0.5 | +0,124795 | ungetestet | OFFEN | — |
| f10_c2 r.4.4.3 | +0,102877 | ungetestet | OFFEN | — |

G1 bleibt 0/5; keine Skalierung und keine G3-Hochrechnung aus Einzelquellenpreisen.


**NUMERISCH:** Der erste bewegliche Siebzehn-Kartenpilot endet bei 600,091 Prozess-CPU-s mit 118 geschlossenen und 37 offenen Blättern; 448 einseitige Verkleinerungen, 108 Boxteilungen. Python und JS spielen diesen neuen Baum noch nach. Die erste Suchimplementierung zählte jede Verkleinerung zur Tiefengrenze und ließ mehrere Zweige vor entscheidenden Winkelteilungen offen. Im nächsten Lauf begrenzen CPU-/Knotenzahl weiterhin sämtliche Arbeit; nur echte Box-/Optionsverzweigungen verbrauchen die Verzweigungstiefe. Das verändert keine geometrische Zertifikatsprämisse. Die ganze breite Karte und alle Testknoten bleiben bis zum vollständigen Replayabschluss OFFEN.


Der erste bepreiste F1-Bildlauf endet offen: physischer Fall (2,2,1,0), 40 zusätzliche Bilder, M=4,017950535935, need=4; ursprüngliche untere Lücke +0,020625839393, neue +0,017950535935. Budget-/Gewichtsgrenzenduale sind null. Die vollständige Minimumprüfung scheitert (Überschuss -4,347767 bei Ladungskosten 240); 497,830 Prozess-CPU-s. Daher kein Fall- oder Ganzknotenabschluss. Der nächste Pilot berücksichtigt neu positiv bepreiste Bilder und eine sekundäre Kostenminimierung mit primärer Toleranz 1/10000. Seine primären Duale werden von der sekundären Gewichtswahl getrennt gehalten.


Der erste volle Python-Replay des partiellen Siebzehn-Kontraktorbaums ist bestanden: 118 geschlossen / 37 offen, SHA-256 `4d7e784ca8ec2c2bfa6100adeb4a52ed1a61cd5020b5e64efc5cc3e25ce57a51`, 384,342 Prozess-CPU-s. Eine exakte Memoisierung rekonstruierter Teilpolynome verwendet nur identische ursprüngliche Polynomobjekte und identische Zentren/Radien ihrer tatsächlich vorkommenden Variablen. Der Kontrollreplay nach dieser Performanceänderung bestätigt bitgleich denselben Baum-Hash und dasselbe Urteil in 21,898 Prozess-CPU-s. Der angefragte eigene PID-Stopp war nicht mehr nötig: PID 34679 hatte seinen vollständigen Replay bereits beendet; `kill` meldete kein existierendes Ziel. Es wurde kein fremder Prozess angesprochen.

Der neue Kosten-LP-Pilot scheiterte vor dem ersten Solve am HiGHS-Feldnamen `col_cost` statt `col_cost_`; der API-Zugriff wurde korrigiert. Das Fehlerlog bleibt erhalten, kein mathematischer Schluss wurde daraus abgeleitet. Der reparierte Start-Pilot fügt 38 statt höchstens 40 weitere verschiedene positiv bepreiste Bilder hinzu. Die sekundäre Toleranz beträgt 1/10000; die Aussage über einen physischen Fall bleibt bis zur vollständigen Minimumprüfung OFFEN.


Der noch laufende JS-Replay verwendete die vor dem Cache geladene Fassung. Nach sicherer Zuordnung von PID 34663 zu `node tools/verify_poly_chart.js data/charge_pose_grid_0_n17_contract600.json` wurde ausschließlich dieser eigene Prozess nach protokollierten 198,01 CPU-s beendet und der exakte Cache-Replay neu begonnen. Das ursprüngliche unvollständige Log bleibt erhalten. Die Cache-Definition bindet auch in JS die Identität des rekonstruierten Polynomobjekts und alle relevanten rationalen Zentren/Radien; ein Cacheeintrag enthält keine von außen gelieferte Geometrieprämisse.


**VERIFIZIERT-EXAKT:** Der cached JS-Replay besteht den ersten partiellen Siebzehn-Kontraktorbaum: exakt derselbe SHA-256 `4d7e784ca8ec2c2bfa6100adeb4a52ed1a61cd5020b5e64efc5cc3e25ce57a51`, 118 geschlossen / 37 offen. Der Folgelauf startet nur aus diesem beidseitig geprüften Zustand, mit vollständig abgeleiteten aktuellen Boxen jedes offenen Zweigs. Er setzt keine Zensusstellung als notwendige Lage voraus. Budget: höchstens 1800 Prozess-CPU-s für den nächsten Suchpilot. G1 bleibt 0/5.


**NUMERISCH:** Die breite Siebzehnkarte wurde zusätzlich gegen alle acht gemeinsamen D4-Bilder der genauen E1-Referenz geführt. Eine mit Float-Koordinaten/Winkeln ausgewertete bijektive Zuordnung findet keine enthaltene E1-Stellung (`wide_chart_E1_diagnostic.json`); dies ist ausdrücklich kein exakter Nichtmitgliedschaftsbeweis. Die neu offenen tiefen Zweige werden nach Ende des laufenden begrenzten Piloten auf fehlende Paarbedingungen und numerische Grenzlagen untersucht. Ein Fehlschluss aus einem offenen örtlichen Zweig zu einer tatsächlichen Packung wird nicht gezogen.


**BEWIESEN:** `KARTENKONTRAKTOR_BEWEIS.md` §4 definiert die vollständige Ergänzung bislang ausgelassener notwendiger Quadratpaare. `additional_pair_split` hat genau alle acht Trennoptionen; beide Prüfer rekonstruieren deren globale Polynome selbst. Der laufende Kontraktor benutzt noch die frühere geladene Suchfassung. Für den folgenden gezielten Lauf steht eine Auswahl anhand des lokalen kontinuierlichen Primalpunkts bereit; die Float-Auswahl allein verwirft keine Option.

**NUMERISCH:** Der reparierte erste sekundäre F1-Solve endet nach großem entarteten primären Solve bei M=3,99245, need=4, und reduziert die Ladungskosten auf 21,25. Die Separation fügt 1400 neue Platzierungszeilen hinzu. Das sind noch keine vollständigen Klassenminima und kein Ausschluss.


**VERIFIZIERT-EXAKT:** Die Ergänzung ausgelassener Paare besteht eine gültige Acht-Options-Kontrolle, Python und JS, SHA-256 `49c0a0b3820d910aa4dad87410fe45305c643816a625a710d4f5d86784c26472`. Beide verwerfen fehlende Option, ungültiges Paar, bereits in der Kopf-Paarliste vorhandenes Paar und falsche Multiplikatorlänge (`additional_pair_controls.json`). Dies ist eine Semantikkontrolle einer zuvor geschlossenen Karte, kein neues Fenster.

## 38. Geometrische Rangkopplung und gemeinsame Quadratformen

**VERIFIZIERT-EXAKT:** Die zweite breite Siebzehn-Kontraktorverfeinerung besteht Python und unabhängig JS, SHA-256 `751b5548767e807e69e16ac85936456061142b5662c2729f67cdb9e7ec6f37d3`: 873 geschlossene / 253 offene Blätter. Suchaufwand 940,817 Prozess-CPU-s, 2033 Verkleinerungen und 971 Boxteilungen; die neue Knotenzahlgrenze beendet die Suche. Die Karte bleibt offen, ebenso alle ganzen Testknoten. Die Diagnose ihrer 16 tiefsten offenen Boxen zeigt jeweils eine negative Schranke bei eingefrorenen Neigungen; die ausgegebenen überlappenden Mittelpunktstellungen sind keine zulässigen Primalpackungen. Es besteht kein Anlass, aus diesen Mittelpunktüberlappungen fehlende Paarbedingungen zu folgern.

**NUMERISCH:** Die zweite bildweise F1-Neuoptimierung mit sekundärer Kostenwahl endet im physischen Fall (2,2,1,0) bei abgetastetem M=3,996496558999, need=4. Die vollständigen Winkel-/Stückminima scheitern jedoch: Überschuss -1,403733401 bei Kosten 22,492972152; 1316,940 Prozess-CPU-s. 13 Prozent doppelte diskrete Triggerzeilen sind kein wesentlicher verbleibender Matrixengpass. Der abgetastete negative Wert ist ausdrücklich kein Ausschluss.

**BEWIESEN:** `WANDPAAR_RANG_BEWEIS.md` ersetzt die zwei gewöhnlichen Mid-Quadrate einer festgelegten physischen Wand durch je einen tangential sortierten Rang. Der bewiesene neigungsabhängige Paarabstand verengt die beiden Rangdomänen abhängig vom eigenen Winkel. Der volle feste Gewichtspilot hebt den Überschuss um 0,060758 auf -1,342975246; 165,973 Prozess-CPU-s, kein Fallabschluss. Die Sortierung verlangt eine gemeinsame physische Wandzahlüberdeckung; unabhängige kanonische Faltungen einzelner Quadrate werden hierfür nicht verwendet.

Eine ergänzende NUMERISCHE Bepreisung der tatsächlichen Kettenendpunkte (tangentialer Randabstand plus q statt lediglich h+q) bleibt bei beiden untersuchten Dualzeugen unter der Wandkappe T. F1: maximale Masse 4,181806<T; Burns-Fall: 4,430132<T. Deshalb wird dafür kein weiteres identisches Klassen-LP gestartet. Die Endpunktform folgt durch Summieren der bewiesenen Nachbarabstände; der Preis ist kein Beweis einer grundsätzlichen Wirkungslosigkeit.

**BEWIESEN:** `POLYNOMQUADRATE_BEWEIS.md` erlaubt die Addition beliebiger rationaler Quadrate affiner Formen zur gemeinsam ausgewerteten notwendigen Polynomsumme. Ein negativer voller Boxeinschluss bleibt ein gültiger Ausschluss. Die numerische Auswahl der Formen verlangt keine angenommenen Eigenwertvorzeichen. Ein begrenzter Pilot untersucht die offen gebliebenen breiten Burns-Boxen. Neue geschlossene Kartenzeugen und deren unabhängiger Replay sind noch OFFEN. G1 weiterhin 0/5; G2 für ganze Knoten und G3 OFFEN.

Der erste Quadratpolynom-Diagnosepilot erzielt keinen zusätzlichen Schluss über die gemeinsame Monomsumme hinaus. Vier der acht Boxen schließen schon durch deren Monomschranke, vier bleiben auch mit hinzugefügten Quadraten offen; 159,158 Prozess-CPU-s einschließlich 124,015 Quellreplay. Der erste Produktpilot schließt zusätzlich drei dieser vier offenen Boxen. Die vierte Suche war bei nur normierten Originalmultiplikatoren unbeschränkt; nach gemeinsamer Normierung aller Produktmultiplikatoren schließt auch dieser achte Kandidat rational. Der Normierungsfehler ist ein Suchproblem und wird nicht als geometrische Unmöglichkeit ausgegeben.

**VERIFIZIERT-EXAKT:** Die ersten sieben neuen breiten Blätter bestehen im vollständigen Quellbaum beide Replays: SHA-256 `828ce68db63cf8de7ff30ef3e2291dae5ad4e5be4646a3a7e8b48a8e6cc43b85`, 880 geschlossen / 246 offen. Der positive nichtnull Produktkontrollzeuge und alle fünf Negativkontrollen bestehen; Kontrollhash `4a47251fedc690abdd5ee4b67d0aa82faec9123c786521cab36cf025deb349b7`.

Der vollständige Produktpass auf allen 253 offenen Boxen erzeugt 188 neue rationale Schlüsse ohne weitere Teilung. 81 benötigen die neuen Produktbedingungen, 107 schließen bereits mit der gemeinsamen Monomsumme. Ergebnis 1061 geschlossen / 65 offen; 245,594 Prozess-CPU-s einschließlich Quellreplay. Der Python-Replay besteht, SHA-256 `9bc7678ed633b0445734ea148e1760af43e4dd58d7314cea6ac58e5fd8dc1418`, 169,687 Prozess-CPU-s. Unabhängiger JS-Replay läuft; die ganze Karte und G1 bleiben OFFEN. `POLYNOMPRODUKTE_BEWEIS.md` §4 erweitert die nächste Suchstufe um zwei nichtnegative Boxfaktoren; positive Normierung durch ihren aktuellen Radius verändert keine Geometriehypothese.

Der volle Rang-LP-Versuch endet am Solver-Zeitlimit, ohne Fallabschluss: 656,122 Prozess-CPU-s; letzter primärer Wert M=3,997950 ist nicht als aktuelles Optimum zugesichert. Die vollen Minima der zuletzt vorliegenden Gewichte ergeben Überschuss -7,488262 bei Kosten 244,790809. Der anfängliche feste Seed war wegen am Ende des alten Laufs noch ungelöster Platzierungszeilen nicht zulässig; die numerische Startnormierung wurde gegen alle übernommenen Normalzeilen neu berechnet. Beide Logs bleiben erhalten. Für diesen unveränderten Rang-LP folgt keine identische Wiederholung.

## 39. Klassenhypothesen der breiten Kachelkarte

**VERIFIZIERT-EXAKT:** Auch JS bestätigt den vollständigen ersten Produktpass, SHA-256 `9bc7678ed633b0445734ea148e1760af43e4dd58d7314cea6ac58e5fd8dc1418`, 1061 geschlossen / 65 offen. Die normierte Zweifaktor-Semantik besteht eine echte positive Kontrolle und sieben beschädigte Kontrollen, SHA-256 `0315434560c50563ff9f6169a16e4030277030a4fef89013b56b8d3e1a3dc9c5`. Ihr Pilot auf acht verbleibenden Boxen schließt keine weitere: rationale positive Obergrenzen zwischen 1,786e-7 und 1,283e-6; 183,261 Prozess-CPU-s einschließlich 167,282 Quellreplay. Daher wird nicht bloß eine identische höhere Produktstufe skaliert.

Die bisherigen Kachelkarten waren bewusst äußere volle Kachelfenster, enthielten jedoch noch nicht die tatsächlichen zugeordneten Klassenhypothesen. An Klassengrenzen vergrößert dies das Fenster erheblich. Ein neuer vollständiger rationaler Klassen-/Kachelschnitt berücksichtigt **alle** D4-Bilder, einschließlich beider zulässigen Winkelvorzeichen. Seine koordinatenweise äußere Vereinigungshülle bleibt eine gültige Überdeckung der jeweiligen Klassenbelegung. Im ersten Burns-Führer verkleinern sich insbesondere drei Positionradien von 0,058444 auf 0,009774 beziehungsweise 0,009109: Innenklasse 4, Innenklasse 10 und Hug-Slot 12. Diese Schnitte sind geometrische Klassenmitgliedschaft, keine Zensusannahme.

**BEWIESEN:** `KLASSEN_POSE_UEBERDECKUNG_BEWEIS.md` beschreibt die Überdeckung und die explizit bedingte neue Kartenbaumsemantik. Die 17 Slots besitzen genau die ursprünglichen Klassenanzahlen. Ein solcher Schluss verbietet die jeweilige gemeinsame Kachelbelegung; die vollständige globale Belegungsüberdeckung bleibt erforderlich.

**VERIFIZIERT-EXAKT:** Schnittdatei `charge_pose_grid_0_class_crop_cover.json`, Hash `0fe50b1738daa384187e9b95eb20194a91b3e11eb2e4a19a7bc98b999bda6245`. Python und unabhängig JS prüfen sämtliche D4-Schnitte und die äußeren Hüllen; beide verwerfen fehlendes Bild, falsche äußere Grenze, falsche Anzahl, falsche Klasse und falsches Winkelvorzeichen. JS bestätigt zudem die exakte Komposition mit dem neuen Karteninput, Hash `2124e4492047a9e7e6a6398b4915e702947a83ed4b0bc2bd57c3c15f2f210ed2`.

Ein frischer reiner Optionsbaum auf dem geschnittenen Fenster endet begrenzt mit 40 geschlossenen und 649 offenen Blättern, 28,939 Prozess-CPU-s. Diese Blattzahlen sind wegen anderer Baumstruktur nicht mit dem alten verfeinerten Baum zu vergleichen. Deshalb wird die vollständige Klassenhypothese jetzt unter den 65 noch offenen Blättern des bereits beidseitig geprüften Produktbaums eingesetzt. Die 1061 bisherigen Schlüsse bleiben unverändert als Ausschlüsse größerer Fenster gültig. Das neue Urteil lautet ausdrücklich `CLASS_RESTRICTED_LOCAL_CHART`; ein bedingter Klassensatz wird nicht als unbedingter Ausschluss aller Quadrate des Fensters ausgegeben.

**VERIFIZIERT-EXAKT:** Der ganze klasseneingeschränkte Restbaum besteht Python und JS, SHA-256 `1a2935d25faa7b0dc3d522073a226a0ea5970ca8f9f13bded4788c1afe2eb90b`, unverändert 1061 geschlossen / 65 offen. Beide Prüfer bestätigen eine echte Restriktions-/Leerknoten-Kontrolle mit Hash `c20584b04d51e4882f6dc8c0d7767286445b194f65d71abe4d7d6c1cddf570bf` und verwerfen fünf fehlende beziehungsweise falsche Hypothesen-/Leere-/Kachel-/Hüll-/Kindangaben. Der erste JS-Vollreplay scheiterte an der Übergabe unterschiedlicher rationaler Klassen zwischen zwei Modulen; die Werte werden nun ausdrücklich über ihre kanonischen rationalen Strings übertragen. Das Fehlerlog bleibt bewahrt.

**NUMERISCH, rationale Grenzen intern geprüft:** Der anschließende gemeinsame Monom-/Produktpass schließt sämtliche 65 Restzweige ohne weitere Teilung. Alle 65 Schlüsse kommen schon aus der gemeinsamen Monomsumme auf den korrekt klasseneingeschränkten Boxen. Gesamtbaum: **1126 geschlossen / 0 offen**, Suchaufwand 157,490 Prozess-CPU-s einschließlich Quellreplay. Datei `charge_pose_grid_0_class_product_sweep.json`; unabhängige Replays laufen.

**Reichweite:** Die geschlossene Karte verbietet die vollständige gemeinsame Klassen-Kachelbelegung des ersten Burns-Schatten-Testknotens. Sie ist noch nicht dessen vollständige globale Belegungsüberdeckung. Deshalb G1 weiterhin 0/5; G2 des örtlichen Gruppenzertifikats noch in Prüfung, Ganzknoten-G2 und G3 OFFEN. Der folgende Schritt ist, solche geometrisch bewiesenen Gruppenausschlüsse in die vollständige diskrete Klassen-Posezuordnung einzusetzen, unter Beibehaltung aller bislang möglichen Belegungen.

**VERIFIZIERT-EXAKT:** Beide unabhängigen Replays bestätigen nun die vollständig geschlossene breite, klasseneingeschränkte Burns-Karte `data/charge_pose_grid_0_class_product_sweep.json`: 17 Quadrate, 1126 geschlossene / 0 offene Blätter, SHA-256 `3a8b74f21ca484fae43c8bddb79e5a6126208c68c9c93c3a0f6eb33f5a009ccd`. Python-Replay 161,386 Prozess-CPU-s; JS bestätigt dieselbe Struktur und denselben Hash. Logs: `logs/charge_pose_grid_0_class_product_sweep_python.log` und `logs/charge_pose_grid_0_class_product_sweep_js.log`. Dies erfüllt die unabhängige örtliche Kartenprüfung, ausdrücklich noch nicht Ganzknoten-G2. G1 bleibt 0/5.

Der nächste Arbeitsschritt ersetzt die numerische Niedrigladungs-Kachelüberdeckung durch eine rationale vollständige Überdeckung. Dafür werden zunächst ganzzahlige Gewichte, gültige Bahnen und vollständige Klassenminima unabhängig geprüft, auch wenn diese Gewichte den Elternknoten allein nicht ausschließen. Ein positiver Minima-Audit ist kein Ausschlusszertifikat.

## 40. Rationale Niedrigladungsüberdeckung statt numerischer Kandidatenliste

**BEWIESEN:** `NIEDRIGLADUNGS_UEBERDECKUNG_BEWEIS.md` zeigt für jedes einzelne Klassenquadrat die notwendige obere Ladung Γ_i+δ mit δ=M−Σ n_i Γ_i. Strikt enthaltene Winkelkerne, vollständige Integer-Ereigniszerlegung, äußere Projektionsboxen, geschlossene Lagekacheln und eine lückenlose rationale Winkelüberdeckung erzeugen eine vollständige notwendige Klassen-Posebelegung. Weder diese Überdeckung noch ein Float-MIP ist bereits ein Ganzknotenausschluss.

**VERIFIZIERT-EXAKT:** Python bestätigt sämtliche Klassenminima des rationalisierten Ausgangsgewichts von Test 0, vollständige 622 Intervalle je Klasse, Budget 119999996936 bei Gewichtsskala 10^9, Σ nΓ=119816375165, verbleibende Lücke +0,183621771. Zertifikat `certs/charge_grid_0_weights.json`, SHA-256 `4716f2863f6cfabf8c5c4a6ad3634eeed32e151c70e73e4b0452676a17a383a3`. Status `PASS_EXACT_CLASS_MINIMA`, **excluded=false**. Der unabhängige vollständige JS-Minima-Audit läuft noch.

**VERIFIZIERT-EXAKT, nur Teilintervalle:** Drei Intervalle je Klasse (0,300,621) ergeben 4736 Klassen-Posekacheln. Python-Erzeuger und unabhängiger JS-BigInt-Replay stimmen exakt in jeder Kachel und Mindestladung überein, SHA-256 `00b1f83101c5c073e2fd81d4176ddc79a680edf7f67d82f63612b34898b599d2`. Dies ist eine Semantikkontrolle; der Erzeuger kennzeichnet die fehlende volle Winkelkette ausdrücklich. Die ursprünglichen Fehlerlogs bleiben erhalten: Zuerst fehlte der Minima-Audit noch; danach unterschieden sich die beiden äußeren Hüllen (überflüssige Ereignisse außerhalb der Klassenprojektion und gerundeter Hüllenradius). Der neue JS-Replay implementiert nun unabhängig dieselbe exakte Hüllensemantik.

**OFFEN:** Vollständige Überdeckung wird erzeugt; anschließender unabhängiger Replay und globale Belegungsüberdeckung. G1 0/5, Ganzknoten-G2 und G3 OFFEN.

**VERIFIZIERT-EXAKT:** Die volle rationale Niedrigladungsüberdeckung von Test 0 besteht nun Python-Replay und unabhängigen JS-BigInt-Replay. Datei `data/charge_grid_0_exact_full.json`, SHA-256 `8eec594fe71680fc0730b26d33e9352e2afc61cf871799c579b5b64ccffb3d22`: **14840 Klassen-Posekacheln**, sämtliche 622 Intervalle je Klasse. Klassenmengen: corner 408, hugL 952, mid 2576, int.ring 6648, int.core.ring 4256. Python-Erzeuger 410,467 Prozess-CPU-s; separater Python-Replay 432,614 Prozess-CPU-s; JS-Replay 903,666 s Wanduhr laut Prüfer. Jede Mindestladung und jede Kachel stimmt exakt überein. Dies ist eine vollständige notwendige Überdeckung, noch kein Ganzknotenausschluss.

## 41. Verbreiterte analytische Nichtanker-Wandkapazität

**BEWIESEN:** `WAND_INNENKAPAZITAET_BEWEIS.md` erweitert den Marker-/Potentialbeweis auf sämtliche Nichtanker. Bei c+h=4 und D∈[6/5,5/4] liegen ihre offenen Potentialintervalle im inneren Wandintervall [s,T−s]. Somit Σ 2q_D≤T−2s; als uniforme Folge höchstens drei Nichtanker pro Streifen. Zusätzlich gilt **höchstens zwei Nichtanker je Wand bis Zentrumstiefe 24/25**. Der neue Satz gilt auch für wandnahe Innenquadrate und benötigt keine Referenzpackung. Drei solche Quadrate hätten Spanne >47/25, aber verfügbar ist nur <T−2s−4/5.

**VERIFIZIERT-EXAKT:** `data/wall_inner_capacity.json`, SHA-256 `37855debb6d75b7746c851414c955e8045fb962d6caf8b93a486995c9a4dbb14`. Python und JS prüfen unabhängig die rationale Untergrenze q_(24/25)>47/100 mit 32 lückenlosen Bernsteinintervallen über [0,20711/50000], die schon geprüften Potential-/Anker-Abhängigkeiten und die strikt positive Widerspruchsreserve **4469904395449/10^15**. Beide verwerfen sechs Manipulationen (Tiefe, q-Untergrenze, fehlendes Intervall, Reserve, Ankerzahl, inneres Budget).

**NUMERISCH:** Eine Bepreisung am vorhandenen endlichen Dualsupport ergibt keinen positiven Preis. Deshalb wurde kein identischer Ladungs-LP gestartet. Die Ausgangslücken bleiben hier unneuoptimiert.

| Testknoten | Ausgangslücke | Masse / Kappe 8 im Streifen 0,96 | inneres Potential bei D=1,2: Masse / Kappe | ganzer Knoten geschlossen? |
|---|---:|---:|---:|---|
| f10_c3 r.2.4.3 | +0,183621 | 6,893917 / 8 | 6,964014 / 10,702120 | nein |
| f10_c3 r.1.5 | +0,125550 | 6,936942 / 8 | 7,093940 / 10,702120 | nein |
| f9_c4 r.0.5.3.1 | +0,109732 | 6,905286 / 8 | 7,377106 / 10,702120 | nein |
| f10_c3 r.0.5 | +0,124795 | nicht anwendbar: nur drei Anker | nicht anwendbar | OFFEN |
| f10_c2 r.4.4.3 | +0,102877 | 7,003611 / 8 | 6,824744 / 10,702120 | nein |

Bepreisung aller fünf Tests: 0,245 Prozess-CPU-s. Sie ist nur ein Preisdiagnostikum, kein vollständiger neuoptimierter Pilot und keine G1-Erfüllung. G1 0/5, Ganzknoten-G2 und G3 OFFEN. Die neue Kapazität kann geometrische Belegungen abschneiden; auf dem bisherigen Level-1-Zeugen ist sie nicht unmittelbar aktiv.

## 42. Gemeinsame Posebelegung und Gruppenüberdeckung

**BEWIESEN:** `GEMEINSAME_HUG_ZUORDNUNG_BEWEIS.md` begründet die gemeinsame Fixierung des einzigen Hug-L-Quadrats, drei übrige physische Ecken, korrekte Mid-Endgrenzen und D4-transformierte geometrische Gruppenverbote. Die registrierte exakt geschlossene Burns-Karte wird samt Hash und rationalem Kachel-/Root-Inklusionstest verwendet.

**NUMERISCH:** Der erste vollständige Zuordnungspilot reduziert 14840 auf 13524 Variablen und erzeugt 20091186 sichere Float-Paarkonflikte. 4000 ausgewählte Cliquen decken 9397817 Kanten ab. Sowohl dichtes Wurzel-LP als auch MIP erreichen ihre Grenzen ohne Schluss; gesamter Pilot 454,085 Prozess-CPU-s, null Integer-Suchknoten, keine vollständige Belegung gefunden. Das ist **kein** Unzulässigkeitsbeweis.

Die anschließende aktive Cliquenauswahl löst zehn dünne LPs optimal in zusammen 25,569 Prozess-CPU-s. 853 tatsächlich verletzte Cliquen werden aufgenommen; zwölf neue analytische Wandzeilen bleiben enthalten. Der letzte Zielfunktionswert ca. 1,54·10^−7 liegt weit unter dem zulässigen Ladungsüberschuss 0,183621771. Der Baum bleibt offen; eine früh abgebrochene Cliquenauswahl darf nicht als vollständiges LP-Prüfergebnis bezeichnet werden.

**NUMERISCH:** Die vollständige Ein-Koordinaten-Nachbarschaft der registrierten Burns-Belegung umfasst 767 andere diskrete Belegungen. Sie erfüllen sämtliche vorhandenen linearen Zeilen, die zwölf neuen analytischen Wandzeilen und alle zwanzig Millionen gespeicherten Float-Paarkonflikte; das sind keine tatsächlichen Packungen. Die größte Gruppe variiert ein Kernquadrat (Label 1) in 158 Nachbarposen, einschließlich sämtlicher 18 Winkelkacheln. Ein geometrischer Gruppenpilot deckt diese 158 und die ursprüngliche Belegung gemeinsam durch eine rationale äußere Box ab. Ihr Klassen-/Boxschnitt besteht beide unabhängigen Kompositionsprüfungen; der vollständige geometrische Ausschluss dieser Gruppe läuft noch.

**Reichweite:** Auch eine vollständig geschlossene Nachbargruppe schließt noch nicht alle Belegungen eines Testknotens. Ziel bleibt eine vollständige globale Gruppenüberdeckung; G1 weiterhin 0/5.

## 43. Exakte Zählsemantik und räumlich gebundene Ladungsgruppen

**BEWIESEN:** `MEHRPOSE_GRUPPENBLATT_BEWEIS.md` ergänzt die notwendige Kapazität-eins-Bedingung der siebzehn Slotgruppen. Aus den in jedem Quadrat enthaltenen offenen Kreisscheiben mit Radius 1/2 folgt Zentrumsabstand mindestens eins. Eine Slotbox mit Durchmesserquadrat <1 trägt deshalb höchstens ein Quadrat. Zusammen mit paarweise disjunkten endlichen Selektoren rechtfertigt dies die Gruppen-Zählzeile ≤16. Ein bloßer geometrischer Ausschluss von je einem Quadrat pro Slot hätte diese Zeile ohne Kapazitätsvoraussetzung nicht gerechtfertigt.

**VERIFIZIERT-EXAKT:** Das erste geometrische Gruppenpaket besteht Python und JS, `data/charge_grid_0_baseline_group.json`, SHA-256 `6620f9a1c4493d08ce5a28a4ec847243d2a3468d5f6cd3462a58bcf3b16d1397`. Es bindet die vollständig geschlossene breite Burns-Karte, deren Klassenhypothesen, siebzehn disjunkte Pose-Selektoren und die rationalen Durchmesserprüfungen. Python-Replay 150,201 Prozess-CPU-s. Beide Prüfer verwerfen sieben Kontrollen: falsche Kappe, falscher Durchmesser, doppelter Selektor, Kachel außerhalb der Slotbox, leerer Slot, falsche Klasse und eine echte korrekt zusammengesetzte **offene** Karte.

**NUMERISCH, kein Abschluss:** Der geometrische Pilot für die 159er-Kerngruppe endet mit 253 geschlossenen / 762 offenen Blättern, 1200,266 Prozess-CPU-s; 1762 Verkleinerungen, 956 Boxteilungen und 41 Optionsteilungen. Die vollständigen Replays dieses offenen Folgezustands werden nicht als abgeschlossener Gruppennachweis behauptet. Der beidseitig geprüfte Anfangszustand besitzt 0 geschlossen / 2 offen. Eine identische größere Geometriesuche wurde nicht gestartet.

**BEWIESEN:** `MEHRPOSE_LADUNGSBLATT_BEWEIS.md` verwendet die vollständige Ladungssumme der siebzehn räumlich gebundenen Slots. Negative Halbwinkel werden ausschließlich zur Auswertung der D4-invarianten Einzelladung gespiegelt. Für einen Slot mit beiden Vorzeichen ist seine Untergrenze das Minimum der beiden Stückminima, nicht deren Summe. Ein gewöhnlicher Minima-Audit über achtzehn Stücke mit Nullprofil wird mit der geometrisch hergeleiteten siebzehnfachen Summe zusammengesetzt.

**NUMERISCH:** Der vorhandene Elternzeuge hat auf der breiten Kerngruppe noch Überschuss −0,162128. Eine Neuoptimierung auf 782 zuvor aktiven Ladungsbahnen schließt sie nach 22 Schnittschritten: volle Stück-/Winkelminima ergeben **ΣΓ−M=+0,400000** bei Budget 240; insgesamt 57,150 Prozess-CPU-s einschließlich Anfangsbepreisung. Alle sechzehn übrigen Kacheln bleiben breit, das Kernquadrat ist über sämtliche Neigungen frei. Es wird kein Zensuspunkt als tatsächliche Stellung vorausgesetzt.

**VERIFIZIERT-EXAKT, Python; unabhängiger JS-Replay noch OFFEN:** `data/charge_grid_0_group_label1_charge_exact.json`, SHA-256 `148e150dcb0e04d1f3cbd992a3ef8096883e93e43c3bb8affc63f228aee99d7c`. Rationale Gewichte haben Budget 239999999860; die siebzehn Gruppenminima summieren sich zu 240399999852, strikte Reserve **399999992** bei Skala 10^9. Python prüft alle 18 vollständigen Winkelketten, Klassen-/Boxhypothesen, alternative Vorzeichenstücke, endliche Selektoren und die Kapazitätskomposition; 26,146 Prozess-CPU-s. Die 17 Gruppen enthalten zusammen 175 Pose-Selektoren und überdecken die 159 registrierten Belegungen. Nach vollständiger unabhängiger Prüfung liefert der Zeuge eine gültige gemeinsame Zählzeile; noch kein Ganzknotenausschluss.

| Testknoten | Ausgangslücke | Ergebnis dieses Gruppenansatzes | ganzer Testknoten geschlossen? | Aufwand |
|---|---:|---|---|---:|
| f10_c3 r.2.4.3 | +0,183621 | Kerngruppe im vollen Float-Test ausgeschlossen; Python exakt +0,399999992 | nein | LP 57,150 CPU-s; Python 26,146 CPU-s |
| f10_c3 r.1.5 | +0,125550 | dieser neue Gruppen-LP noch nicht gerechnet | nein | — |
| f9_c4 r.0.5.3.1 | +0,109732 | dieser neue Gruppen-LP noch nicht gerechnet | nein | — |
| f10_c3 r.0.5 | +0,124795 | dieser neue Gruppen-LP noch nicht gerechnet | nein | — |
| f10_c2 r.4.4.3 | +0,102877 | dieser neue Gruppen-LP noch nicht gerechnet | nein | — |

**Gates:** G1 weiterhin 0/5. G2 des räumlichen Ladungsgruppenpakets teilweise geprüft; Ganzknoten-G2 und G3 OFFEN. Für Lean genügen neben den bestehenden Ladungsminima die rationale D4-Stückkomposition, Minimum alternativer Stücke und Kapazität-eins-Satz. Der nächste Pilot prüft, welche Slots durch ihre vollständige ursprüngliche Klasse ersetzt werden können, und ob der neue Zeuge als zusätzliche globale Ladungszeile wirkt.

**VERIFIZIERT-EXAKT:** Auch der unabhängige JS-Replay bestätigt das 175-Selektoren-Ladungsgruppenpaket mit exakt denselben achtzehn Stückminima und derselben Reserve 399999992. Komponenten-Replay 374,741 s Wanduhr laut Prüfer. Beide Prüfer verwerfen acht beschädigte Gruppen-/Stück-/Profil-/Budget-Kontrollen (`data/pose_charge_group_controls.json`).

**BEWIESEN:** `MEHRPOSE_LADUNGSBLATT_BEWEIS.md` §Teilmuster erlaubt freie Restklassen. Bei m festen Slotgruppen wird deren vollständige gemeinsame Besetzung mittels ihrer Gruppenminima und der ursprünglichen Restklassenminima ausgeschlossen; die gültige Zählkappe lautet m−1. Für freie Klassen werden weder örtliche Boxen noch Kapazität eins vorausgesetzt. Identische vollständige Restklassendomänen benutzen ein gemeinsames geprüftes Minimum, mit ihrer tatsächlichen Anzahl in der siebzehnfachen Summe.

**VERIFIZIERT-EXAKT, Python:** Bereits ohne neue Gewichte bleiben sämtliche drei Eckquadrate räumlich und in der Neigung frei. `data/charge_grid_0_skeleton14_exact.json`, SHA-256 `14374087163dfbcfe50ab7d8242b56b0375b7c615a424894935c45390e5eaa65`: 14 feste Gruppen, 172 Selektoren, gültige Kappe 13; Reserve unverändert 399999992. Python 25,923 CPU-s; unabhängiger JS-Replay der neuen Teilmustersemantik ausstehend.

**NUMERISCH:** Der nächste Pilot gibt darüber hinaus drei Mid-Slots vollständig frei (Labels 9,15,16). Auf den verbleibenden elf räumlichen Gruppen schließt eine Neuoptimierung erneut mit voller Reserve +0,4, Budget 600; 125,448 CPU-s einschließlich vollständiger Anfangsbepreisung. Ein sekundärer kostenminimaler Zeuge benötigt nur Budget 16,987763 und hat nach vollständigen Winkel-/Stückminima Reserve +0,044995; 44,512 CPU-s. Die abgetastete primäre Kappe allein wird ausdrücklich nicht als Ausschluss benutzt. Exakte Teilmusterprüfungen laufen; globale Überdeckung weiterhin OFFEN.

**VERIFIZIERT-EXAKT:** Die Freigabe des bisher variablen Kernslots gelingt bereits mit dem elfgruppen-Zeugen. Damit bleiben nur **zehn** feste Nichtanker-/Hug-Poseboxen; alle drei Eckquadrate, drei Mid-Quadrate und ein Kernquadrat sind vollständig in Lage und Winkel innerhalb ihrer ursprünglichen Klassen frei. `data/charge_grid_0_skeleton10_exact.json`, SHA-256 `76acd5597145ad61024cddab9b3877ac9bbcc9ff5b369b56ac050fb45195fa0c`. Python und JS bestätigen exakt dieselben dreizehn Stückminima, ΣΓ=600057142686 gegenüber M=599999999836, Reserve **57142850** bei Skala 10^9. Gültige Zählkappe über die zehn festen Selektoren: **9**. Python 26,607 CPU-s; JS 380,884 s Wanduhr laut Prüfer. Dies ist eine wesentlich breitere bedingte Musteraussage, weiterhin kein ganzer Testknoten.

Die sparsame JS-Koordinatenberechnung besteht eine vollständige Gleichheitskontrolle aller achtzehn ursprünglichen Stückminima, Budgets und Zertifikathashes, bringt aber keinen gemessenen Geschwindigkeitsgewinn (392,863 gegenüber 374,741 s laut Prüfern). Der unabhängige Teilmusterreplay bleibt deshalb beim ursprünglichen JS-Prüfer.

**OFFEN:** Ein neuer Pilot bildet die vollständige endliche Ein-Koordinaten-Nachbarschaft in winkelabhängige Lagegruppen ab. Räumliche Hüllen werden nur je Winkelband gebildet; ihre Kopplung wird in der Stückvereinigung erhalten. Die Lade- und Winkelfeldfehler des ersten Aufrufs wurden vor jedem mathematischen Ergebnis behoben; Fehlerlog bleibt erhalten. Eine gemeinsame Ausschlussbehauptung für diese breitere Nachbarumgebung fehlt noch. G1 unverändert 0/5.

**NUMERISCH:** Das beidseitig verifizierte Zehn-Boxen-Teilmuster wurde in die gesamte gemeinsame Posezuordnung eingesetzt (`data/charge_grid_0_skeleton10_common.json`). Es verbietet 292 der 767 zuvor vollständig registrierten Ein-Koordinaten-Nachbarbelegungen; **475 bleiben übrig**. Zehn aktive LP-Schritte fügen 766 verletzte Cliquen hinzu und schließen die Separation gegenüber allen 4000 gespeicherten Cliquen ab. Letzter Wert 1,5296·10^−7, weit unter der ursprünglichen Ladungslücke 0,183621771. Ein diskretes Modell mit exakt dieser Musterzeile findet aus einem zulässigen Float-Graphnachbarn eine notwendige Belegung mit 17 Variablen, null gespeicherten Paarkonflikten; keine tatsächliche Packung. Gesamter Pilot 45,868 CPU-s. Das Modell ist weiterhin offen, G1 0/5.

**BEWIESEN:** `WINKELGEKOPPELTE_POSEGRUPPEN_BEWEIS.md` rechtfertigt die vollständige endliche bandweise Stückvereinigung. Lagehüllen werden getrennt je Winkelband gebildet; sämtliche D4-Klassenschnitte bleiben enthalten. Die numerische Intervallnetz-Auswertung erweitert die Bandgrenzen konservativ. Der endgültige Prüfer muss jede rational hergeleitete Stückkette neu auswerten.

**NUMERISCH:** Die gemeinsame Vergrößerung aller festen Gruppen auf ihre vollständigen Ein-Koordinaten-Nachbarlisten endet begrenzt offen: M=1,056837 bei need=1; volle Stückminima ergeben ΣΓ−M_budget=−0,057111, 511,428 CPU-s einschließlich Abschlussbepreisung. Eine identische größere Wiederholung folgt nicht. Die gezielte erste Ringgruppe (Label 0, sämtliche 32 Posen) schließt dagegen vollständig im Float-Ladungstest: M=0,757956 bei need=1, volle Ladungsreserve +0,242044; 86,333 CPU-s. Sieben Quadrate bleiben weiterhin in ihren ganzen ursprünglichen Klassen frei. Der erste ganze Neun-Gruppen-Pool wird begrenzt berechnet; dessen Ergebnis und unabhängige Stückreplays sind noch OFFEN. G1 unverändert 0/5.

**VERIFIZIERT-EXAKT, Python; JS-Replay ausstehend:** Die erste bandgekoppelte Gruppenvergrößerung besteht den rationalen Minima- und Kompositionsreplay: `data/charge_grid_0_grow0_exact.json`, SHA-256 `d18d99043ddd71c911802465f95a5a098afbb93ddc2bf71b2bf8c52116c3c73b`. Zehn feste Gruppen enthalten 41 Selektoren, davon 32 Varianten des ersten Ringquadrats; sieben Restquadrate sind vollständig frei. Alle 21 hergeleiteten Stückketten ergeben ΣΓ=600242043450 gegenüber Budget 599999999668, Reserve **242043782** bei Skala 10^9. Python 41,612 CPU-s. Neue Blattdefinition und Beweis stehen in `WINKELGEKOPPELTE_POSEGRUPPEN_BEWEIS.md`. Ein vollständiger globaler Poolabschluss ist weiterhin OFFEN.

## 44. Endlicher Nachbarpool und gekoppelte Poseauswahl

Stand nach `date`: 03.10.2026, 16:34:55 CEST. Ausschließlich eigene Mac-Prozesse, keine Serverarbeit.

**VERIFIZIERT-EXAKT:** Auch JS bestätigt die erste bandgekoppelte Gruppenvergrößerung und denselben Hash, alle 21 Stückminima, Budget und Reserve 242043782. JS-Wanduhr laut Prüfer 509,090 s. Beide Prüfer verwerfen sieben beschädigte Band-/Stück-/Restklassen-/Kappenangaben (`data/pose_band_pattern_controls.json`).

**NUMERISCH:** Alle zehn einzelnen Gruppenvergrößerungen schließen im vollständigen Winkel-/Stück-Ladungstest. Die sieben Restquadrate bleiben stets in ihren ganzen ursprünglichen Klassen frei. Die Gruppe Label 12 braucht keine Neuoptimierung; der vorhandene elfgruppen-Zeuge genügt.

| vergrößertes Label | Poseoptionen der vergrößerten Gruppe | volle Reserve ΣΓ−M | Prozess-CPU-s | exakt unabhängig geprüft? |
|---|---:|---:|---:|---|
| 0 | 32 | +0,242044 | 86,333 | Python und JS PASS |
| 2 | 75 | +0,312470 | 75,066 | Python PASS; JS läuft |
| 3 | 33 | +0,118722 | 141,554 | in eigener Prüfkette |
| 4 | 55 | +0,095217 | 174,000 | in eigener Prüfkette |
| 5 | 60 | +0,257189 | 82,146 | in eigener Prüfkette |
| 10 | 53 | +0,297931 | 72,067 | in eigener Prüfkette |
| 11 | 48 | +0,298486 | 86,308 | in eigener Prüfkette |
| 12 | 5 | +0,057143 | 4,523 | in eigener Prüfkette |
| 13 | 73 | +0,250803 | 78,118 | in eigener Prüfkette |
| 14 | 51 | +0,226994 | 102,210 | in eigener Prüfkette |

Gesamte Float-Piloten 902,323 Prozess-CPU-s. Die bekannte Ein-Koordinaten-Liste umfasst 767 andere Belegungen. Bei Veränderung eines freien Labels greift das vorhandene Zehn-Slot-Muster; bei Veränderung eines festen Labels greift dessen vergrößerte Gruppe. Ein separater endlicher Mengenüberdeckungsprüfer muss dies anhand der registrierten Selektoren bestätigen. **Diese Liste ist keine vollständige globale Belegungsüberdeckung.** Mehrere gleichzeitige Änderungen und andere räumliche Muster bleiben möglich.

| Testknoten | Ausgangslücke | Ergebnis dieses Ansatzes | ganzer Testknoten geschlossen? |
|---|---:|---|---|
| f10_c3 r.2.4.3 | +0,183621 | zehn Nachbargruppen NUMERISCH geschlossen; erste auch Python/JS exakt | nein |
| f10_c3 r.1.5 | +0,125550 | gemeinsame Pose-/Nachbargruppenmethode noch nicht getestet | nein |
| f9_c4 r.0.5.3.1 | +0,109732 | gemeinsame Pose-/Nachbargruppenmethode noch nicht getestet | nein |
| f10_c3 r.0.5 | +0,124795 | gemeinsame Pose-/Nachbargruppenmethode noch nicht getestet | nein |
| f10_c2 r.4.4.3 | +0,102877 | gemeinsame Pose-/Nachbargruppenmethode noch nicht getestet | nein |

**Gates:** G1 0/5. Exakte bedingte Musterblätter sind vorhanden; Ganzknoten-G2 und G3 OFFEN. Für Lean bleibt die neue Semantik endliche Stückminima plus rationale Kapazität-eins- und Restklassenkomposition; eine vollständige Poolüberdeckung benötigt zusätzlich eine vollständige zugelassene Belegungsmenge.

**Ausführlicher nächster Arbeitsplan:**

1. Die neun restlichen Gruppen nacheinander exportieren, rational im Python-Prüfer und unabhängig im JS-Prüfer prüfen. Jede Komponente bindet Quellklassen, vollständige Winkelketten und SHA-256. Anschließend eine rein endliche ganzzahlige Selektorüberdeckung der Ausgangsbelegung und 767 registrierten Nachbarn prüfen. Dieser Schritt rechtfertigt nur den abgegrenzten Nachbarpool.
2. Für die gemeinsame Vergrößerung aller zehn Gruppen jede Pose einzeln mit ihrem ganzen Winkelband bepreisen. Die bisherigen bandweisen räumlichen Hüllen dürfen größere Mengen enthalten als die endliche Posevereinigung. Der neue Pilot ermittelt diesen Genauigkeitsverlust. Ein Float-LP mit genau einer Pose pro Gruppe und sicheren Float-Paarkonflikten liefert die erste Schranke; nur falls erforderlich folgt ein begrenztes Integer-Modell. Die sieben freien Restquadrate erhalten ausschließlich ihre ursprünglichen Klassenminima. Numerische Poolzeilen bleiben ausdrücklich NUMERISCH bis zum Abschluss aller exakten Komponenten.
3. Die globale rationale Ladungsüberdeckung verfeinern: Niedrigladungs-Ereigniszellen nur dann zu einem Lauf zusammenfassen, wenn ihre ganzzahligen Ladungen im selben ganzzahligen Bucket liegen. Jeder Lauf trägt weiterhin sein echtes Minimum, keine gerundete Ladung. Die vollständige globale Winkelkette erneut erzeugen und unabhängig prüfen. Der exakte Gültigkeitsbeweis steht in `NIEDRIGLADUNGS_UEBERDECKUNG_BEWEIS.md`; dies verändert keine geometrische Prämisse.
4. Die feinere Überdeckung in die ganze gemeinsame Posezuordnung einsetzen: nicht mehr überdeckte Variablen auf null setzen, stärkere notwendige Ladungszeile hinzufügen, alle exakt registrierten Gruppenverbote aufnehmen. Die vorhandenen äußeren Posedomänen und Paarkonflikte bleiben als konservative Relaxation gültig. Erst eine vollständige numerische Unzulässigkeit dieser Relaxation könnte G1 für Test 0 liefern; eine offene Belegung ist nur ein Diagnoseziel für den nächsten geometrischen Musterausschluss.
5. Ein erfolgreiches vollständiges Verfahren auf die übrigen vier Tests übertragen, mit deren eigenen Klassen- und Symmetriehypothesen. Test 3 hat nur drei Anker; der Vieranker-Satz darf dort nicht verwendet werden. Erst nach mindestens drei vollständigen Abschlüssen, darunter Burns-Schatten, G2-Teilbäume und G3-Hochrechnung erstellen. Es wird keine bedingte Musteraussage als vollständiger Test- oder Wurzelausschluss übergeben.

**VERIFIZIERT-EXAKT, Teilintervalle:** Die Bucket-Zerlegung mit Bucketbreite 10^6 bei Gewichtsskala 10^9 besteht den unabhängigen JS-BigInt-Replay auf den drei Kontrollintervallen jeder Klasse, `data/charge_grid_0_buckets_sample.json`, SHA-256 `c48643928daa024ad76da079f4a263b742a9dbf5ad6b46c9d2da16e740c22dcd`. 4536 Kacheln gegenüber zuvor 4736, davon 3272 mit stärkerer Unterladung; Erzeuger 28,259 CPU-s, JS-Replay 15,819 s laut Prüfer. Die vollständige Winkelkettenüberdeckung wird separat erzeugt. Die Kontrollintervalle allein liefern ausdrücklich keine globale Überdeckung.

## 45. Gemeinsame Restquadrate, Zwangsgruppen und zusätzliche Gewichtspools

**NUMERISCH:** `data/charge_grid_0_local_choices.json` hält alle 485 Poseoptionen der zehn festen Nachbargruppen getrennt. Sieben Restquadrate werden noch durch ihre ursprünglichen Klassenminima ersetzt. 7778 Float-Paarkonflikte und zehn numerische Musterzeilen ändern das offene Ergebnis kaum: Minimum 153,861476 gegenüber Restbudget 153,918559, fehlende Reserve **−0,057083**. LP und Integer-Minimum stimmen überein; 120,476 CPU-s. Die räumlichen Bandhüllen erklären in diesem Fenster also kaum die Lücke. Eine vollständige geometrische Restzuordnung bleibt erforderlich.

**BEWIESEN:** `ZWANGSGRUPPEN_KOMPATIBILITAET_BEWEIS.md` zeigt für eine zwangsläufig besetzte Gruppe G mit Anzahl q und eine Pose j die notwendige Zeile Σ_(v∈G, v unverträglich mit j) x_v+q x_j≤q. Bei q=1 darf eine Pose verworfen werden, wenn sie mit allen verbliebenen Gruppenposen unverträglich ist. Im bedingten Fenster gibt es 14 solche Gruppen: zehn feste Slots, drei übrige physische Ecken und das übrige Kernquadrat. Im ganzen Burns-Knoten sind nur die drei physischen Eckgruppen und die gesamte Hug-Klasse auf diese Weise zwangsläufig einzeln besetzt.

**NUMERISCH:** Die ausdrückliche Restzuordnung ohne Gruppenkopplung bleibt offen: 7198 aktive Variablen, acht vollständig separierte LP-Schritte, 613 zusätzliche Cliquen, fünf Integer-Kandidaten mit jeweils 6–12 noch fehlenden Paarkonflikten; 18,526 CPU-s (`charge_grid_0_local_window_common.json`). Der Gruppenkopplungspilot verwirft **5503 Variablen** in zwei Pässen, behält 1695 und fügt 4004 Zeilen mit 136509 Einträgen hinzu. Drei LP-Schritte separieren sämtliche gespeicherten 4000 Cliquen; eine Integer-Belegung erfüllt auch alle gespeicherten Paarkonflikte. Gesamt 30,999 CPU-s (`charge_grid_0_local_window_links.json`). Das ist eine notwendige diskrete Modellbelegung, keine tatsächliche Packung und kein Fenster- oder Knotenausschluss.

**NUMERISCH:** Eine neue Ladungsoptimierung schließt die zehn festen Posen dieses Mehr-Koordinaten-Kandidaten, während alle sieben Restquadrate in ihren ursprünglichen Klassen frei bleiben: `charge_grid_0_window_candidate0_free7.json`, volle Reserve **+0,329142245** bei Budget 600; 108,745 CPU-s. Die intern berichtete Reserve +0,000548570 ist auf das Budget normiert; sie bedeutet dieselbe unnormierte Reserve 600·0,000548570. Beide Werte dürfen nicht als verschiedene Gewinne ausgegeben werden. Das zweite Gewicht kostet auf der ganzen 485er-Optionsliste noch zu wenig: Minimum 151,559185 gegenüber Restbudget 165,327722, 25,036 CPU-s für die Bepreisung. Die Kombination beider Gewichtzeilen bleibt als LP offen; begrenztes MIP ohne neue ganze Belegung, insgesamt 32,255 CPU-s (`charge_grid_0_local_window_twocharges.json`).

**BEWIESEN:** `TEILWEISE_POSE_LADUNGSZEILE_BEWEIS.md` erlaubt die globale notwendige Zeile Σ_(v∈P) max(0,g_v−Γ_(i(v))) x_v≤M−Σ n_i Γ_i für eine beliebige teilweise bepreiste Posemenge P. Alle nicht bepreisten Posen behalten ihre vollständigen ursprünglichen Klassenminima. Sie benötigt keine vollständige Besetzung eines örtlichen Fensters. Mehrere Gewichte liefern mehrere gleichzeitig notwendige Zeilen über dieselbe gemeinsame Posezuweisung.

**NUMERISCH:** Die fehlenden beiden ursprünglichen Klassenminima des zweiten Gewichts wurden ergänzt, 3,900 CPU-s: Γ=(143,137269; 80,798891; 1; 1; 2,260472), globales Zusatzbudget 73,007888. Im ganzen Poseknoten verwendet der Pilot beide Gewichtzeilen, alle numerisch geschlossenen Muster, vier globale Zwangsgruppen und die neuen Wandzeilen. Vier Gruppen verwerfen 704 Variablen und liefern 4301 Kopplungszeilen. Das vollständig separierte LP bleibt offen, Zielfunktionswert 1,589·10^−7; fünf ganze notwendige Belegungen verletzen jeweils 8–14 noch nicht aufgenommene Float-Paarkonflikte. Aufwand 223,374 CPU-s (`charge_grid_0_global_twocharges_links.json`). Es wird kein solcher Kandidat als vollständige graphverträgliche Belegung ausgegeben. Ein folgender begrenzter Pilot separiert aus diesen Verletzungen größere nachweisbare Graphcliquen. Dessen Ergebnis ist noch OFFEN.

**NUMERISCH, endliche Mengenüberdeckung:** `charge_grid_0_listed_pool_numerical.json` bestätigt exakt als Mengenrechnung die Abdeckung aller **768** ausdrücklich gelisteten Belegungen (Ausgangsbelegung plus 767 Nachbarn) durch elf Muster. Zuweisung auf erstes ausschließendes Muster: 293,31,74,32,54,59,52,47,4,72,50. Die globale Vollständigkeit dieser Liste wird ausdrücklich verneint. Die exakte Komponentenprüfung läuft weiterhin sequenziell; sechs der zehn vergrößerten Gruppen sind inzwischen in beiden Prüfern bestätigt.

**Weiterer geometrischer Schritt:** Die bestehenden unabhängig geprüften Eckabstandstabellen sind stärker als die bisherige konstante Modellschranke 1,499. `refine_pose_ends.py` schneidet jede physische Mid-Pose mit dem kleinsten für ihr ganzes Neigungsband garantierten Eckradius. An der Hug-Ecke benutzt es stattdessen das bewiesene innere Markerbudget s+q_(6/5). Bei besetzten Enden wird das Maximum beider gültigen Schranken eingesetzt. Erst danach werden neue Float-Paarkonflikte erzeugt. Es wird kein früherer unveränderter Klassen-LP neu gestartet; hier ändern sich die tatsächlichen gemeinsamen Lageboxen und der Paargraph. Neue Endverengungen und Graphresultate bleiben bis zur unabhängigen Kompositionsprüfung NUMERISCH.

| Testknoten | Ausgangslücke | ganzer Knoten nach diesen Piloten geschlossen? | vollständig gemessenes Ergebnis |
|---|---:|---|---|
| f10_c3 r.2.4.3 | +0,183621 | nein | gemeinsame Modelle offen; neuer örtlicher Zeuge +0,329142 |
| f10_c3 r.1.5 | +0,125550 | nein | dieser gekoppelte Posepool noch nicht übertragen |
| f9_c4 r.0.5.3.1 | +0,109732 | nein | dieser gekoppelte Posepool noch nicht übertragen |
| f10_c3 r.0.5 | +0,124795 | nein | dieser gekoppelte Posepool noch nicht übertragen |
| f10_c2 r.4.4.3 | +0,102877 | nein | dieser gekoppelte Posepool noch nicht übertragen |

G1 weiterhin 0/5; Ganzknoten-G2 und G3 OFFEN. Für Lean sind die neuen Ladungs-/Gruppenzeilen elementare endliche Summenfolgen, ihre konkreten Minima und Konflikte brauchen die jeweiligen exakten Komponenten. Ein Float-Integer-Abschluss würde darüber hinaus ein unabhängig geprüftes endliches Ausschlusszertifikat benötigen. Eine Aufwandshochrechnung auf alle 14 Wurzeln bleibt ohne Ganzknoten-G1 unbegründet.

## 46. Exakter endlicher Nachbarpool und vollständige neue Ladungsfelder

Stand nach `date`: 03.10.2026, 18:41:38 CEST. Die Arbeit ist weiterhin aktiv, alle Server bleiben unbenutzt.

**VERIFIZIERT-EXAKT:** Alle zehn einzelnen Nachbargruppen aus §44 bestehen jetzt Python und JS. `data/charge_grid_0_exact_neighbour_pool.json` registriert die sequenzielle Prüfung; die individuellen Dateien heißen `data/charge_grid_0_grow<L>_exact.json` mit L∈{0,2,3,4,5,10,11,12,13,14}. Sie schließen die angegebenen gebundenen Gruppen bei sieben vollständig freien Restklassen. Sieben gezielte Negativkontrollen der winkelgekoppelten Blattsemantik werden von beiden Prüfern verworfen (`data/pose_band_pattern_controls.json`).

**VERIFIZIERT-EXAKT, ausdrücklich endliche Liste:** `data/charge_grid_0_listed_pool_exact.json`, SHA-256 `03831c2d8b55d6d3550213e9d11832dd06c24a475498bbfc000e20513fe1d4f4`, besteht den unabhängigen Python- und JS-Selektorreplay mit Status `PASS_EXACT_LISTED_SELECTOR_COVERAGE_COMPONENTS_PRECHECKED`. Beide prüfen die Zuordnung der 768 gelisteten Belegungen zu elf hashgebundenen vorgeprüften Musterkomponenten, die 17 verschiedenen Posen und das ursprüngliche Klasseninventar. Sie rechnen nicht erneut alle Stückminima aus; diese sind durch die separat gespeicherten Komponentenreplays gebunden. `LISTEN_UEBERDECKUNG_BEWEIS.md` beschreibt genau diese Komposition. `complete_global_pose_enumeration=false` und `whole_test_node_closed=false` bleiben zwingend: Diese Liste ist keine globale Überdeckung.

**VERIFIZIERT-EXAKT:** Der neue Mehr-Koordinaten-Kandidat aus §45 besitzt nun beide vollständigen Stückreplays: `data/charge_grid_0_window_candidate0_exact.json`, SHA-256 `9cf80aff6624068146667559a2f6a0d6d64473bec4c0c1cf749fd5469d4be6d5`, Gewichtshash `89b1082c1d19ecfa0f197d48cf7e1526b00ce55e9b8e5fcdd1f8150f5b4e9193`. Summe der Slotminima 600329141737, Kappe 599999999528, Reserve 329142209 bei Skala 10^9. Zehn feste Slots, sieben freie ursprüngliche Klassen, 13 Stückketten. Python 39,307 Prozess-CPU-s, JS 434,274 s laut Prüfer (Wanduhr, nicht CPU). Das ist weiterhin ein bedingtes Musterblatt.

**BEWIESEN / bedingte Komposition VERIFIZIERT-EXAKT:** Die winkelabhängigen Eckradien und Markergrenzen aus §45 erzeugen 150 leere Posevariablen und verengen 168 äußere Lageboxen. `refine_pose_ends.py --replay` und der unabhängige `verify_pose_ends.js` bestehen mit Status `PASS_EXACT_END_REFINEMENT_GIVEN_SOURCE_DOMAINS`. Die Voraussetzung der ursprünglichen Posedomänen wird in diesem Replay ausdrücklich nicht neu bewiesen; der Float-Paargraph wird nicht exakt geprüft. Die numerische Graphneuberechnung fügt 13678 Kanten hinzu, 11,020 Prozess-CPU-s. Die Domänen-Datei hat Hash `b0574ffeb69e2575cf47d4188962ef8ef3cb645531ab123551c804b04f1392b7`, der neue Graph `8423561d04f3a7388fb890138ba57bed98c1136a955b58f78fe6b183d65db49b`.

**NUMERISCH, noch offen:** Der begrenzte Ganzknoten-Integer-Pilot `charge_grid_0_global_clique_pilot.json` liefert 15 ganze Modellbelegungen, alle mit noch fehlenden Paarkonflikten (11,9,11,10,9,10,10,10,12,9,9,9,10,6,13). 110 neue Graphcliquen mit 85159 Einträgen; 949,448 Prozess-CPU-s. Kein Knotenausschluss. Sein gespeichertes vollständiges Zeilenmodell erlaubt jetzt streng geprüfte Nachbarn: `model_pose_neighbours.py` kontrolliert Spaltennamen, alle Zeilen, alle Spaltengrenzen und alle 13678 neuen Graphkanten. Drei Belegungen bestehen dieses notwendige Modell; sie verändern dasselbe Ringquadrat. Sie sind keine Packungen.

**NUMERISCH:** Eine vierteilige Vereinigung dieses Ringplatzes bei ansonsten gleicher Zehn-Slot-Bindung schließt nach Neuoptimierung: `charge_grid_0_candidate_ring_union.json`, Reserve +0,154472848, 116,631 Prozess-CPU-s. Python bestätigt bereits die rationale Reserve +0,154472805 (`charge_grid_0_candidate_ring_union_exact.json`, Hash `ee63c6f47c73838aa605294d14b0fed17f229f1ddc0a99c33bdafb46ed8b8318`); unabhängiger JS-Replay läuft. Solange er fehlt, wird kein beidseitiger exakter Abschluss behauptet.

**NUMERISCH, vollständiges neues Gewichtsfeld:** `global_pose_charge_field.py` bepreist alle 13524 ursprünglichen physischen Posevariablen des neuen Gewichts. Nur die D4-invariante Einzelladung wird gefaltet; die gemeinsame Geometrie bleibt unverändert. 1533 unterschiedliche Ladungsorbits, sämtliche 622 nativen Winkelintervalle, 72,992 Prozess-CPU-s; `charge_grid_0_candidate0_fullfield.json`. Rohkacheln werden vollständig bepreist, einschließlich außerhalb der zehn örtlichen Gruppen. Die notwendigen Zusatzladungen besitzen das globale Restbudget 73,007888 und 12889 positive Posekoeffizienten. Diese Float-Minima sind noch kein exakt geprüftes Gewichtsfeld.

| gemeinsames Modell, Test f10_c3 r.2.4.3 | aktive Posen | gespeicherte Cliquen vollständig separiert? | NUMERISCH geschlossen? | Prozess-CPU-s |
|---|---:|---|---|---:|
| ganzer Knoten, feinere Ladungskacheln und vollständiges zweites Gewicht | 12301 | ja, 865 hinzugefügt | nein | 72,252 |
| bedingtes Nachbarfenster, gleiche vollständige Gewichtzeile | 1639 | ja, 5 hinzugefügt | nein | 5,853 |
| ganzer Knoten, zusätzlich direkte fraktionale Graphcliquen | 12301 | nach 18 Schritten noch weitere gefunden | nein | 150,105 |

Die kleinen Zielfunktionswerte dieser Modelle sind lediglich Minima der alten Zusatzladung unter weiteren notwendigen Zeilen. Sie sind nicht mit der ursprünglichen Klassen-LP-Lücke austauschbar. Keiner der drei Piloten liefert einen positiven Ganzknoten-Ausschluss.

**Rational erzeugt, unabhängiger Replay OFFEN:** Die vollständige Bucket-Ladungsüberdeckung aus §44 wurde fertig erzeugt: `charge_grid_0_buckets_full.json`, SHA-256 `32fce5886b7d39cb70da489856a2b5cc74f27d1d2b6c6c325abf1235ee654249`. 13944 Kacheln, je Klasse alle 622 Winkelintervalle, 5829,403 Prozess-CPU-s. Der Erzeugerstatus ist `GENERATED_EXACT_CHARGE_POSE_COVER_REPLAY_REQUIRED`; der unabhängige vollständige JS-Replay läuft. Die Gültigkeit wird im numerischen Pilot benutzt, aber noch nicht als beidseitig geprüft übergeben.

**BEWIESEN, bedingte Wandkapazität:** `BEDINGTE_WANDKAPAZITAET_BEWEIS.md` leitet Σ_(v∈W)x_v+(2−r_j)x_j≤2 ab, wenn W unbedingte Kapazität zwei hat und nach Wahl der außerhalb liegenden Pose j höchstens r_j∈{0,1,2} Wandquadrate möglich sind. Der erste Graphpilot bestimmt r_j=0 bei leerer kompatibler Restmenge und r_j=1 bei einer vollständigen Restclique. Die konkreten Float-Kanten bleiben NUMERISCH. 4601 Zeilen werden in 1,687 Prozess-CPU-s gefunden. Kapazität 0/1 je Wand: (53/1077), (70/1102), (70/1102), (53/1074). Der gemeinsame Ganzknoten-Pilot mit diesen neuen, geometrisch bedingten Zeilen läuft; kein identischer alter Wandlagenversuch wird neu optimiert.

| Testknoten | ursprüngliche Lücke | ganze Schließung | aktueller bewiesener Umfang |
|---|---:|---|---|
| f10_c3 r.2.4.3 | +0,183621 | OFFEN | lokale Karten und mehrere exakte Muster; 768 ausdrücklich gelistete Belegungen überdeckt |
| f10_c3 r.1.5 | +0,125550 | OFFEN | exakte lokale Karte; neue ganze Posemethode noch nicht übertragen |
| f9_c4 r.0.5.3.1 | +0,109732 | OFFEN | exakte lokale Karte; neue ganze Posemethode noch nicht übertragen |
| f10_c3 r.0.5 | +0,124795 | OFFEN | exakte lokale Karte; Vieranker-Folgerungen hier unzulässig |
| f10_c2 r.4.4.3 | +0,102877 | OFFEN | exakte lokale Karte; neue ganze Posemethode noch nicht übertragen |

**G1 0/5, Ganzknoten-G2 und G3 OFFEN.** Keine Wurzel wird als geschlossen übergeben. Nächste Schritte: (1) vollständige unabhängige Replays fertigstellen; (2) den bedingten Wandkapazitätspilot messen; (3) nur bei neuem Gewinn größere gemeinsame Belegungsfälle verfolgen; (4) eine vollständig erzwungene Zuordnung und deren Komplement bleibt vor jeder Skalierung notwendig. Lean benötigt für die bereits geprüften Muster nur endliche Stückminima, Summen und Selektorkomposition; für den ganzen Poseknoten fehlen weiterhin die vollständige Domänen-/Konflikt- und Fallüberdeckung.

## 47. Bedingte Wandzahlen und Korrelation zweiter Ordnung

**VERIFIZIERT-EXAKT:** Auch die Vier-Varianten-Ringgruppe aus §46 besteht jetzt beide Prüfer, mit identischer Reserve 154472805 bei Skala 10^9. Python 41,756 Prozess-CPU-s, JS 452,635 s laut Prüfer. Die Dateien heißen `charge_grid_0_candidate_ring_union_exact_{python,js}_verify.json`. Es ist weiterhin ein bedingtes Zehn-Slot-Muster mit sieben freien Restquadraten.

**NUMERISCH, kein Abschluss:** Das ganze Posemodell mit 4601 bedingten Wandzeilen bleibt in fünf vollständigen LP-Schritten offen und erreicht anschließend die gesetzte Zeitgrenze, insgesamt 186,255 Prozess-CPU-s. Die Fixierung der Mid-Wandzahlen verstärkt die gültige Zuordnung: Bei festem Wandwert zwei wird jede Pose verworfen, deren bedingte Wandkapazität nur null oder eins ist. Bei Wandwert eins wird die betreffende Gruppe in die bereits bewiesenen Zwangsgruppen aufgenommen. Alle zehn zulässigen Mid-Wandzahlen überdecken weiterhin den ganzen Knoten; nur die folgenden beiden Fälle wurden gemessen.

| Wandzahlen unten/rechts/oben/links | aktive Posen | LP-Ergebnis | vollständig gespeicherte Cliquen separiert? | Prozess-CPU-s |
|---|---:|---|---|---:|
| (2,2,2,0) | 8457 | offen | ja, 850 zusätzliche Cliquen | 82,185 |
| (2,1,1,2) | 10105 | Zeitgrenze nach fünf offenen LPs | nein | 144,431 |

Der dokumentierte HiGHS-Interrupt-Pilot `charge_grid_0_wallcounts_2220_interrupt.json` ergänzt keine Zeilen in einem laufenden Solver. Er unterbricht beim ersten vollständigen Integer-Kandidaten oder nach CPU-Budget über den Interrupt-Callback; alle gefundenen Kandidaten würden anschließend gegen alle Modellzeilen und alle Graphkanten geprüft. Der erste Lauf wird im Wurzelknoten ohne Kandidaten unterbrochen; 47,047 Prozess-CPU-s. Eine Unterbrechung ist kein Ausschluss. Der CPU-Callback wird nicht während aller Vorbereitungs-/Wurzelarbeiten aufgerufen; deshalb überschreitet der einzelne Lauf die angestrebten 30 CPU-s. Keine fremde PID wurde beendet.

**NUMERISCH, vollständige zweite Bepreisung:** `charge_grid_0_union_fullfield.json` bepreist das erste Nachbargruppen-Gewicht auf allen 13524 Posevariablen, 1533 unabhängige Ladungsorbits, 287,335 Prozess-CPU-s. Das gemeinsame Fenster mit beiden vollständigen Gewichtzeilen bleibt offen, 4,609 Prozess-CPU-s. Das spricht gegen bloßes Ergänzen dieser zwei rohen Gewichtsfelder.

**NUMERISCH, tatsächliche Domänenstücke:** `global_pose_charge_field.py --domain-pieces` bepreist alternativ jede rational erzeugte Pose-Teilbox einschließlich der Klassen-, Wand- und Eckverengungen. Nur die Einzelladung wird D4-gefaltet; Konflikte bleiben physisch gemeinsam. 2318 verschiedene Ladungsstücke, 145116 native Intervallsweeps, 89,242 Prozess-CPU-s. 150 bereits geometrisch leere Variablen besitzen keine Stücke. Auf den übrigen 13374 Variablen steigen 2124 Minima um mehr als 10^−6, maximal +32,480721; kein Minimum fällt um mehr als 10^−7. Das entsprechende gemeinsame Fenster bleibt dennoch offen, 4,696 Prozess-CPU-s. Originale Klassenminima sind weiterhin die gültige Untergrenze, auch wenn eine rohe Kachel über den zulässigen Klassenschnitt hinausreicht. Eine Domänenstück-Zeile wird ausschließlich an das identische Domänen-SHA gebunden.

**BEWIESEN:** `WANDPAAR_KORRELATION_BEWEIS.md` führt für eine ausdrücklich mit zwei Mid-Quadraten besetzte Wand eine einzige gemeinsame Posepaarwahl y ein. Ihre Randverteilungen sind die vorhandenen Einzelposevariablen x. Jede andere Pose muss mit derselben Paarwahl kompatibel sein. Die notwendigen Zeilen lauten x_j≤Σ_(mit j kompatiblen Paaren)y_e. Dies trägt keine konstante Paarladung Γ=2; es erzwingt gemeinsame geometrische Korrelation.

**NUMERISCH:** Der Fall (2,2,2,0) besitzt 55783 nicht durch den Float-Graphen verbotene Wandpaare: unten 8375, rechts und oben je 23704. Drei vollständige Paarlisten, 13524 ursprüngliche Variablen plus Paarvariablen. Ein erster Lauf beendet nach zwei offenen LPs und 78 Kompatibilitätszeilen wegen einer kumulativen Solver-Zeitgrenze, 65,413 Prozess-CPU-s. Die Fortsetzung rekonstruiert die bereits geprüften Zeilen aus dem gespeicherten Bericht und setzt die Zeitgrenze je weiterer Solverphase auf Laufzeit plus Budget. Vier weitere LPs, 92,539 Prozess-CPU-s; am Ende sind alle aktuell verletzten Paar-Kompatibilitätszeilen separiert, das Modell bleibt offen. Keine dieser Messungen wird als Nachweis eines ganzen Wandzahlfalls ausgegeben.

**BEWIESEN:** `BEDINGTE_PAARLADUNG_BEWEIS.md` leitet zusätzliche Ladungszeilen unter derselben Paarwahl ab. Ein gewähltes Wandpaar zwingt alle übrigen Quadrate in die mit beiden Posen kompatiblen Teilgebiete. Für eine Teilmenge B der übrigen festen Klassengruppen verwendet die Zeile deren bedingte Minima, für das disjunkte Komplement die bisherigen Einzelposeminima. Jedes Quadrat wird genau einmal gezählt. Mehrere unterschiedliche solche Zeilen sind gleichzeitig notwendig; ihre Ladungen werden nicht addiert.

**NUMERISCH:** Die bedingten Minima aller 55783 Paare für Hug, drei physische Eckrollen, Ring und Kern werden in 3,683 Prozess-CPU-s berechnet. Kein Paar hat eine leere benötigte Restklasse. Zwölf neue Zeilen: pro Zweierwand jeweils Hug, sämtliche Anker, sämtliche Innenquadrate und Anker plus Innenquadrate als ersetzte Gruppenteilmenge. Ein unabhängiger direkter NumPy-Referenzcheck prüft 41 gleichmäßig verteilte Paare und alle sechs Gruppen gegen dieselben Float-Eingaben; PASS. Das ist ein NUMERISCHER Implementierungscheck, kein exakter Geometriecheck. Der folgende gemeinsame LP-Pilot läuft noch; Ganzknoten-G1 bleibt 0/5.

**Gates und Formalisierung:** Keiner der anderen vier Testknoten wurde durch diese gezielt am Burns-Test 0 gemessenen Kopplungen geschlossen. Die vollständige Fünfknotentabelle aus §46 bleibt unverändert: alle fünf OFFEN. Keine G3-Hochrechnung. Die neuen Semantiken benötigen in Lean endliche Paarlisten, Zuordnungen und Summen; die schwierige noch fehlende Voraussetzung ist die vollständig geprüfte kontinuierliche Pose-/Konfliktüberdeckung samt vollständigem Ausschluss aller globalen Fälle. Ohne numerischen Ganzknotenabschluss wird kein kostenintensiver vollständiger Graphreplay gestartet.

**Nachtrag, NUMERISCH:** Auch der Pilot mit zwölf bedingten Ladungszeilen bleibt nach fünf optimalen LPs und vollständiger Trennung der aktuell verletzten Paar-Kompatibilitätszeilen offen (`charge_grid_0_wallpairs_charged_2220.json`), 150,898 Prozess-CPU-s. Es gibt keinen Abschluss des Wandzahlfalls. Diese Variante wird nicht unverändert verlängert.

## 48. Geometrie der tatsächlich notwendigen Niedrigladungsgebiete

**BEWIESEN, Gültigkeitsargument:** `NIEDRIGLADUNGS_DOMAENEN_BEWEIS.md` benutzt die notwendige Einzelladungsgrenze Gamma_i+Delta und die strikt enthaltenen nativen Intervallkerne. Alle exakten Ereignisrechtecke unter dieser Schwelle werden räumlich erhalten, rational zurückgedreht, nach außen auf ein feineres rationales Raster gerundet und je physischer Posekachel zu einer äußeren Lagehülle vereinigt. Eine fehlende oder kleinere Hülle verengt die tatsächlich nötige Geometrie; es ist keine neue Kapazitätsannahme aus bloßer Zellposition.

**Pilotumfang, OFFEN:** `charge_domain_envelope.py` verarbeitet zuerst sämtliche nativen Intervalle, welche die beiden vollständigen Randbänder nahe ±45° treffen. Nur die beiden Posebänder 0 und 17 dürfen anschließend verengt werden. Alle übrigen Bänder bleiben unverändert; bloße Randüberschneidungen erhalten keinen Vollständigkeitsanspruch. Feinraster T/4000 innerhalb der bisherigen T/40-Kacheln. Der Erzeuger benutzt ganze Zahlen und rationale Rücktransformationen; unabhängiger Geometriereplay steht noch aus. Erst gemessene räumliche Verengungen rechtfertigen einen neuen Graph-/Knotenpilot. G1 bleibt 0/5.

**Rational erzeugter erster Messwert:** 342 äußere Poseboxen werden im vollständigen ±45°-Randband verengt, 69,528 Prozess-CPU-s. Die zunächst als 24 „zusätzlich leer“ ausgegebenen Variablen waren sämtlich bereits im Quelldatensatz leer; dieser Buchführungsfehler ist in Bericht und Metadaten korrigiert, es gibt **null neue Leerfälle**. Die ursprüngliche Logausgabe bleibt erhalten. Der vollständige Hüllenerzeuger über alle 18 Bänder läuft separat.

**VERIFIZIERT-EXAKT, unabhängiger JS-Replay:** Die vollständige Bucket-Überdeckung aus §46 besteht jetzt den BigInt-Replay: `data/charge_grid_0_buckets_full_js_verify.json`, Status `PASS_EXACT_CHARGE_POSE_COVER`, gleicher Dateihash `32fce5886b7d39cb70da489856a2b5cc74f27d1d2b6c6c325abf1235ee654249`, sämtliche 13944 Kacheln und alle 622 Intervalle je Klasse identisch rekonstruiert. JS 3246,063 s Wanduhr laut Prüfer. Python hatte diese Überdeckung zuvor rational erzeugt und alle relevanten Minima erneut kontrolliert; ein zusätzlicher vollständiger Python-Replay des gespeicherten Bucket-Files wurde noch nicht ausgeführt. Kein Ganzknotenausschluss folgt aus der Überdeckung allein.

**Vollständiger Hüllenpilot:** Alle 18 Winkelbänder liefern 3342 engere Poseboxen und null zusätzliche leere Posen, 474,238 Prozess-CPU-s. `charge_grid_0_low_envelope_full_domains.json` hat SHA-256 `2e059a535bb4065daca3def56ae7a13acb3f832ce62e7bb1c02cce0ac585c2d5`. Der Float-Graph erhält 326156 neue Konflikte, 9,856 CPU-s. Das Gewichtsfeld über tatsächliche Teilboxen kostet 86,565 CPU-s. Der ganze gemeinsame Knoten bleibt nach zehn optimalen LPs mit vollständiger Separation der gespeicherten Cliquen offen, 84,074 CPU-s (`charge_grid_0_low_envelope_root.json`).

**Behobener Dateinamenfehler:** Der Graphbericht überschrieb wegen desselben Tags den Rohbericht des Hüllenerzeugers. Die ursprüngliche Domänen-Datei blieb erhalten. Der Graphbericht liegt nun unter `_graph_report.json`; das Werkzeug verhindert die Namenskollision. Der Rohbericht wurde für 473,078 zusätzliche CPU-s rekonstruiert; alte und rekonstruierte Domänen haben exakt denselben obigen SHA-256. Dieser Reparaturaufwand zählt zusätzlich. Der erste JS-Aufruf auf den falsch belegten Bericht brach bei der Formatprüfung ab, kein mathematischer FAIL.

**VERIFIZIERT-EXAKT, notwendige Rohhüllen:** `charge_grid_0_low_envelope_full_reconstructed.json`, SHA-256 `4112267b2eb2bc665af1ecc2724caedcfc96eaa5483fe6b8a066581a5c2ef432`, besteht den unabhängigen BigInt-Replay `PASS_EXACT_FULL_LOW_CHARGE_ENVELOPE`. Sämtliche 14840 Hüllen, alle 18 Bänder, je Klasse sämtliche 622 Intervalle; 869,933 s Wanduhr laut Prüfer. Die gesamte ältere Posedomänen-Komposition wird nicht erneut bewiesen (`source_pose_domains_validity_replayed=false`). Kein Ganzknotenausschluss.

## 49. Analytische Eck-Normalform

### Ausführlicher weiterer Plan

1. Universelle geometrische Ersatzoperationen mit allen acht Trennrichtungen und beiden Nachbarwinkelvorzeichen beweisen. Keine Hypothese einer bekannten Beinahe-Familie übernehmen. Zuerst starke Eckneigungen begradigen, danach die verbleibenden Eckquadrate durch eine zulässige Bewegung an eine Wand bringen.
2. Die Existenzaussage der Normalform von einer Punktrestriktion unterscheiden: Die ursprüngliche Packung wird verändert. Erst für die resultierende Packung darf das engere Profil verwendet werden. Die fünf vollständigen Eckklassen erlauben die neuen Stellungen; enger geteilte Eckklassen nicht automatisch.
3. Vorhandene Gewichte auf den fünf normalisierten Profilen messen, danach eine neue ganze Klassen-LP-Optimierung. Bei fehlendem Gewinn den bewiesenen Winkel-/Lagezusammenhang in die gemeinsame physische Posegeometrie übertragen.
4. Die gemeinsame Hug-Symmetrie, die drei tatsächlichen Eckrollen und alle unveränderten Restquadrate erhalten. Gültige globale Ladungen gelten auch für die veränderte Packung, weil ihre Profilanzahlen gleich bleiben. Die Ecke darf nicht unabhängig von der gemeinsamen Geometrie gefaltet werden.
5. Einen ganzen numerischen Abschluss erst nach vollständiger Domänen-, Ladungs-, Konflikt- und Fallprüfung als Zertifikat übergeben. Die Normalisierung benötigt eine eigene Vorschaltsemantik für Baum-Replay und Lean. Ohne ganzen Abschluss bleiben G1/G2 und jede G3-Hochrechnung offen.

**BEWIESEN / VERIFIZIERT-EXAKT:** `ECK_BEGRADIGUNG_BEWEIS.md` beweist den Ersatz eines Eckquadrats durch die achsenparallele Einheitsecke für tan(|θ|/2)≥9/50 und Zentrum in [0,4/5]². Alle 21 rationalen Projektionspolynome besitzen positive Bernsteinkoeffizienten auf drei vollständigen Winkelrechtecken. `corner_straighten_018.json`, SHA-256 `346ea22dd03365a09c7eb6700b3d046eba395c073e6129f2137734dec39bc10c`, besteht Python und unabhängigen BigInt-Replay. Drei geschlossene Vollbereichsblätter, keine Teilung, kein offenes Blatt; Erzeugung 0,145 und Python-Replay 0,148 CPU-s. Kein Profilabschluss folgt allein daraus.

**BEWIESEN, Konstanten VERIFIZIERT-EXAKT:** `ECK_WANDKONTAKT_BEWEIS.md` schließt alle möglichen negativen Eintrittsfacetten während der diagonalen Bewegung zur Ecke aus. Nach der Winkelreduktion kann jedes Eckquadrat mindestens eine Wand berühren. Gemischte Facettenschranken haben rationale Abstände −3/20,−9/20,−3/20,−2/5,−2/5 zum erlaubten Gebiet; negative Quadrantnormalen projizieren höchstens 9/20 bei Support mindestens eins. `corner_contact_constants.json`, SHA-256 `c60b72c30b1540de11efbc2bc2b13db53ead2bfffd191c91bed880e67e6ed480`, besteht Python und JS. Beide prüfen Konstanten und Beweisbindung; die analytische Facetten-/Bewegungsherleitung steht gesondert im Beweistext.

**NUMERISCH, ganze Klassen-LPs nur mit Winkel-Normalform:**

| Testknoten | Ausgangslücke | Lücke danach | ganz geschlossen? | Iterationsschritte | Prozess-CPU-s |
|---|---:|---:|---|---:|---:|
| f10_c3 r.2.4.3 | +0,183621 | +0,183621 | nein | 29 | 244,432 |
| f10_c3 r.1.5 | +0,125550 | +0,125550 | nein | 33 | 520,955 |
| f9_c4 r.0.5.3.1 | +0,109732 | +0,109689, Budgetende | nein | 53 | 584,751 |
| f10_c3 r.0.5 | +0,124795 | +0,124795 | nein | 29 | 196,788 |
| f10_c2 r.4.4.3 | +0,102877 | +0,102877 | nein | 27 | 281,427 |

Die fünf getrennten Altgewicht-Bepreisungen kosten 3,840 / 5,944 / 5,111 / 3,734 / 4,171 CPU-s. Alle Eckminima bleiben unverändert. Auch die kombinierte Winkel-/Wandkontakt-Normalform verändert bei diesen vorhandenen Gewichten kein Minimum; 5,374 / 8,365 / 7,123 / 5,167 / 5,861 CPU-s (`corner_contact_fixed_weights.json`). Dies ist kein Ergebnis einer neu optimierten ganzen Wandkontakt-LP.

**Verworfene VERMUTUNG, NUMERISCH geprüft:** Eine weitere Drehung jedes kontaktierenden Eckquadrats zur Achsenstellung bei diagonaler Zentrumsverschiebung ist nicht universell gültig. Die vollständige Polygonstützpunktprobe findet im Zweig negativer Eck- und Nachbarneigung eine mögliche Überlappung, Reserve −0,020817 bei Halbwinkeln etwa 0,104442 / 0,105624. Die vorzeichenabhängige tangentiale Verschiebung scheitert ebenfalls (−0,227109). Daten: `corner_contact_axis_probe.json`, `corner_contact_axis_roll_probe.json`. Keine dieser unbewiesenen Drehungen wird im gültigen Modell verwendet.

**Rational erzeugte Posenkomposition, vollständiger unabhängiger Replay OFFEN:** `refine_corner_normalform.py` beschränkt ausschließlich die physischen Eckposen unter der bewiesenen Normalform, ausgehend von den Niedrigladungsdomänen aus §48. 276 geänderte Variablen, 144 zusätzliche leere Eckvariablen, je besetzter Ecke noch 48. Erzeugung 0,503 CPU-s; Domänen-SHA `82eec1c57f0508dea642b60cc4faa6989c3636eade8426273bd61f941b2ef057`. Der neue Float-Graph ergänzt 102 Konflikte, 9,993 CPU-s; Graph-SHA `1e3a75e0ca47c9959368c284cf6a9d60f6fa5db5d644065a28b7ac094d7b539b`.

**NUMERISCH, Ganzknoten-Posepilot:** Das gemeinsame Modell mit zwei vollständigen rohen Gewichtsfeldern, Gruppenbindungen und bisherigen gültigen Musterzeilen bleibt nach zehn optimalen LPs und vollständiger Separation seiner gespeicherten Cliquen offen; 742 zusätzliche Cliquen, 62,540 CPU-s (`charge_grid_0_corner_normalform_root.json`). Der Zielfunktionswert 2,624·10^−7 ist keine ursprüngliche Klassenlücke. Das gespeicherte Modell hat SHA-256 `3d14ab26beb0e356ac2be6aa9199a70ec483eb400f4944366e51df74098a6ec9`. Ein begrenzter ganzzahliger Pilot auf diesem veränderten Modell läuft.

**Gates und Lean:** G1 weiterhin 0/5, alle 14 Wurzeln durch diese Arbeit offen. G2 für ganze Testknoten und G3 OFFEN. Lean benötigt für die Normalform einen Existenzerhalt des Klassenprofils durch endliche geometrische Ersatz-/Bewegungsschritte vor dem Ladungssatz. Die alte Teilungssemantik allein reicht dafür nicht. Ohne ganzen numerischen Abschluss bleibt eine belastbare Aufwandshochrechnung unmöglich.

## 50. Chiraler Kontakt und gemeinsame gewichtete Restkerne

Stand nach `date`: 03.10.2026, 21:40:26 CEST. Keine Server benutzt.

**BEWIESEN / VERIFIZIERT-EXAKT:** Der einseitige Satz in `ECK_CHIRALER_KONTAKT_BEWEIS.md` ist stärker als der zuvor verworfene universelle Rotationsversuch: Bei positiver lokaler Eckneigung und linkem Wandkontakt wird Q durch die Achsenstellung mit Zentrum (1/2,y−α), α=h(θ)−1/2, ersetzt. Die Voraussetzung der Kontaktseite ist wesentlich. Die fünf zweivariablen und drei einvariablen rationalen Stützpolynome haben nichtnegative Bernsteinkoeffizienten. Die tatsächlichen strikten Ungleichungen folgen aus der angenommenen Innenüberlappung. `corner_good_roll.json`, SHA-256 `e6d39a74832589348a2ac97340ee6e458b2b6d6a1464997a5bcd8f13c9d3dc8e`, besteht Python und unabhängigen JS-Replay; sechs Vollbereichsblätter, keine offenen. Erzeugung 0,031 / Python-Replay 0,035 CPU-s.

**BEWIESEN:** Nach den drei Normalisierungsoperationen genügen positive lokale Eckneigungen mit unterem Wandkontakt, negative lokale Neigungen mit linkem Wandkontakt sowie Achsenstellungen mit irgendeinem Wandkontakt. Die günstigen geneigten Kontaktseiten werden in Achsenstellungen derselben Ecke verwandelt. Die lokale Winkelspiegelung bei BR/TL ist ausdrücklich zu behalten; es wird kein unabhängiges Umfalten der physischen gemeinsamen Posen vorgenommen.

**Rational erzeugte Komposition, unabhängiger ganzer Domänenreplay OFFEN:** `refine_chiral_corner.py` verengt weitere 99 Variablen und entfernt 36 zusätzliche Eckvariablen; je physischer Ecke bleiben 36. 0,497 CPU-s, Domänen-SHA `b090caed02ebc376c624d135129628c5f2b18529998423dca610c39ee3396d15`. Der Float-Graph nutzt erstmals die tatsächlichen äußeren Winkelhüllen, einschließlich der exakten Achsenlage. Er fügt 1452 Konflikte hinzu, 10,632 CPU-s; Graph-SHA `a8649a23bba55cdcfec8c72156686c459d63100812414ed90934b88d9c18c4b6`.

**NUMERISCH, weiter offen:** Der ganze gemeinsame Poseknoten besitzt danach 12117 aktive Variablen, vier Zwangsgruppen mit 3504 Kopplungszeilen und 91202 Einträgen. Zehn optimale LPs, 942 zusätzliche Cliquen, gespeicherte Cliquen vollständig separiert; 68,676 CPU-s. Kein Ausschluss (`charge_grid_0_chiral_corner_root.json`). Die fünf Ausgangslücken und der Ganzknotenstatus aus §49 bleiben unverändert. Das Klassen-LP wurde mit dem chiralen Kontakt nicht erneut unverändert optimiert.

**NUMERISCH, begrenzter Integer-Pilot des vorherigen Wandkontaktmodells:** Zwölf ganze Modellbelegungen werden gefunden; jede verletzt den vollständigen gespeicherten Paargraphen. Konfliktzahlen 12,9,14,12,9,9,15,9,9,10,7,10. 122 daraus erzeugte Graphcliquen mit 90472 Einträgen, 1158,861 CPU-s. Kein graphverträglicher Kandidat und kein Ausschluss (`charge_grid_0_corner_normalform_mip.json`). Das Werkzeug ergänzt keine Zeilen im laufenden Solver und beendet nur seine eigene Solverphase durch dokumentierte Callbacks.

**BEWIESEN, neue endliche Folgerungen:** `BEDINGTE_KERNKAPAZITAET_BEWEIS.md` verlangt bei Wahl einer externen Pose drei weitere miteinander und mit ihr verträgliche Kernposen; bei einer gewählten Kernpose zwei weitere. `BEDINGTE_KERNLADUNG_BEWEIS.md` verlangt zusätzlich, dass derselbe Restclique-Zeuge in die gültigen Ladungsbudgets passt. Mehrere unabhängige Gewichtssysteme dürfen gemeinsam verwendet werden: derselbe Restzeuge muss jede der notwendigen Summenungleichungen erfüllen. Eine positive Linearkombination liefert eine gültige Suchuntergrenze; die eigentlichen Zeugen behalten alle einzelnen Budgets.

| Rest-Kernprüfung am ganzen Burns-Test 0 | gescannte Variablen | vollständige Suchen, übrige Fälle durch Erfolgszeugen | zusätzlich gestrichen | Prozess-CPU-s |
|---|---:|---:|---:|---:|
| nur vollständige Zweier-/Dreierverträglichkeit | 13194 | 55 | 0 | 0,802 |
| ursprüngliche exakte Bucket-Zusatzladung | 12522 | 69 | 0 | 0,890 |
| dieselbe Restclique unter drei Ladungsbudgets | 12522 | 113 | 0 | 1,391 |

Die erste Suche besitzt 4256 Kernvariablen, die gewichteten Suchen 4152. Der Bucket-Cover entfernt bereits 672 anderswo fehlende oder über dem Gesamtbudget liegende Variablen; zusammen mit den 330 vorher geometrisch leeren sind das 1002 inaktive, keine neuen Rest-Kernausschlüsse. Der zunächst als „fehlend/über Budget“ bezeichnete Zähler 1002 ist im Bericht samt Korrekturmetadaten berichtigt. Die originale Logausgabe bleibt erhalten. Der Drei-Budget-Pilot benutzt den originalen exakten Restwert 0,183621771 sowie die numerischen Zusatzbudgets 73,013888 / 67,032954 der beiden vollständigen Gewichtsfelder einschließlich deren Float-Sicherheitszugabe. Der Paargraph bleibt NUMERISCH; keine gesamte exakte graphische Prüfung wird daraus behauptet.

**G1 weiter 0/5, G2 für ganze Knoten und G3 OFFEN.** Die Rest-Kernvarianten werden nicht unverändert verlängert. Als nächster neuer Kopplungsschritt wird die notwendige ganze Wandbesetzung in die gemeinsame Restladung aufgenommen: pro Wand 0–2 Mid-Quadrate, bei Zweierbesetzung ein tatsächlich verträgliches Paar. Das ist eine vorzeichen- und neigungsbewusste gemeinsame Ressourcenbedingung, kein neuer Versuch mit konstanter Paarladung 2.


## 51. Vollständige Konfliktüberdeckung und weitere negative Ressourcenpiloten

Stand nach `date`: 03.10.2026, 22:27:02 CEST. Keine Server verwendet.

**BEWIESEN, bedingte Wandrestladung:** `WAND_RESTLADUNG_BEWEIS.md` verwendet je Wand die vollständige Minima-Liste für null, ein oder zwei miteinander verträgliche Mid-Posen. Ein endliches Vierwand-DP verteilt sämtliche sechs Mid-Quadrate beziehungsweise die fünf verbleibenden nach Wahl eines Mid-Triggers. Disjunkte Restgruppen werden genau einmal geladen; beide vorhandenen vollständigen rohen Gewichtsfelder und eine positive Kombination sind gleichzeitig notwendig.

**NUMERISCH:** Paarlisten 28891 / 23582 / 23582 / 28891. Der Pilot streicht 405 Posen (121 Mid, 284 Ring), 21,963 Prozess-CPU-s. Alle 405 waren im bestehenden gemeinsamen Modell schon durch Gruppenbindungen entfernt; direkte Kontrolle gegen dessen gespeicherte Spaltenobergrenzen: **null unabhängiger zusätzlicher Ausschluss**. Die unbedingten Restuntergrenzen liegen bei etwa 0 / 0 / 0,022666 gegenüber Budgets 73,013888 / 67,032954 / 2. Kein Ganzknotengewinn. Der numerische Rohbericht enthält bei leeren bedingten Gruppen nichtendliche Minima; er ist kein exaktes Zertifikatsformat.

**NUMERISCH, Einzelpose-Rest-LP:** 20 gemischte Trigger, je vier aus Ecke, Hug, Mid, Ring und Kern. Jeweils wird die Pose erzwungen und ihre ganze Graphnachbarschaft ausgeschlossen; die vorhandenen gespeicherten Cliquen werden vollständig separiert. Alle 20 Rest-LPs bleiben optimal/offen; null Ausschlüsse, 146,298 Prozess-CPU-s (`charge_grid_0_singleton_mixed.json`). Die Stichprobe ist keine vollständige Zwangsgruppenüberdeckung. Diese Variante wird nicht unverändert skaliert.

**NUMERISCH, Befund zur bisherigen Cliquenmenge:** Die 4000 gespeicherten Cliquen decken 8610158 der 17299709 aktuell aktiven Konfliktkanten ab. Ein neuer Pilot mit weiteren 20000 Cliquen erreicht nur 14207797 Kanten; **3091912 verbleiben offen**, 13762344 neue Mitgliedseinträge, 136,204 Prozess-CPU-s. Eine geometrische Cliquenmenge ist nicht automatisch eine vollständige Konfliktüberdeckung. Diese redundante Erweiterung wird nicht unverändert in den Solver geladen.

**BEWIESEN, neue Modellsemantik:** `BIKLIQUEN_UEBERDECKUNG_BEWEIS.md` bündelt vollständige bipartite Graphteile. Stetige Hilfsvariablen zwischen null und eins sind zulässig; die auf die Posevariablen projizierte LP-Menge entspricht exakt allen vertretenen Paarkanten. Eine binäre Mengenhierarchie liefert eine deterministische vollständige Überdeckung. Eine zweite Hierarchie bündelt auch die rechten Seiten; Maximalvariablen werden über Kind-Eltern-Ungleichungen gebunden. Vollständige symmetrische Baumrechtecke dürfen alternativ direkt verfeinert werden. Es wird keine neue geometrische Kapazität angenommen.

**NUMERISCHER Graph, endliche Überdeckung vollständig replaygeprüft:** `charge_grid_0_full_blocks.json` und `state/charge_grid_0_full_blocks_blocks.npz` vertreten sämtliche 17299709 aktiven Konfliktkanten in 951764 disjunkten vollständigen Crossblöcken. Jede orientierte Nachbarzeile wird durch Ganzzahlbitmengen rekonstruiert und identisch geprüft. 23,171 Prozess-CPU-s; Blockdatei-SHA `b7cff93c9ad634adabcac740e41e95407bad09f0fa89ab90cd86d6784f163eb4`. Die Hierarchie ergänzt 12116 stetige Variablen, 975996 Zeilen und 1951992 Matrixeinträge. Das ist eine endliche Aussage über den gespeicherten Float-Graphen, keine exakte Überlappungsprüfung sämtlicher Kanten. Ganze Packungsknoten bleiben OFFEN.

**Weiterer Plan:** Zunächst das gemeinsame notwendige Posemodell um die ganze Konfliktüberdeckung erweitern und die LP-/Integer-Zulässigkeit prüfen. Bei einem graphverträglichen Kandidaten sind dessen kontinuierliche geometrische Fenster zu behandeln, mit den vorhandenen exakt geprüften lokalen Methoden. Bei numerischer Unzulässigkeit sind Domänen, Graphkanten und Widerspruch erst vollständig exakt zu zertifizieren. G1 bleibt 0/5, G2 für ganze Testknoten und G3 OFFEN. Die fünf Ausgangslücken aus §49 bleiben die letzte vergleichbare Klassen-LP-Messung; Hilfsmodell-Zielwerte werden nicht als neue Klassenlücke ausgegeben.


## 52. Stärkere Eckgrenze und Kontrolle der Zertifikatsreichweite

**BEWIESEN / VERIFIZIERT-EXAKT:** Die Eck-Begradigung gilt schon ab Halbwinkeltangens 17/100, mit unveränderter vollständiger Trennrichtungsherleitung. Drei geschlossene Vollbereichsblätter, keine offenen; Python und JS PASS. SHA `2474c72e48853345e3b7d722c7b23b9e33f8b4851c8d26b63c30ebd42e603883`, Erzeugung 0,160 / Python-Replay 0,151 Prozess-CPU-s. Die neue Normalisierung ist existenzwahrend; sie erhält nicht zwingend einzelne vorherige Posemuster. Die anschließende globale Klassen-/Ladungsüberdeckung muss deshalb für die resultierende ganze Packung gelten.

**OFFEN, kleinere Grenzen:** Piloten ab 3/20, 1/8 und 4/25 liefern 22/88, 15/96 beziehungsweise 25/87 geschlossene/offene Blätter unter derselben hinreichenden Schrankenmethode. Erzeugung 11,422 / 11,566 / 11,474 CPU-s; Python-Replays zusätzlich 5,939 / 6,004 / 5,867 CPU-s. Negative numerische Stützschrankenwerte sind keine geometrischen Gegenbeispiele. Diese drei unbewiesenen Verstärkungen werden nicht verwendet.

**Rational erzeugte Komposition:** `charge_grid_0_corner017_chiral_domains.json` hat SHA `ac66644c958c427f34c5d9ce06b013beac04ff13a511e999195b05299003eb24`. Zwölf zusätzliche leere Eckposen, je physischer Ecke noch 32; Winkelkomposition 0,450 und Kontakt-Nachverengung 0,454 CPU-s. Vollständiger unabhängiger Domänenreplay weiterhin OFFEN.

**Prüferhärtung:** Alle drei Ecklemmatypen müssen ausdrücklich `whole_test_node_closed=false` tragen. Der Python-Kontaktprüfer rekonstruiert jetzt auch die gespeicherte Datei und bindet das genaue Eltern-Winkelintervall, nicht bloß dessen PASS-Bericht. Unveränderte Zertifikate bestehen beide Prüfer. Sechs negative Kontrollfälle, je Lemma eine fälschlich behauptete Ganzknotenreichweite und eine algebraisch verfälschte Schranke, werden von Python und unabhängigem JS zurückgewiesen (`corner_lemma_negative_controls.json`). Dieser Kontrolllauf benötigt 0,265 Prozess-CPU-s im Python-Prozess; die JS-Unterprozesskosten sind darin nicht enthalten.

**NUMERISCH:** Das vollständige Konfliktmodell aus §51 bleibt im LP optimal/offen, insgesamt 85,224 Prozess-CPU-s einschließlich 2,931 Aufbau. Modell-SHA `03011fdd04ca0afc53a376ca9622873cdc95816f3ca3eea07fa18322d14c1f34`; 13524 Posevariablen und 12116 stetige Hilfsvariablen. Ein begrenzter Integer-Pilot mit 122 zuvor gültigen Cliquenzeilen läuft. G1 weiterhin 0/5; keine G3-Hochrechnung.


## 53. Vollständige Boolesche Modelle und geometrisch ungedeckte Fenster

**BEWIESEN – endliche Schaltungssemantik:** `POSE_CNF_BEWEIS.md` leitet das vollständige Graphmodell, genaue Zählungen und gewichtete Summen mit Halb-/Volladdierern her. Negative Koeffizienten werden durch komplementierte Literale behandelt; Ladungen werden rational nach unten, Budgets nach oben gerundet. Die gespeicherten Float-Zeilen bleiben als geometrische Voraussetzungen NUMERISCH. Achtzig kleine vollständige Kontrollen über vorzeichenbehaftete Eingaben sowie konstante Summen x+¬x prüfen Zulässigkeit und Unzulässigkeit an den Grenzbudgets; alle PASS (`sat_adder_controls.json`), Unterprozesse 0,453 und Steuerprozess 0,323 CPU-s. Die lokal vorhandene Lean-Toolchain enthält CaDiCaL 2.1.2; nichts installiert oder heruntergeladen.

**Geprüfte endliche Zeilenerweiterung:** Der gespeicherte Oder-Hierarchiemodell-Suffix besteht den Python-Replay aller 988112 hinzugefügten Zeilen, 9,982 CPU-s. Ursprüngliche Ladungszeilen und Graphgeometrie werden dabei ausdrücklich nicht exakt bestätigt. Ein erster ineffizienter Prüflauf wurde nur an seiner eigenen PID 62806 beendet, Prozess-Schnappschuss 359,37 CPU-s. Der wiederholte Zugriff auf vollständige Solverlisten wurde durch einmaliges Einlesen ersetzt. Die unveränderte mathematische Erweiterung besteht den korrigierten gespeicherten Zeilenreplay.

**Dokumentierte eigene MIP-Abbrüche:** `conflict_mip_termination_2301.json` hält am mit `date` gelesenen Stand 23:01:41 CEST die eigenen PIDs und Prozesszeiten fest. Unvollständige Cliquenfortsetzung PID 54820: 3060,42 CPU-s, 21 protokollierte ganze Kandidaten, sämtlich mit Konflikten. Vollständige stetige Hierarchie PID 59950: 1440,36 CPU-s, kein zurückgekehrter ganzzahliger Test. Oder-Hierarchie PID 62540: 706,95 CPU-s, Vorverarbeitung ohne Suchresultat. Nur diese eindeutig zuvor gestarteten eigenen Prozesse wurden per SIGTERM beendet. Ihre Abbrüche sind OFFEN und keine Unzulässigkeitsnachweise. Die nachträglich erzeugten und noch nicht gespeicherten Cliquen der ersten Fortsetzung wurden nicht erhalten; die früheren 122 Cliquen bleiben gespeichert. Die überdeckten ganzen Graphkanten sind unabhängig davon vorhanden.

**NUMERISCH, globale Wiederbepreisung bewährter Profilgewichte:** Es werden nur die global gültigen Orbits/Gewichte aus Bprof und F1prof übernommen, keinerlei enge Profilminima oder Profilzählungen. Alle fünf ursprünglichen breiten Klassen und sämtliche 13524 physischen Posen werden neu bepreist. Bprof: Γ≈26,550824 / 21,651583 / 0,938371 / 0,632308 / 0,663139, Restbudget 8,547067 bei M=120; Klassen 20,428 CPU-s, vollständiges Gewichtsfeld 302,290 CPU-s. F1prof: Γ≈26,425622 / 15,892880 / 0,803072 / 0,894128 / 0,895621, Budget 13,748447; Klassen 6,966 CPU-s, vollständiges Feld 70,687 CPU-s. Je Feld 1533 unabhängige Ladungsorbits, gesamte native Kette. Feld-SHAs `b0a7effa0c50100a79f7ac67733c64cadfcc2e2f7d06cf9b08a9b1b137da867d` und `7e5ece6bc17382205d8252d849898d1219a6a82bfb0ce5d52210fe44d6702435`.

| vollständiger Burns-Test-0-Hilfsmodellpilot | Variablen / Klauseln | Status | CPU Erzeugung | CPU Solver / Zeugenreplay |
|---|---:|---|---:|---:|
| ganze Graphblöcke und sämtliche ganzzahligen Quell-Zählzeilen | 82066 / 1252636 | SAT, kein Packungsnachweis | 11,571 s | 0,838 / 2,760 s |
| zusätzlich sämtliche Quell-Ladungszeilen und Bprof/F1prof-Felder | 1760930 / 9086563 | SAT, kein Packungsnachweis | 37,736 s | 20,573 / 15,457 s |

Beide Zeugen bestehen jede CNF-Klausel, die ursprüngliche Klassenanzahl, den ganzen aktuellen Konfliktgraphen und die sämtlichen alten Quellzeilen mit maximaler Verletzung null. Die LRAT-Dateien sind lediglich partielle Suchableitungen zu SAT-Läufen, **keine Widerspruchszertifikate**; kein UNSAT-Replay wird behauptet. Ganze Knoten bleiben OFFEN. Der erste Zeuge passt auch numerisch in beide neu bepreisten Gewichte (untere Ladungssummen 119,597087 / 119,093842 bei Kappe 120).

**Neue analytisch-geometrische Fortsetzung:** Jeder Zeuge definiert siebzehn rationale äußere Posefenster. Die ganzen Posenstückvereinigungen sind in den jeweiligen Karten eingeschlossen. `poly_chart.py` behandelt sämtliche Quadratpaare und alle acht Trennrichtungen mit aggregierten rationalen Polynomschranken. Ein vollständig geschlossener, beidseitig exakt geprüfter lokaler Kartenbaum liefert anschließend eine notwendige Musterklausel. Erst eine vollständige Überdeckung aller SAT-Restbelegungen würde den ganzen Testknoten schließen. Zwei solche Fensterpiloten laufen; ihre bloße Endlichkeit oder Herkunft aus einem SAT-Zeugen ist keine geometrische Gültigkeit eines Ausschlusses.

**G1 weiterhin 0/5, G2 für ganze Testknoten und G3 OFFEN.** Die übrigen vier Testknoten aus §49 bleiben offen; keine neue vergleichbare ganze Klassen-LP-Lücke wird aus den CNF-Modellen abgeleitet. Skalierung auf alle 14 Wurzeln bleibt ohne Ganzknotenabschluss unbegründet.


## 54. Neue rationale Paargeometrie gegen unerkannte Fensterüberlappungen

**VERIFIZIERT-EXAKT, lokale Fenster:** Beide siebzehn-Quadrat-Fenster aus §53 schließen bereits durch ein unmögliches Paar: Count-Zeuge Labels 2/10, Allcharges-Zeuge Labels 2/13. Erzeugung 19,358 / 19,294 CPU-s; Python-Replay zusätzlich 20,043 / 19,956 CPU-s; beide unabhängigen JS-Prüfer PASS. Zertifikats-SHAs `78c5fe77f69642f7fba1f0990a64744063a97d5d5f6802f428d9fdbed2f1fe45` und `d205d01dbf0de7fd1c961cb636c0706e4c996533dd4961bf6c3da72f4339c356`. Keine Karte benutzt Klassenhypothesen; beide äußeren ganzen Fenster sind geometrisch ausgeschlossen. Das sind zusätzliche lokale Muster, keine ganzen Testknoten.

**BEWIESEN, stärkerer Paartest:** `BERNSTEIN_PAARKONFLIKT_BEWEIS.md` erhält die Abhängigkeit der beiden Quadratneigungen. Nach Wahl der Lage-Endpunkte entsprechend dem festen Vorzeichen einer Quadratnormalen ist jede notwendige Trennbedingung ein Polynom vom Grad höchstens zwei in jedem Halbwinkeltangens. Seine neun rationalen Tensor-Bernstein-Koeffizienten begrenzen es nach oben. Für alle acht gerichteten Seitennormalen genügt jeweils ein strikt negativer Vertex-Test. Damit überlappen sämtliche Stellungen beider Poseboxen; die zusätzliche Konfliktkante ist geometrisch gültig. Der Float-Vorfilter ist keine Prämisse des anschließenden rationalen Beweises.

**Rational erzeugter Eckpilot:** Sämtliche noch fehlenden Konflikte mit mindestens einem Eckquadrat werden numerisch vorgeprüft. 7272 Vorschläge, alle rational bestätigt, null verworfene exakte Checks. Float-Sichtung 3,409 und Gesamtprozess 21,061 CPU-s (`charge_grid_0_bernstein_corner.json`). Der neue Graph hat SHA `eea1d6caa0f4095c9f3c848e7d46d4e8320b5dbd246b10d413a927da928a8433`. Python-Replay und eigener JS-Prüfer rekonstruieren die gespeicherten Vertex-Schranken unabhängig; diese Prüfungen laufen. Die ältere Float-Geometrie wird dadurch nicht automatisch exakt.

**Weitere Pilotfolge:** Die rationalen Eckkanten ergänzen das kleine vollständige Zähl-CNF. Danach dieselbe Schranke für alle Klassenpaare sichten und rationale neue Konflikte speichern. Nur bei weiter graphverträglichen Belegungen werden neue echte Mehrquadratfenster behandelt. Die vollständige SAT-Überdeckung liefert dabei jeweils eine noch nicht ausgeschlossene Auswahl. G1 weiterhin 0/5; kein ganzer Teilbaum und keine G3-Hochrechnung.


**Nachtrag Eckkanten, VERIFIZIERT-EXAKT:** Sämtliche 7272 neuen Eckkanten bestehen Python (12,880 CPU-s) und unabhängiges JS mit eigener bivariater Polynomrekonstruktion (135,202 CPU-s). Zertifikats-SHA `81d111103a463628a669449a82ffa36d0893e451f5b378e351e74b423c2b4d1d`. Der Zähl-CNF-Pilot mit 6810 davon tatsächlich aktiven Kanten bleibt SAT; Solver 0,920 / vollständiger Zeugencheck 2,963 CPU-s. Keine Graphkonflikte, maximale ursprüngliche Modellverletzung null. Kein ganzer Ausschluss.

**NUMERISCH, ganze Paarsichtung:** Der Tensor-Bernstein-Vorfilter findet über alle Klassen weitere 1273559 Konflikte, zusätzlich zu den Eckkanten. Vorfilter 25,990, gesamte numerische Graph-/Zeugenspeicherung 36,164 CPU-s. Graph-SHA `448434445305551160108ea5b522404e1a5c9636a1acbf24ae9756832f7acbe9`. Der zunächst begonnene vollständige rationale Erzeugerlauf wurde an seiner eigenen bekannten PID 68672 bei Prozess-Schnappschuss 330,58 CPU-s beendet: 1,27 Millionen Kanten werden vor einem Ganzknoten-G1 nicht vollständig exakt skaliert. Seine partiellen rationalen Zwischenergebnisse sind nicht registriert und liefern kein Zertifikat. Der numerische Pilot wurde separat reproduziert und speichert sämtliche Vertex-Vorschläge. Die ganze rationale Graphprüfung wird nach einem notwendigen numerischen Ganzknotenabschluss gezielt geplant. Zwei vollständige SAT-Piloten mit diesen neuen NUMERISCHEN Kanten laufen, einmal nur mit Zählzeilen, einmal mit sämtlichen Ladungszeilen. Keine dieser zusätzlichen 1273559 Kanten wird schon als VERIFIZIERT-EXAKT ausgegeben.


## 55. Gemeinsame Dreiquadrat-Geometrie und Neigungszählprofil

**VERIFIZIERT-EXAKT:** Der ganze rationale äußere SAT-Zeugenbereich aus dem vollständigen Bernstein-Graphen schließt in einer positiven Polynomsumme an der Wurzel, kein Teilungsbaum nötig. Es genügen die Labels 8/9/12: zwei Wandquadrate und ein Innenquadrat. Alle drei Paare sind im endlichen notwendigen Modell einzeln verträglich. Die gemeinsame Zentrumslage ist dennoch unmöglich. Die reduzierte Karte mit drei Labels besteht Python und unabhängig JS, SHA `86b0b52d94eab01f081b2dca91f05eb659ef36f870a82d8b01e1fbf6e9c0b0d6`; Erzeugung 0,447, Python-Replay 0,431 CPU-s. Die ganze Siebzehnkarte besteht beide Prüfer, SHA `2d33c66929a9c4e614bea8af88a5e49e9c7a099a110ab5b717b8c3c7d19f8bf3`, Erzeugung 20,064 / Python 19,442 CPU-s. Jede Aussage betrifft ausdrücklich ein Fenster, keinen ganzen Testknoten.

**NUMERISCH, reines Neigungszählprofil:** Lageboxen unverändert, Winkelbänder um die konkrete SAT-Zählung. Innen 7 bei 40–45°, Mid 2 bei 40–45°, 2 bei 5–10° und 2 bei 0–5°, Ecken 2 bei 0–5° und 1 bei 5–10°, Hug 1 bei 0–5°. Kettenenden werden rational nach außen gerundet; Liste in `charge_grid_0_sat_count_bern_all_profile_definition.json`. Der begrenzte Profil-LP-Lauf endet offen: 76 Iterationen, M−need=+0,034613888 bei need=4; mit vollständiger anschließender Klassenbepreisung UB−need=+0,082913648. 223,5 CPU-s. Diese Profilnormalisierung und die eingeengten Klassen machen den Wert nicht direkt mit der ursprünglichen Ganzknotenlücke bei need=6 vergleichbar. Keine Verbesserung als Ganzknotenabschluss ausgewiesen.

**BEWIESEN – analytische Wand-Dreieck-Bedingung:** `WAND_DREIECK_ABSTAND_BEWEIS.md` kombiniert zwei erzwungene Trennrichtungen und zwei Wandbedingungen mit winkelabhängigen, nichtnegativen Faktoren. Innen-x und beide Wand-y verschwinden identisch. Die verbleibende notwendige Bedingung enthält Innenhöhe und den Abstand der beiden Wandzentren. Für Poseboxen entstehen 45 Tensor-Bernstein-Koeffizienten vom Grad 4/2/2. Jede der übrigen sieben Trennrichtungen pro Wand-/Innenpaar muss separat streng ausgeschlossen werden. Diese Beweise verwenden volle Einheitsquadrate, keine Ladungs-Cores. Die resultierende Belegungsklausel ist ¬x_A∨¬x_B∨¬x_R.

**NUMERISCH – vollständiger Test-0-Pilot:** Alle vier Wände und beide Winkelvorzeichen, nur derzeit aktive Posen und noch paarweise graphverträgliche Dreier. 150134 zusätzliche Dreierverbote, Sichtung 15,322 CPU-s. Vorfilter-Vorschläge bleiben NUMERISCH. Die ersten 50 sind rational bestätigt, keine exakte Fehlbestätigung; Gesamtprozess einschließlich Sichtung 17,708 CPU-s, gespeicherter Python-Replay 1,210 CPU-s. Ein eigener JS-Prüfer rekonstruiert die ursprünglichen Vertex-/Wandpolynome und die winkelabhängigen Multiplikatoren, nicht die reduzierte Erzeugerformel. Das konkrete erste Zeugenverbot besteht bereits JS mit 0,339 CPU-s. Der unabhängige 50er-Replay ist separat gespeichert. Die komplette rationale Bestätigung aller 150134 folgt erst bei einem ganzen notwendigen numerischen Ausschluss.

| Testknoten | letzte vergleichbare ursprüngliche Klassenlücke | neues notwendiges Modell / Fenster | ganzer Knoten geschlossen? | Pilotaufwand |
|---|---:|---|---|---|
| f10_c3 r.2.4.3 | +0,183620906 | Neigungsprofil offen; Drei-Fenster exakt zu; 150134 globale Dreierverbote | nein, SAT-Pilot läuft | Profil 223,5 CPU-s; Dreiersichtung 15,322 CPU-s |
| f10_c3 r.1.5 | +0,125550097 | neuer Dreierpilot noch nicht übertragen | nein | — |
| f9_c4 r.0.5.3.1 | +0,109731593 | neuer Dreierpilot noch nicht übertragen | nein | — |
| f10_c3 r.0.5 | +0,124795112 | neuer Dreierpilot noch nicht übertragen | nein | — |
| f10_c2 r.4.4.3 | +0,102877156 | neuer Dreierpilot noch nicht übertragen | nein | — |

**G1 0/5, Ganzknoten-G2 und G3 OFFEN.** Die gewählten Fenster, eine vollständige Sichtung einer Verbotsfamilie und ein vollständiges notwendiges Boolesches Modell werden nicht zu einer vollständigen geometrischen Klassenüberdeckung aufgewertet. Nachtrag §54: Zählmodell mit sämtlichen NUMERISCHEN Bernstein-Kanten bleibt SAT (Solver 1,408 / Zeugenreplay 4,171 CPU-s); derselbe volle Ladungspilot endet nach seiner Begrenzung UNKNOWN, Solver 205,233 und Steuerung 2,020 CPU-s, kein Widerspruch. Das neue Dreiermodell ergänzt beide Varianten.


**Nachtrag, Dreiermodelle:** Der Wandpilot bleibt im vollständigen Zähl-CNF SAT, 1,305 Solver-/4,307 Zeugenreplay-CPU-s, ursprüngliche Modellverletzung null. Der volle Ladungspilot endet UNKNOWN, 145,700 Solver-/1,445 Steuer-CPU-s; partielle LRAT-Datei kein Widerspruch. Das neue Zeugenfenster schließt mit 22 Blättern, keine offenen, Python und JS PASS (SHA `7c8c347083a8e90f3c16ab4da8f7e8b77af7a05a7c4a2aeaeead497d06662be8`, Erzeugung 21,695 / Python 18,234 CPU-s). Sieben beteiligte Labels genügen; reduzierte Karte fünf Blätter, beide Replays PASS (SHA `eb295a38ce21183429eca4d4662fb54a1c6d821d44348ef84c17979467a05ab5`, Erzeugung 1,421 / Python 1,235 CPU-s). 50/50 rationale Wand-Dreierverbote bestehen unabhängiges JS (4,038 CPU-s).

**BEWIESEN, allgemeine Boxvariante:** Die Wandzeilen dürfen durch nichtnegative Boxfaktoren D_A(y_A-l_A) und D_B(y_B-l_B) ersetzt werden. Die übrige Identität und beide erzwungenen Trennrichtungen bleiben erhalten. In Zertifikaten `box_lower=true`; beide Prüfer rekonstruieren die Boxfaktoren aus den gebundenen Domänen. Beweisnachtrag in `WAND_DREIECK_ABSTAND_BEWEIS.md`.

**NUMERISCH / OFFEN, Umfangkontrolle:** Die erste allgemeine Sichtung findet je Symmetriezweig eine Million Rohvorschläge; alle acht Zweige erreichen die gewählte Stufengrenze. Dies ist keine vollständige Sichtung. Nur der eigene bekannte Prozess 74701 wird bei CPU-Schnappschuss 295,34 s per SIGINT während der großen JSON-Aufbereitung beendet (`box_triangle_full_storage_abort.json`), kein Ganzzertifikat registriert. Der nächste Pilot verteilt die Auswahl über alle Eigentümerposen (höchstens 64 pro Pose und Symmetriezweig) und speichert Ganzzahldaten komprimiert. Jeder verwendete Ausschluss muss später unabhängig exakt geprüft werden. Ein ungeprüfter Float-Graph wird niemals durch sein neues Format zum Beweis.

**NUMERISCH, größere Siebenkarte:** Zusammenfassen beider Winkelvorzeichen um 45° mittels äquivalenter Vierteldrehung ergibt 84 geschlossene und 212 offene Blätter in 14,012 CPU-s. Kein vollständiger Abschluss, nicht als Regel benutzt. Die bereits exakt geprüfte engere Siebenkarte bleibt erhalten.


## 56. Rationale Projektionsketten und gruppierte geometrische Muster

**BEWIESEN:** `PROJEKTIONSKETTEN_BEWEIS.md` zeigt eine notwendige Schranke für x, y, x+y oder x−y zwischen zwei Quadratzentren. Jede der acht gerichteten Seitennormalen wird separat exakt verworfen oder liefert dieselbe skalare Untergrenze. Die übrige Koordinate wird über ihre ganze äußere Box abgeschätzt. Eine negative rationale Kreissumme der daraus entstehenden Differenzbedingungen ist ein geometrischer Widerspruch. Der Float-Vorfilter ist keine Beweisprämisse. Ein Kettenblatt betrifft alle ganzen Poseboxen seiner verwendeten Quadrate; weitere Quadrate bleiben beliebig.

**VERIFIZIERT-EXAKT, erster Kettenpilot:** Alle 100 verschiedenen gespeicherten SAT-Belegungsfenster aus den Kartenpiloten schließen durch eine Kette. 32 Kreise verwenden fünf Posen, 50 vier Posen und 18 drei Posen; 67 benutzen y, 33 x. Wiederholte Kreise in verschiedenen Fenstern werden damit nicht zu verschiedenen Ausschlussmustern erklärt. Erzeugung 7,515 CPU-s, Python-Replay 3,605 CPU-s, unabhängiger JS-Replay 25,301 CPU-s. SHA `4245ebf892c703570c43a641e4383362d28b8617d6af38f63805d85ac3a0d0b0`. JS rekonstruiert rohe Vertex-Trennpolynome und eigene Tensor-Bernstein-Koeffizienten. Beide Prüfer benötigen für jedes Paar sämtliche acht Richtungen und summieren den ganzen Kreis rational.

**Vorangegangene gemessene Piloten:** Eine über alle Eigentümerposen verteilte allgemeine Box-Dreiersichtung erzeugt 1717978 neue NUMERISCHE Dreierverbote in 94,016 CPU-s. Die ersten 50 bestehen Python und JS exakt (1,269 / 4,933 CPU-s, SHA `6799fb1f93e0bc7826536bc3a78d14bcde6717af4ac9485940d590c8e63d9ea8`). Das vollständige endliche Zählmodell mit diesen Verboten bleibt SAT, 82066 Variablen / 4229098 Klauseln. Solver 1,786, vollständige Zeugenprüfung 6,699 CPU-s, keine Verletzung der Quellzeilen. Der alte JSON-Sichtungsabbruch erforderte nach SIGINT noch SIGTERM an derselben eigenen PID 74701; letzter CPU-Schnappschuss 353,25 s. Kein Zertifikat aus dem abgebrochenen Lauf registriert.

**Lokale Kartenüberdeckung:** Die ersten 20 und anschließend 80 vollständigen Belegungsfenster schließen, 253,860 / 733,561 CPU-s einschließlich SAT und Kartenerzeugung. Einschließlich einer vorab geprüften Siebenkarte entstehen 101 lokale Klauseln. Das Journal des ersten Piloten mit 21 Karten besteht Python, JS und die vollständige Bindung an Poseboxen sowie den unveränderten Basis-CNF-Körper: 41,393 eigene / 105,887 JS-CPU-s. Der zweite Journalbatch ist noch nicht separat unabhängig durchgeprüft. Keiner der 100 Zeugen verletzt die zwei global wiederbepreisten Bprof/F1prof-Gewichtsfelder; ein erneutes bloßes Nachlegen dieser Felder ist deshalb nicht die Fortsetzung.

**NUMERISCH / rational lokal erzeugt, weitere Suche:** Der neue Kettenloop schließt 29 weitere Belegungsfenster, bevor eine Karte am begrenzten Budget offen bleibt (165 geschlossene / 6 offene Blätter). Gesamter Pilot 119,745 CPU-s. Diese einzelne offene Karte wird mit größerem begrenztem Kartenbudget weiterbehandelt. Keine Restbelegung und keine ganze Wurzel als geschlossen ausgegeben.

**Rational erzeugte Gruppierung, exakte Prüfung läuft:** Ein gemeinsamer äußerer Kettenbereich kann statt einer Pose je Quadrat ganze disjunkte Gruppen von Posen umfassen. Nach jeder Erweiterung wird der ganze Kettennachweis erneut rational durchgeführt. Der erste Pilot enthält Gruppen mit 3 / 15 / 22 / 37 / 21 Posen und damit 769230 kartesische Kombinationen. Das zählt auch bereits anderweitig unmögliche Kombinationen mit; es ist kein gemessener zusätzlicher SAT-Gewinn. Für die Verwendung werden alle Poseboxen und ihre ganzen Stückvereinigungen an die Gruppenhüllen gebunden und die Gruppe unabhängig in JS geprüft.

| Testknoten | letzte vergleichbare ursprüngliche Klassenlücke | neuer gemessener Pilot | ganzer Knoten geschlossen? | Aufwand |
|---|---:|---|---|---|
| f10_c3 r.2.4.3 | +0,183620906 | 100/100 lokale Ketten exakt zu; weitere 29 Fenster zu, nächste Karte offen | nein | erster Kettenpilot 7,515 CPU-s; nächste Suche 119,745 CPU-s |
| f10_c3 r.1.5 | +0,125550097 | neue Kettenmethode noch nicht übertragen | nein | — |
| f9_c4 r.0.5.3.1 | +0,109731593 | neue Kettenmethode noch nicht übertragen | nein | — |
| f10_c3 r.0.5 | +0,124795112 | neue Kettenmethode noch nicht übertragen | nein | — |
| f10_c2 r.4.4.3 | +0,102877156 | neue Kettenmethode noch nicht übertragen | nein | — |

**G1 weiterhin 0/5, Ganzknoten-G2/G3 OFFEN.** Exakte lokale geometrische Schlüsse und ein vollständiges notwendiges endliches Modell ersetzen keine vollständige Überdeckung und keinen vollständigen Ausschluss seiner restlichen Belegungen. Die globale Geometriegültigkeit der numerischen Basisgraphen und der normalisierten Posedomänen bleibt separat zu prüfen.


**Nachtrag §56, VERIFIZIERT-EXAKT:** Sämtliche 80 Karten des zweiten Journals bestehen nun Python, JS und die Bindung an ganze Poseboxen und den unveränderten CNF-Basiskörper. 79,830 eigene / 206,306 JS-CPU-s. Zusammen mit dem ersten Journal sind alle 101 ursprünglichen Kartenklauseln lokal exakt bestätigt. Das weitere Kettenjournal mit 29 Klauseln besteht denselben gemischten Replay: 4,233 eigene / 21,106 JS-CPU-s. Gruppenjournal mit zwei Gruppenklauseln plus der erweiterten 304-Blatt-Karte: 8,158 eigene / 20,164 JS-CPU-s, 162 zusätzliche Klauseln und neun reine Oder-Hilfsvariablen. Keine globale Basisgeometrie durch diese Prüfungen bestätigt.

**Neue Blatt-/Klauselsemantik, BEWIESEN:** `GRUPPIERTE_PROJEKTIONSKETTEN_BEWEIS.md` beweist den gruppierten Kettenausschluss und seine exakt äquivalente Boolesche Erweiterung. Ein aktueller erster Gruppennachweis deckt formal 769230 Kombinationen ab, ein zweiter 20412. Beide Python/JS PASS. Ein Pilot über benachbarte Winkelbänder erzeugt zehn verschiedene Gruppenmuster in 20,296 CPU-s; alle zehn bestehen unabhängiges JS, zusammen 3,114 JS-CPU-s. Größtes Muster 1640250 kartesische Kombinationen. Diese Zahlen zählen bereits durch andere Bedingungen verbotene Kombinationen mit und messen keinen Netto-SAT-Gewinn.

**Prüferkontrollen:** Sechs bewusst beschädigte Projektionszertifikate werden jeweils von Python und JS zurückgewiesen: fehlende Richtung, zu große Abstandsforderung, nichtnegative behauptete Kreissumme, unterbrochener Kreis, falscher Ganzknotenstatus und falscher Domänenhash. `projection_chain_negative_controls.json`, alle PASS.

**NUMERISCH / OFFEN, ganze Belegungssuche:** Das Gruppenzählmodell bleibt SAT. Der vollständig klauselngeprüfte neue Zeuge verletzt keine Quellzeile; Solver 43,930 / Prüfung 6,920 CPU-s. Er passt weiterhin unter beide Bprof/F1prof-Kappen (−0,430856 / −0,787761). Sein geometrischer Bereich liefert eine weitere exakte Gruppenkette, 50112 Kombinationen. Folgende live erzeugte Muster schließen ebenfalls per Python und JS, auch mit x+y und x−y. Die Suche läuft weiter; kein Ganzknotenabschluss. Teilweise verletzen spätere reine Zählzeugen ursprüngliche Float-Ladungszeilen. Das Zählmodell enthält diese Ladungszeilen ausdrücklich nicht; ihre geometrischen Ausschlüsse werden trotzdem unabhängig exakt bewiesen.

## 57. Logisch sichere Wiederverwendung von Solverlernen

**BEWIESEN:** `RUP_WIEDERVERWENDUNG_BEWEIS.md` zeigt, warum ausschließlich durch Unit-Propagation implizierte Klauseln auch nach zusätzlichen geometrischen Bedingungen wahr bleiben. RAT-Zeilen und davon abhängige Zeilen werden ausgeschlossen; Erfüllbarkeits-Erhaltung allein genügt für diese Wiederverwendung nicht. Ein partielles LRAT wird ausdrücklich nicht als Widerspruch ausgegeben.

**VERIFIZIERT-EXAKT, Boolesche Folgerungen:** Aus dem vorhandenen partiellen Protokoll zum ersten Gruppenmodell werden 5000 kurze logische Folgerungen gewählt. Ihre gesamte benötigte Herleitung umfasst 25557 RUP-Schritte und 54448 originale CNF-Klauseln. Python rekonstruiert jede originale Literalfolge aus der unveränderten Quell-CNF und prüft jede Unit-Ableitung, 13,510 CPU-s. Unabhängiges JS wiederholt die Quellbindung und sämtliche Ableitungen, 1,304 CPU-s, PASS. SHA `1f0ba2315dbf8cf1bac7e31e265bbdba8955eb7e792fbf1421b9db741dc02d9e`. Die Basisgeometrie bleibt NUMERISCH; die exakte Aussage ist ausschließlich: Die gespeicherte Basis-CNF impliziert alle übernommenen Klauseln.

**OFFEN, Beschleunigung:** Die Folgerungen werden zusammen mit den bereits exakt geprüften Gruppenmustern in einer eigenen endlichen Pilotkopie weiterverwendet. Ein erster neuer Zeuge wird geometrisch ausgeschlossen. Eine isolierte Beschleunigungsmessung liegt noch nicht vor; bei gleichzeitig ergänzten geometrischen Mustern wird kein angeblicher Faktor aus verschiedenen Suchzuständen berechnet.

**G1 weiterhin 0/5.** Kein ganzer Testknoten, kein neuer Teilbaum-Replay, keine Skalierungsaussage für die 14 Wurzeln. Diese logisch und geometrisch exakt geprüften Hilfsklauseln ergänzen die Suche, ersetzen deren vollständigen Abschluss nicht.


## 58. Winkelgekoppelte Wandhöhe in Projektionsketten

**BEWIESEN:** `WANDHOEHEN_PROJEKTIONSKETTEN_BEWEIS.md` benutzt die für jedes enthaltene Einheitsquadrat gültigen Schranken h(t) ≤ x,y ≤ T−h(t). Nach positivem Nennerausgleich werden alle 15 Tensor-Bernstein-Koeffizienten vom Grad (4,2) rational geprüft. Die vollständige Liste der acht Trennrichtungen und der strikt negative Projektionskreis bleiben erforderlich.

**VERIFIZIERT-EXAKT:** 101 von 101 untersuchten lokalen Belegungsfenstern schließen, Python 4,845 und unabhängiges JS 23,522 CPU-s; Erzeugung 9,751 CPU-s. SHA des Zertifikats `charge_grid_0_wall_height_chain_pilot.json`: `88a54cd3143bb4e75a6704f83c6c6c99147dc0de8524fc1727809384af866d6e`. Darunter ist das zuvor nur mit 304 Intervallblättern geschlossene Fenster. 166 Paarbelege benutzen die neue Wandhöhenform. Zehn gruppierte Muster über benachbarte Winkelbänder bestehen ebenfalls Python und JS. Die zuerst gefundenen Kreise wechseln dabei; eine größere Nettoüberdeckung wird daraus nicht behauptet.

## 59. Kompakte gemeinsame Ladungsschaltung und Gruppenschleifen

**BEWIESEN, Boolesche Semantik:** `GRUPPIERTE_LADUNGSSCHALTUNG_BEWEIS.md` zieht je Klasse ihr vorhandenes Koeffizientenminimum ab und gruppiert identische verbleibende ganzzahlige Kosten. Abgerundete Kosten und aufgerundete Kappen sind notwendige Bedingungen. Die Klassenanzahl begrenzt die jeweiligen Zählworte; hohe Bits dürfen daher entfallen. Keine neue geometrische Ladung wird behauptet. Die Quellladungen sind in dieser Schaltung noch FLOAT.

**NUMERISCH:** Alle zwölf vorhandenen Quell-Ladungszeilen ergeben 289265 Variablen und 5183381 Klauseln; Erzeugung 5,365 CPU-s. 108 kleine vollständig aufgezählte Schaltungskontrollen stimmen mit dem Solver überein. Das volle Modell bleibt SAT: Solver 504,776 und Prüfung 8,760 CPU-s; alle Klauseln erfüllt und keine Quell-LP-Zeile verletzt. Der Zeuge ist keine Packung. Sein Lagefenster besitzt eine lokale Gruppenkette mit 1144 kartesischen Kombinationen.

**VERIFIZIERT-EXAKT, lokale Geometrie und Klauselerweiterung:** Die zweite Gruppenschleife ergänzt 48 geometrische Schnitte, 1831,644 CPU-s, ohne ganzen Abschluss. Das vollständige Python/JS-Journal und die bytegenaue Erweiterung bestehen, zusammen 35,285 CPU-s. Die RUP-gestützte Schleife ergänzt 68 Schnitte in 1831,677 CPU-s; ebenfalls kein Ganzabschluss. Alle verwendeten Gruppen wurden vor Einbau einzeln mit Python und JS geprüft; ihr zusammenhängendes Erweiterungsjournal wird zusätzlich geprüft. Ein isolierter Beschleunigungsfaktor ist damit nicht belegt.

## 60. Vollständige wandhöhenabhängige Paarkonflikte

**BEWIESEN:** `WANDHOEHEN_PAARKONFLIKT_BEWEIS.md` kombiniert gültige Lageendpunkte mit h(t) und T−h(t) in den rohen Vertex-Trennbedingungen. Für jede der acht möglichen Seitenrichtungen genügt ein Vertex mit strikt negativem rationalem Bernsteinmaximum. JS rekonstruiert die rohen Polynome unabhängig und kürzt die Nenner durch exakte Polynomdivision.

**NUMERISCH:** 1572 neue Eck-Paarkonflikte aus 132810 untersuchten Paaren und anschließend 26373 weitere Rahmen-Paarkonflikte aus 4771078 Paaren. CPU insgesamt 12,886 beziehungsweise 35,998 Sekunden. Die ersten jeweils 50 sind **VERIFIZIERT-EXAKT** mit Python und JS, ohne Prüffehler. Zusätzlich wird das konkrete Paar 921/9716 des vollen Ladungszeugen unabhängig exakt ausgeschlossen: größtes Bernsteinmaximum etwa −0,00087768. Das ist ein bewiesener geometrischer Ausschluss dieses Zeugenfensters.

**OFFEN:** Das volle Ladungsmodell plus aktive neue Kanten umfasst 5207738 Klauseln. Der Solver beendet sein Budget mit UNKNOWN, 849,382 CPU-s; das partielle LRAT von 5604694589 Bytes ist kein Widerspruchszertifikat. Kein ganzer Testknotenabschluss.

## 61. Exakter Eckkontakt statt seiner Intervallhülle

**BEWIESEN, bedingt auf die Ecknormalform:** `ECKKONTAKT_PAARKONFLIKT_BEWEIS.md` setzt die Kontaktkoordinate als h(t) oder T−h(t) ein. Am Nullwinkel bleiben beide Kontaktachsen erhalten; die bevorzugte Gleichung gilt auf einem Nullwinkel enthaltenden Band nur, wenn die andere Kontaktkoordinate außerhalb der Lagebox liegt. Die Anwendung setzt eine klassenverträgliche Normalisierung samt Überdeckungsbeweis voraus.

**VERIFIZIERT-EXAKT, lokale bedingte Paare:** 270 Posen liefern verwendbare Kontaktgleichungen. Unter 106728 noch nicht ausgeschlossenen Paaren entstehen sechs zusätzliche Konflikte; alle sechs bestehen rationale Python-Prüfung und unabhängiges JS. Erzeugung 11,915 CPU-s, Prüfung 0,477 / 1,153 CPU-s. Zertifikat SHA `00a0d88fa4aeddf5b8db27429ddb167751ad180d04420a5aaf26312a2cb213fd`. Dieser geringe Zusatzgewinn reicht nicht für G1.

### Ganzknoten-Pilotstand nach diesen Ergänzungen

| Testknoten | bisherige LP-Lücke | ganzer Abschluss | neuer Befund |
|---|---:|---|---|
| f10_c3 r.2.4.3 | +0,183620906 | OFFEN | lokale Ketten und Paare exakt; volle notwendige endliche Suche SAT/UNKNOWN |
| f10_c3 r.1.5 | +0,125550097 | OFFEN | neue globale Übertragung noch nicht durchgeführt |
| f9_c4 r.0.5.3.1 | +0,109731593 | OFFEN | neue globale Übertragung noch nicht durchgeführt |
| f10_c3 r.0.5 | +0,124795112 | OFFEN | neue globale Übertragung noch nicht durchgeführt |
| f10_c2 r.4.4.3 | +0,102877156 | OFFEN | neue globale Übertragung noch nicht durchgeführt |

**G1: 0/5. G2 für ganze Teilbäume: OFFEN. G3: keine tragfähige Hochrechnung.** Die alten LP-Lücken sind keine Lücken der Booleschen Modelle. Alle 14 Wurzeln bleiben durch diese Arbeit offen; die analytische Arbeit wird fortgesetzt. Stand dieser Fortschreibung: 04.10.2026 03:04:01 CEST.


## 62. Gemeinsame Projektionen und direkte Ladungspropagation

**BEWIESEN:** `RATIONALE_PROJEKTIONSRICHTUNGEN_BEWEIS.md` und `GEMEINSAME_PROJEKTIONEN_BEWEIS.md` führen weitere rationale Richtungen sowie gemeinsame x/y-Variablen ein. Nichtnegative rationale Multiplikatoren werden vollständig mit Restkoeffizienten gegen die Lagebox geprüft. HiGHS liefert nur Vorschläge.

**VERIFIZIERT-EXAKT, lokale Fenster:** Die zwölf zusätzlichen Richtungen schließen 62/100 untersuchte Fenster (Erzeugung 8,096 CPU-s; Python 3,394; JS 16,548). Die gemeinsame Projektion schließt 100/100, darunter 62 mit gemischten Richtungen (Erzeugung 24,606; Python 11,017; JS 40,976 CPU-s). Drei Gruppenzertifikate bestehen, jedoch nur zwei verschiedene Gruppenmuster; kartesische Anzahlen sind keine Nettoüberdeckung. Kein ganzer Testknotenabschluss.

**VERIFIZIERT-EXAKT:** Das vollständige Journal der 68 zusätzlichen RUP-Gruppenschnitte besteht ebenfalls: 3494 Klauseln, 236 Hilfsvariablen; Python 24,897 und JS 25,714 CPU-s.

**BEWIESEN, Boolesche Folgerungen:** `LADUNGSSCHWELLEN_BEWEIS.md` und `DIREKTE_LADUNGSPROPAGATION_BEWEIS.md` begründen Zählschwellen bzw. Überladungsklauseln für vorhandene ganzzahlige Kosten. Die ursprünglichen Quell-Ladungszeilen dieses Suchmodells sind weiterhin NUMERISCH. 1792 kleine Schwellenkontrollen und 500 direkte Propagationskontrollen einschließlich Unterbrechung/Fortsetzung bestehen. Ein unabhängiger Python/JS-Replay bestätigt 908105 Überladungsklauseln des gesicherten Journalpräfixes. Er beweist deren Boolesche Folgerichtigkeit, keinen geometrischen Ganzabschluss.

**Quellenkopie:** Nach der ausdrücklichen generellen Nutzerfreigabe wurden 164 Dateien mit 1484518 Bytes aus dem offiziellen CaDiCaL-Tag rel-2.1.2 bezogen, je Datei gegen Länge und Git-Blob-SHA1 geprüft. Manifest: `data/cadical_2_1_2_download_manifest.json`. Bibliotheken wurden ausschließlich unter `vendor/cadical-2.1.2/build-local` erzeugt. Keine System- oder venv-Installation und keine Veröffentlichung.

## 63. Sicherung bei Wechsel der Nutzerpriorität

Auf ausdrücklichen Nutzerwunsch werden die alten f10_c3-Piloten beendet und der Fokus auf **f11_c3 und f10_c4** gelegt. Nur die eigenen PIDs 99421, 2176 und 4110 wurden mit SIGINT beendet; alle drei Prozesse endeten mit −2.

Die unveränderten CNF-Dateien und vollständigen Geometriejournale sind durch `data/*_interrupted.json` mit SHA-256 gesichert. Letzte beobachtete CPU-Werte sind Untergrenzen: Wand-Inkrementalschleife 2532,020 s (91 Journaleinträge), Schwellen-Inkrementalschleife 1539,541 s (80), direkte Ladungspropagation 763,719 s (90). **Keiner meldete UNSAT.** Die direkten Ladungsklauseln liegen in einem getrennten Journal; die Arbeits-CNF allein enthält sie nicht vollständig. Einige spätere Belegungen verletzen ursprüngliche Float-Zeilen um etwa 0,0062, was durch die konservative ganzzahlige Rundung zugelassen wird. Die lokalen Geometriebelege bleiben davon unabhängig.

## 64. Neuer Fokus und analytischer Arbeitsplan

Plan: `PLAN_F11C3_F10C4.md`. Nach dem gelesenen Mac-Bericht ist f11_c3 r.0 bereits exakt geschlossen; die offenen Wurzeln sind r.1/r.2 sowie f10_c4 r.0. Der bestehende SEMI-Burns-Satz schließt nur seine genau definierten Taschencharts. Die Übertragung von breiten Wurzelprofilen in diese Charts bleibt OFFEN. Der Zensus `data/focus_open_nodes_census.json` enthält 801 eindeutige offene Knoten-IDs aus überlappenden Spiegelbäumen (447 f10_c4, 354 f11_c3); dies ist ausdrücklich keine disjunkte Restfront. Davon besitzen 109 mindestens acht ausreichend lokalisierte Quadrate nach der Sichtungsgrenze 0,12/8°. Die Sichtung ist NUMERISCH und wird vor jeder Anwendung exakt konkretisiert.

**Abnahme unverändert:** Keine neue ganze Wurzel ist durch unsere Arbeit geschlossen. Der alte G1-Stand bleibt 0/5; lokale Beweise werden nicht als Ganzknotenabschluss gezählt.


## 65. Elementarer analytischer Burns-Taschensatz

**BEWIESEN:** `BURNS_TASCHE_ANALYTISCH_BEWEIS.md` eliminiert die acht Zentren durch zwei Projektionsketten, einen Strut und eine obere Wandbedingung. Sieben gerichtete Mindestabstände mit gewichteter Fehlersumme ≤7/200000 ergeben **L > T + 77/6400000**. Es sind keine gemeinsamen Quadratwinkel oder achsenparallelen Rahmenquadrate vorausgesetzt; die sieben Abstände müssen allerdings bewiesen werden. Die bekannte Funktion h(b) wird nach t=tan(b/2) durch ein positives Quadrat plus 237/1600000 abgeschätzt. Keine Root-Isolation und kein Float-LP im Gültigkeitsbeweis.

**VERIFIZIERT-EXAKT:** Python/Sympy rekonstruiert die Polynome; unabhängiges JS/BigInt bestätigt die vollständige Identität und alle rationalen Vergleiche. Vier Manipulationskontrollen werden abgelehnt. Zertifikat `data/burns_pocket_elementary_positive.json`, SHA `347d934f63c26c7f60a4c7ce909ca42f666bd52ccb91c4db470af877c5101401`. Die geometrische Ableitung ist gesondert im Beweis ausgeführt. Die Übertragung der sieben Abstandsvoraussetzungen auf ganze Wurzelprofile bleibt OFFEN.

## 66. Neue neigungsabhängige Wandkapazität

**BEWIESEN:** `WAND_NEIGUNG_KAPAZITAET_BEWEIS.md`: Zwischen zwei Eckquadraten im Wandstreifen y≤4/5 mit |tan(θ/2)|≤1/100 liegt höchstens ein weiteres Wandquadrat mit |tan(θ/2)|≥2/5. Beide Endquadrate müssen die Lageenden belegen; für gemischte Winkelvorzeichen gilt die Regel ebenfalls. Die Widerspruchsmarge ist 194172994828441/609000000000000000. Das ist eine echte Vier-Quadrate-Regel mit Winkelvoraussetzungen, keine Ladung Γ_Paar=2.

**VERIFIZIERT-EXAKT:** Python/Fraction und unabhängiges JS/BigInt bestätigen die Höhen-, Komponenten-, relativen Winkel- und Breitenvergleiche; vier Manipulationen werden abgelehnt. Zertifikat `data/wall_two_corner_high_tilt_capacity.json`, SHA `cb65ab1252ae34422c532c9746c3c56dc4d890d67d760f6742a7d0440967d5e9`. Die Regel wird nicht ohne Nachweis ihrer konkreten Klassenbindung eingesetzt.

## 67. Physische D4-Bildüberdeckung im neuen Fokus

**BEWIESEN:** Format und Vollständigkeitsargument in `TIED_D4_PROJEKTIONSBLATT_BEWEIS.md`. Jedes behaltene Quadrat besitzt acht physische Bilder; ein gemeinsamer D4-Anker und die Sortierung identischer Slots sind zulässige Symmetrien. Rationale Paar-, Projektions- und vollständige lokale Quadratkarten schließen Teilbelegungen. Ein unabhängiger endlicher Auswahlreplay ist vor jedem Ganzknotenabschluss nötig.

| Pilot | behaltene Quadrate | Paarbelege | neue geometrische Karten | Ganzknotenabschluss | gemessene CPU |
|---|---:|---:|---|---|---:|
| f10_c4 Zensus 0, Unterpackung | 16 | 712 | erste Bildbelegung bleibt offen | OFFEN | 15,156 s |
| f11_c3 r.1, Zensus 33, Unterpackung | 14 | 640 | erste Bildbelegung bleibt offen | OFFEN | 3,687 s |
| f10_c4 Zensus 0, alle Quadrate, 16 Richtungen | 17 | 768 | zwei Projektionsketten, weitere Belegung offen | OFFEN | 136,813 s |
| f10_c4 Zensus 0, alle Quadrate, 24 Richtungen und Sortierung | 17 | 768 | eine Kette, weitere Belegung offen | OFFEN | 14,522 s |
| konkrete übrige f10_c4-Bildbelegung | 17 | rohe vollständige Trennbedingungen | **3200/3200 Blätter exakt zu** | nur diese Bildbelegung | Erzeugung 75,742 s; Python 8,391 s |

Der unabhängige JS-Prüfer bestätigt denselben vollständigen lokalen Abschluss. Zertifikat SHA `9c1d4e159d9a15400ebaae82e4195a471eddfc5fac842e1ec78518e4b394c039`. Der laufende f10_c4-Überdeckungspilot ergänzt weitere vollständig geprüfte Bildbelegungen; dies ist bislang kein ganzer Knotenabschluss.

Der unabhängige D4-Prüfer bestätigt für den f11_c3-Unterpackungspiloten ausdrücklich eine offene Auswahl. Ein Null-Domänenfehler in seiner neuen endlichen Propagation wurde vor einer Abschlussbehauptung korrigiert; die anschließende Prüfung ist PASS_PARTIAL.

**Analytische Vereinfachung:** Vor der Bilderzeugung wird die kanonische Lagebox mit [m,T−m]² geschnitten, m=min(h(a),h(b)). Der Zähler von h(t)−m ist konkav und an beiden Bandenden nichtnegativ; somit ist der Schnitt BEWIESEN. Die vorhandene exakte Eckbegradigung bis |tan(θ/2)|≤17/100 wird nur benutzt, wenn die ursprüngliche Klasse (1/2,1/2,0) enthält. Dieser vorgeschaltete Existenzschritt wird im Zertifikat explizit gespeichert.

Der erste f11_c3-Pilot mit unnötig breiten Anfangsboxen wurde dafür gezielt ersetzt: ausschließlich sein eigener Kindprozess PID 11548 wurde nach Prüfung von PID, Eltern-PID und exakter Kommandozeile mit SIGINT beendet. Quittung `data/focus_f11c3_wall_tightening_restart.json`. Kein Abschluss dieses unterbrochenen Laufs wird behauptet. Der verbesserte Pilot läuft mit exakt abgeschnittenen Wandboxen.


## 68. Chirale Eckkontakte: neue explizite Blattsemantik und Pilot

**BEWIESEN:** CONTACT_POLYNOM_BLATT_BEWEIS.md definiert den Existenzerhalt für ursprüngliche symmetrische Eckklassen, alle acht physischen Bilder und den neuen Typ `geometric_contact_poly_farkas_v1`. Wandkontakt ist eine ausdrückliche Zusatzhypothese; `contact_substitution=true` darf die Koordinate durch ihre rationale Höhenfunktion eliminieren. Positive Nenner erhalten die notwendige Polynomungleichung. Keine Aussage wird stillschweigend als Ausschluss eines freien Rechtecks verwendet.

**VERIFIZIERT-EXAKT:** Scopekontrollen `data/contact_scope_controls.json`: realisierbares Kontaktquadrat offen, unmögliche Kontaktgleichung geschlossen, sieben Manipulationen von Python und JS zurückgewiesen. Neuer Klassensemantik-/Bildreplay `data/focus_f11c3_contact_cover33_js_verify.json` besteht exakt und bleibt explizit partiell.

| Pilot | erzeugte geschlossene Blätter | offen ohne Budgetlimit | offen durch Limit | Erzeugungs-CPU-s | Ganzknoten zu? |
|---|---:|---:|---:|---:|---|
| f11_c3, Zensus 33, erste nicht durch Kette geschlossene Bildbelegung, Kontaktgleichungen als zwei Taylorzeilen | 102 | 163 | 32 | 150,693836 | nein |

Karte `data/focus_f11c3_contact_cover33_poly1.json`, SHA-256 `ef15ec657c36880a06123cc6cb7ebe81dcfd13abd0ef658cb62054c560a8968f`: Python und unabhängiger JS-Replay bestätigen genau diese partielle Kontaktkarte. Offene Relaxationsblätter sind keine geometrischen Gegenbeispiele. Der vorherige breite Eckpilot wurde wegen tatsächlich offener Relaxationsblätter beendet; eigene PID 12236, Protokoll `data/focus_f11c3_open_relaxation_stop.json`. Es wird nicht weiter bloß über Trennoptionen verzweigt, sondern die analytische Kontaktkopplung verstärkt.

**NUMERISCH, exakter Replay läuft:** f10_c4, Belegung 17 des frühen lokalen Bildpiloten: neun kleine Neigungsintervalle auf beide Vorzeichen erweitert; 2 560 geschlossene / 0 offene Blätter, Erzeugung 65,075433 CPU-s. Dieses rationale Rechteck kann bis zu 512 Bildbelegungen gemeinsam ausschließen. Der neue Produktkarten-Replay wird implementiert; noch kein Ganzknoten- oder Ganzwurzelabschluss.


## 69. Geometrische Bildprodukte statt einzelner Bildbelegungen

**BEWIESEN:** `BILDPRODUKT_BLATT_BEWEIS.md`: ein vollständig ausgeschlossenes rationales Rechteck deckt jede kartesische Kombination seiner enthaltenen physischen Klassenbilder ab. `poly_box_product` speichert die k Gruppen, die Zuordnung zu verschiedenen Quadratkopien und eine exakt geschlossene Geometriekarte. Komplementäre Bildmöglichkeiten liefern eine einzige SAT-Klausel. JavaScript prüft die vollständige endliche Überdeckung unabhängig, Python führt eine getrennte Enumeration aus. Die Ordnung gleicher Klassenkopien darf eine beliebige gespeicherte Bildpermutation verwenden; eine physisch gruppierte Ordnung vermindert doppelte Kopienzuordnungen.

**VERIFIZIERT-EXAKT:** `data/focus_f10c4_poly17_small_angles_union.json`, SHA-256 `478e2294a57389786f2a34355233bb99751ec596ef905b826e64cb863a601137`: 2 560 geschlossene / 0 offene Blätter, Python und unabhängiger JS-Replay PASS. Die symmetrische Erweiterung von neun kleinen Einzelwinkelintervallen enthält 512 kontinuierliche Vorzeichenkombinationen. **Im tatsächlich gebundenen Klassenprofil sind davon nur 16 vollständige D4-Bildbelegungen unmittelbar enthalten**, weil Spiegelung auch die Lage koppelt. Dieser Unterschied wird ausdrücklich beibehalten. Die neue körperorientierte Kopienordnung soll die verbleibenden Umbenennungsduplikate vermeiden; die laufenden Überdeckungen sind noch offen.

Der frühere Einzelbildpilot endete regulär: `data/focus_f10c4_full_cover0_polyloop.json`, 19 neue exakt geprüfte Polynomkarten plus Startkarte, 1 958,760628 CPU-s, Status CPU_LIMIT. Jede verwendete Karte war vorher von Python und JS genau geprüft; der ganze Klassenknoten bleibt offen. Keine Wurzel wurde damit geschlossen.

**NUMERISCH, Richtungsdiagnose:** In zwölf tatsächlich offenen Relaxationsblättern des f11_c3-Kontaktpiloten wird die rationale Taylor-Lücke nach Einfrieren sämtlicher Neigungen am jeweiligen Mittelpunkt stark negativ; erste vier ≈ −0,24935. `data/focus_f11c3_frozen_diagnostic.json` dient nur zur Wahl der Winkelverfeinerung. Ein Einfrieren ist keine gültige Überdeckung. Jetzt wird stattdessen über geschlossene rationale Winkelintervalle vollständig verzweigt.

Korrektur der Engpassdiagnose für Zensus 33: Seine Eckklasse hat bereits k∈[0,53], also ein sehr kleines Winkelband. Der große noch freie Winkel gehört zu hugR (k∈[0,2486]); die Kontaktfassung alleine verengt ihn nicht.


## 70. Analytische Nachbarwand-Neigungsgrenze

**BEWIESEN:** `NACHBARWAND_NEIGUNG_BEWEIS.md` schließt sämtliche acht möglichen Trennnormalen zweier Einheitsquadrate aus, wenn ein Anschmiegungsquadrat zu stark zur besetzten Nachbarwand geneigt ist. Die vollständigen rationalen Lagebedingungen stehen dort; positive Neigung erzwingt tan(θ/2)<1/25, negative Neigung |tan(θ/2)|<3/25. Die Grenzen sind chiral verschieden und werden nach gemeinsamer D4-Transformation gespeichert. Diese neue Ungleichung schließt die künstlich breite Neigungsmischung des fraglichen Paares direkt ab.

**VERIFIZIERT-EXAKT (Konstanten-/Polynomanteil):** `data/adjacent_wall_tilt_cap_constants.json`, SHA-256 `72e5aacd567e550e162fd130de8cc55575c0c57bf6557f38a53df79325e72519`: positive Richtung durch eine explizite quadratische Quadratsumme mit Rest 217/2000; negative Richtung durch fünf strikt positive Bernstein-Koeffizienten auf dem ganzen Intervall [3/25,20711/50000]. Python `adjacent_wall_tilt_caps.check_constants` und unabhängiger JS-Replay `adjacent_wall_tilt_math.js` bestehen. Der analytische Trennachsenschluss steht gesondert im Beweistext. Der Konstantenreplay alleine wird nicht als Ganzknotenabschluss ausgegeben.

In der ersten f11_c3-r.1-Bildbelegung ist die neue Zeile für Quadrat 0 / Nachbar 2 gültig, Grenze 1/25. Im ersten r.2-Piloten ist sie für Quadrat 16 / Nachbar 1 gültig, Grenze 3/25. Die tatsächlichen Indizes und Vorzeichen werden aus den physischen Kästen rekonstruiert. Noch keine Aussage über andere Bildbelegungen ohne diesen Nachweis.

Die reine Winkelverfeinerung ohne die neue Zeile endete bei r.1 mit 3 128 geschlossenen und 104 durch Limits offenen Blättern, 674,054341 CPU-s; r.2 mit 1 949 geschlossenen und 519 Limitblättern, 400,094050 CPU-s. Keine tatsächlich als offen erklärte geometrische Stellung, aber beide Karten bleiben unvollständige Beweise. Der neue Pilot benutzt die analytische Zeile und explizite, exakt replaybare Winkelkontraktion.

## 71. Unterpackungskarten und gemeinsame D4-Übertragung

**BEWIESEN:** Ergänzung in `BILDPRODUKT_BLATT_BEWEIS.md`: Eine ausgeschlossene freie Karte einer Unterpackung bleibt unter einer gemeinsamen D4-Isometrie ausgeschlossen. `poly_d4_box_product` verlangt die explizite Symmetrie, verschiedene Quadratkopien und exakte Enthaltenheit jeder Bildgruppe im übertragenen Kartenkasten. Kontakte und Klassenrestriktionen sind ausgeschlossen. Die Unterpackung muss die Ankerkopie nicht enthalten.

**VERIFIZIERT-EXAKT:** Beide folgenden f10_c4-Karten brauchen nur die 16 lokalisierten Quadrate; das freie siebzehnte Quadrat wird weggelassen. Python und unabhängiges JS prüfen den gesamten geometrischen Teilbaum. Die ursprünglichen Klassen bleiben durch Quellsnapshot und SHA gebunden.

| Karte | Quadrate | geschlossene / offene Blätter | Erzeugungs-CPU-s | Geltungsbereich |
|---|---:|---:|---:|---|
| `focus_f10c4_sub16.json` | 16 | 480 / 0 | 13,924845 | ein freier physischer Unterpackungskasten, acht gemeinsame D4-Bilder |
| `focus_f10c4_sub16_complete1.json` | 16 | 2240 / 0 | 23,085796 Fortsetzung; Vorgänger 60,006676 | zweiter Unterpackungskasten, acht gemeinsame D4-Bilder |
| `focus_f10c4_poly1_allpairs_refine.json` | 17 | 633 / 0 | 41,346078 | vollständige einzelne Bildkarte |
| `focus_f10c4_allpairs_cover0_poly0_refined.json` | 17 | 1276 / 0 | 385,983113 | weitere vollständige einzelne Bildkarte |

SHA-256 der beiden 16er Karten: `72953552ce6eda3138890d7b1fe6bc5c4f5b83de985eaf8deacfd92d4b5f03d1` und `8b136c04160a6f8134ffbb263466cffb21f8ba4957ec0cf8e380087cb982a613`. Die Fortsetzung schließt die zuvor acht nur durch Budget begrenzten Blätter ohne Winkelteilung. Mehrfaches Berechnen identischer Taylor-Jets beim Bewerten der Trennoptionen wurde durch einen Cache mit identischen relevanten Boxdaten ersetzt; dies verändert keine Ungleichung.

**VERIFIZIERT-EXAKT, partiell:** Neuer eigenständiger Python-Prüfer `tools/verify_tied_projection_cover.py` rekonstruiert Klassen, Normalisierungen, Wandabschnitte, sämtliche D4-Bilder, Paarbelege und jede Polynomkarte frisch. Er enumeriert Kopien der Reihe nach; JS verwendet unabhängige Mengenpropagation und MRV-Verzweigung. Die ältere Überdeckung `focus_f10c4_sub16_d4_cover0.json` bleibt nach Python offen (16 Karten, neun verschiedene Geometriedateien, 10311 besuchte endliche Knoten). Dies ist kein Klassenabschluss.

Ein synthetischer Kontrollknoten mit siebzehn Quadraten in einer einzigen engen Eckklasse wird von beiden endlichen Prüfern vollständig ausgeschlossen. Er heißt ausdrücklich CONTROL und wird weder als f10_c4/f11_c3-Erfolg noch als G1-Knoten gezählt. Der neue reale Überdeckungspilot nimmt die zweite 16er Karte hinzu. Weiterhin **OFFEN:** alle drei priorisierten Wurzeln; ursprüngliches G1 weiterhin 0/5. Noch keine belastbare Hochrechnung G3.


## 72. Neigungsabhängiger polygonaler Hohlraumbeleg

**BEWIESEN:** `NEIGUNGS_KERN_HOHLRAUM_BEWEIS.md` konstruiert aus einem vollständigen Halbwinkelband einen festen rationalen Polygonkern in jedem möglichen Einheitsquadrat. Minkowski-Summen und exakte Facettenschnitte ergeben Lagebereiche, in denen ein anderes Quadrat zwangsläufig überlappt. Das ist keine Kapazitätszelle mit festem Positionsgitter. Die neue Blattart `tilt_core_cavity_v1` schließt einen ganzen freien physischen Kartenkasten aus. `tilt_core_angle_cover_v1` verlangt eine lückenlose rationale Winkelzerlegung; nur eine vollständige Überdeckung ist ein geschlossenes Blatt. Partielle Belege liefern notwendige Winkelgrenzen für genau ihren physischen Kasten. `core_angle_poly_cover_v1` verbindet einen partiellen Winkelbeleg mit einem vollständigen Polynomabschluss seines gesamten verbleibenden Winkelbereichs. Alle Geometrie-, Kontakt- und SHA-Bindungen werden unabhängig rekonstruiert.

**VERIFIZIERT-EXAKT, zwei partielle physische Karten:**

| Karte | Quadrate | ausgeschlossene Winkelzellen / alle | verbleibender Halbwinkel | Erzeugungs-CPU-s | ganzer Klassenknoten zu? |
|---|---:|---:|---|---:|---|
| f10_c4, Zensus 0, konkrete Bildbelegung, freies Innenquadrat | 17 | 10 / 16 | [20711/80000,20711/50000] | 2,010669 | nein |
| f11_c3 r.2, Zensus 37, konkrete Bildbelegung, Anschmiegungsquadrat | 17 | 14 / 16 | [−20711/400000,0] | 0,524228 | nein |

Dateien `data/focus_f10c4_core_angle2.json` (SHA `3c4433adeed742d95e9a81cf27fa63022db49f227ecd6a062ee565b29b6549c6`) und `data/focus_f11c3_core_angle37.json` (SHA `00d6a98f7075a3e2c85c0750fcf1b2e90cb6dfd07445845bc979b5d1893376a3`). Python/Fraction und unabhängiges JS/BigInt bestätigen die vollständige polygonale Rekonstruktion. Acht Manipulationskontrollen werden von beiden zurückgewiesen (`data/tilt_core_scope_controls.json`). Synthetische vollständig geschlossene Hohlraum- und Zusammensetzungsbelege bestehen ebenfalls; sie sind ausschließlich Prüferkontrollen.

**NUMERISCH / OFFEN:** Die anschließenden verengten Polynomkarten bleiben offen: f10_c4 132 geschlossene / 5273 offene Blätter, 146,369086 CPU-s; f11_c3 32 / 5409, 130,298314 CPU-s. Viele offene Relaxationsblätter sind keine Gegenbeispiele. Ein Aufwärmen des ursprünglichen Klassen-LP mit bereits vorhandenen Regelzuständen ergibt auch unter der jeweils bedingten Winkelgrenze keine strikte Überladung: M und need beide ungefähr 2, λ=0. f10_c4 etwa 6,6 CPU-s, f11_c3 etwa 11 CPU-s. Differenzen in Maschinenpräzision werden ausdrücklich nicht als Ausschluss gezählt. Diese Winkelbelege werden nicht unzulässig auf andere D4-Bildbelegungen übertragen.

## 73. Erste vollständige Neigungs-Teilprofile im priorisierten Fokus

**VERIFIZIERT-EXAKT:** Die folgenden vollständigen Klassenprofile mit jeweils allen 17 Quadraten sind ausgeschlossen. Sie stammen aus zwei gewöhnlichen Neigungsteilungen tiefer Originalknoten; sie sind keine bloßen einzelnen physischen Karten.

| Originalknoten (Zensusindex) | ausgeschlossener Teilzweig | Wand-Paarbelege / Kreispaare | weitere Karten | Erzeugungs-CPU-s | Python-Auswahlknoten / CPU-s | JS-Auswahlknoten |
|---|---|---:|---:|---:|---:|---:|
| f11_c3 r.1 (33) | hugR, k∈[180,2486], also t≥3/100 | 272 / 680 | 0 | 3,889252 | 94715 / 3,420690 | 68 |
| f11_c3 r.2 (37) | hugL.x1, k∈[360,2486], also t≥3/50 | 256 / 680 | 0 | 6,963101 | 255411 / 6,442927 | 327 |

Zertifikate `data/focus_f11c3_high33_180_cover.json`, SHA `c6f518230ca145af58d93c14c3e0de1631d1d4d33c370563855fc5a75982cbd1`, und `data/focus_f11c3_high37_360_cover.json`, SHA `ea9ff840958dd02ae4625910e3f2eeb684e074769708484800fcdab3d693a8fa`. Frische Python- und JS-Protokolle neben den Zertifikaten melden jeweils vollständigen Abschluss. Gültig sind alle physischen D4-Bilder sowie alle Kopienzuordnungen nach der bewiesenen Verankerung und Umbenennung.

**BEWIESEN, Baumsemantik:** Ergänzung in `TIED_D4_PROJEKTIONSBLATT_BEWEIS.md`. Die eigenen Teilbäume `state/tree_focus_f11c3_tilt180_33.json` und `state/tree_focus_f11c3_tilt360_37.json` binden die Originalklassen und ihre Quellsnapshots, die gewöhnlichen Teilungen [0,t,180] bzw. [13,t,360] und Zertifikats-SHA. Python prüft die neue Blattsemantik frisch und anschließend `tbnb_certify.replay`; JS bestätigt die Teilungen und Blattprofile unabhängig. Beide melden **PASS_EXACT_PARTIAL_GEOMETRIC_SUBTREE**: r.0 geschlossen, r.1 offen. SHA der Teilbäume `cc3606bc28ef0017c0dee0f2fa16b69f17b26ccc4502552ca3302d946afcc5f8` und `838f378474b83c58c24c2926d39afd7f740d74df08f31e4e67805a9a07323bba`. Die vollständigen langen Original-IDs stehen darin.

**OFFEN:** Die niedrigen Neigungszweige und beide ganzen Originalknoten. Insbesondere kein Abschluss ihrer Wurzeln. Die frühere grobere Ausschlüsse mit cut=240/720 sind durch diese stärkeren Ausschlüsse ersetzt, ihre alten Belege bleiben nachvollziehbar erhalten.

## 74. Niedriger Neigungszweig f10_c4 und weitere Abnahme

Der Pilot `data/focus_f10c4_low_int_cavity_cover.json` für Zensus 0 mit freiem Innenquadrat k∈[0,1553] meldet **CLOSED_EXACT_PYTHON**: alle 17 Quadrate, 184 Wand-Paarbelege, 600 Kreispaare, 40 wiederverwendete Produktkarten und fünf neue Projektionsketten, 225,697289 CPU-s einschließlich frischer Aufnahmeprüfungen. SHA `fff8932bb94b5088afdfb5a9d35a55337ea28002c73262b6ad24260bd5b2d355`. **VERIFIZIERT-EXAKT:** Die unabhängige abschließende Python- und JS-Prüfung bestätigt den vollständigen Abschluss dieses Neigungs-Teilprofils. Der neue gewöhnliche Teilbaum-Replay wird zusätzlich ausgeführt. Der geometrische Hohlraumtest wurde in diesem Lauf nicht benötigt. Der hohe Zweig k∈[1553,2486] ist noch offen und wird separat untersucht. Die f11_c3-Niedrigzweige werden mit der gesamten unveränderten D4-Semantik untersucht.

| ursprünglicher G1-Testknoten | LP-Lücke aus dem Ausgangsstand | ganzer Abschluss durch diese Arbeit |
|---|---:|---|
| f10_c3 r.2.4.3 | +0,183620906 | OFFEN |
| f10_c3 r.1.5 | +0,125550097 | OFFEN |
| f9_c4 r.0.5.3.1 | +0,109731593 | OFFEN |
| f10_c3 r.0.5 | +0,124795112 | OFFEN |
| f10_c2 r.4.4.3 | +0,102877156 | OFFEN |

**G1 weiterhin 0/5.** Die Nutzerpriorität wurde auf f11_c3/f10_c4 verlegt; deren exakte Neigungs-Teilprofile ändern diese alte Abnahme nicht. **G2:** zwei geometrische Teilblätter inklusive unabhängiger Prüfer und partieller Baum-Replays erfüllt; keine vollständigen ursprünglichen G1-Teilbäume. **G3 OFFEN:** Die günstigen Paarabschlüsse rechtfertigen keine Hochrechnung für die verbleibenden Niedrigzweige oder alle 14 Wurzeln. Lean kann die D4-Überdeckungs- und gewöhnliche Teilungssemantik verwenden; eine fertige formale Implementierung oder deren Aufwand wird nicht behauptet. Stand dieser Fortschreibung: 04.10.2026 07:58:40 CEST.


## 75. Exakte Lagekontraktion durch Polygonkerne

**BEWIESEN:** Ergänzung in `NEIGUNGS_KERN_HOHLRAUM_BEWEIS.md`. Jede nichtleere Restvereinigung liefert notwendige Zentrumsschranken über ihre rationale Außenhülle. Eine Folge solcher Kontraktionen erhält induktiv jede hypothetische Packung. Die Rundung mit Nenner 2²⁴ geht ausschließlich nach außen. Neue Typen `tilt_core_box_propagation_v1` und `core_box_poly_cover_v1` definieren die Lagefolge bzw. ihre Zusammensetzung mit einer vollständig ausgeschlossenen Polynomkarte. Ein kleinerer Kasten allein ist kein Ausschluss.

**VERIFIZIERT-EXAKT:** Die Lagebelege `focus_f11c3_low180_boxprop.json`, `focus_f11c3_low360_boxprop.json` und `focus_f10c4_high_int_boxprop.json` bestehen jeweils Python/Fraction und unabhängiges JS/BigInt.

| physische Karte | Kontraktionsschritte | Summe der Lagebreiten nachher / vorher | Erzeugungs-CPU-s | ganzer Kartenabschluss |
|---|---:|---:|---:|---|
| f11_c3 r.1, erster verbleibender Niedrigzweig | 16 | 0,684362 | 7,740608 | OFFEN |
| f11_c3 r.2, erster verbleibender Niedrigzweig | 16 | 0,682708 | 6,338145 | OFFEN |
| f10_c4, erster verbleibender hoher Innenwinkelzweig | 15 | 0,700417 | 8,536179 | OFFEN |

SHA der drei Belege: `05d1a487ca03c74644c8ca6cf03acd15aeac57dcca54d7e50cdf045571fc2d36`, `73cfb5780e4e797516a7e271f914e91e30ccbec92b7f2823ae8c16994729aeea`, `95cddf86374b1b35298259e2b783b959fbd28d14ba4a3fcec9474eeca3553e9b`. Neun Manipulationskontrollen zu Lagefolge und Zusammensetzung werden von beiden Prüfern zurückgewiesen (`data/boxprop_scope_controls.json`). Der synthetische Zusammensetzungsbeleg `control_boxprop_composed.json` ist vollständig geprüft, SHA `a102f7e8b3adc551dfc5a59f924fc9deecfb1eea77125fe816a04769d25494f4`; er wird nicht als Fokusabschluss gezählt.

Der f10_c4-Niedrigzweig aus §74 besteht nun zusätzlich den gewöhnlichen Teilbaum-Replay: `state/tree_focus_f10c4_tilt1553_0.json`, SHA `2e101ec4d58f24fdd848dfc9476d55fe690fe9821d3c97fbcc64e214481db077`; r.1 exakt geschlossen, r.0 offen. Python und JS bestätigen ausdrücklich PARTIAL. Insgesamt drei vollständig ausgeschlossene Neigungs-Teilprofile; weiterhin null vollständig geschlossene ursprüngliche Fokus-Testknoten oder Fokuswurzeln.

Bei mehreren Prüfaufrufen wurde stdout versehentlich in dieselbe JSON-Datei umgeleitet, die der Prüfer selbst schreibt. Das vollständige erste Prüfobjekt blieb erhalten, ein formatierter Rest wurde angehängt. Die Ausgabeformatierung wurde repariert; sämtliche Rohbytes, ihre SHA und das unveränderte erste Prüfobjekt sind in `data/report_output_repairs.json` nachvollziehbar gebunden. Die geometrischen Zertifikate wurden dabei nicht geändert. Künftige stdout-Ausgaben werden in getrennte Logs geschrieben.

## 76. Quadratische Krümmung erhalten: analytischer Messpilot

**BEWIESEN:** `YOUNG_PARABEL_SCHRANKE_BEWEIS.md` begründet eine rationale Obergrenze einer nichtnegativ gewichteten Kombination notwendiger geometrischer Polynome. Negative diagonale Krümmung bleibt erhalten; gemischte Quadrate werden mittels Young-Abschätzung auf Diagonalterme verteilt, deren Parabelmaxima exakt berechnet werden. Die neue Methode `young_quadratic_v1` ist ausschließlich für lokale geschlossene Polynomblätter zugelassen. Keine neue geometrische Hypothese. Die unabhängigen Prüfer rekonstruieren die Polynome und die vollständige rationale Obergrenze.

**NUMERISCH, zunächst intern rational kontrolliert:** 50 offene lokale Blätter je physischem Kartenpiloten und anschließend 24 je Optimierungspilot. Noch kein neuer Ausschluss allein durch diese Schranke: jeweils 0/50 bzw. 0/24. Beispiel f10_c4: Taylorobergrenze 0,002410798, Youngobergrenze 0,000159362, optimierte Multiplikatoren 0,000159179; f11_c3 nach Entfernen identisch null gewordener Kontaktzeilen aus der Suchrichtungswahl: 0,003024630 → 0,001038898 → 0,001038876. Die positive Restlücke bleibt bestehen. Die Änderung der Suchrichtungswahl betrifft ausschließlich den lokalen Multiplikatorvorschlag; ausgegebene vollständige rationale Multiplikatoren werden unverändert überprüft.

Erzeugungs-CPU der reinen Diagnose: f10_c4 7,325104 s, f11_c3 nach Nullzeilenkorrektur 9,647042 s; Optimierung 20,167636 / 24,796989 s. Die bereits verengte f11_c3-r.1-Karte bleibt nach 450,008015 weiteren CPU-s mit 1635 geschlossenen und 291 Budgetblättern partiell. Eine vollständige Winkelverfeinerung mit der neuen Schranke wird untersucht. G1 weiterhin 0/5; G3 nicht belegt.


## 77. Prüferkontrollen und Stand der verbleibenden Polynomfenster

**VERIFIZIERT-EXAKT:** Sechs arithmetische Kontrollen der Young-/Parabelobergrenze stimmen rational zwischen Python und JS überein (`data/young_arithmetic_controls.json`). Eine synthetische geschlossene geometrische Karte mit der neuen Methode besteht beide vollständigen Prüfer, SHA `abdb82167dc517cd94e1cf6fda7c923eac027ef0813659d8768a78effd3ceb03`. Vier Manipulationen werden von beiden zurückgewiesen (`data/young_scope_controls.json`). Die synthetische Karte ist kein Fokus- oder G1-Abschluss.

**VERIFIZIERT-EXAKT, partiell:** Der unabhängige JS-Replay bestätigt die neuen vollständigen Teilbäume der konkreten physischen Fenster: f11_c3-r.1 4673 geschlossene / 24 Budgetblätter, SHA `7624ac153b16c2b4cbb5024ba15105e060d089a0b996c46f180dd00014d715e6`; f10_c4 2521 / 46, SHA `77d13c6ed65dd78eb7cafa126c3916af4ecdf0020a59124ae8f0e871d29e07cf`. Je 900,105341 bzw. 900,142907 weitere Erzeugungs-CPU-s. Der neue Young-Typ erklärt im f11_c3-Fenster 2642 Blätter; das ist kein Ganzabschluss. Die vollständigen Python-Replays werden vor jeder Verwendung weiter geprüft.

**NUMERISCH / OFFEN:** Erneute Sichtung mit zusätzlicher gültiger Eckkontakt-Normalform: 109 lokalisierte ursprüngliche Profile, weiterhin 0 unmittelbare Paarabschlüsse, 8,708961 CPU-s (`data/focus_static_contact_screen.json`). Ein Ganzknoten-Pilot am ursprünglichen f10_c4-Zensusknoten 0 mit vier Eckkontakten, den 40 bisherigen Produktkarten und Projektionsketten bleibt bei einer offenen physischen Bildbelegung; 156,809105 CPU-s. Es wird kein daraus folgender Originalknotenabschluss behauptet.

## 78. Acht-Quadrate-Tasche statt der vollständigen 17er-Karte

Der neue f10_c4-Pilot wählt die acht Quadratzeilen [6,16,15,9,12,5,4,13] aus dem bisherigen freien physischen Fenster. Die Burns-Referenz führt ausschließlich diese Auswahl; der Ausschluss verwendet die tatsächlichen rationalen Anfangskästen, alle unabhängigen Halbwinkel und sämtliche notwendigen Trennbedingungen. Es wird keine gemeinsame Blockneigung und keine SEMI-Burns-Chartmitgliedschaft vorausgesetzt. Die neun übrigen Quadrate, einschließlich des breiten freien Innenquadrats, werden weggelassen. Das Unterpackungslemma ist BEWIESEN.

**NUMERISCH, rationale Zeugen intern geprüft:** `data/focus_f10c4_pocket8_refine.json` schließt den vollständigen freien Acht-Quadrate-Kasten mit 2260 geschlossenen / 0 offenen Blättern, 561,816953 CPU-s der Verfeinerung; Startkarte 1,511343 CPU-s. Unabhängige exakte Prüfung und danach die vollständige D4-Klassenüberdeckung laufen. Bis zu diesen Prüfungen wird der neue Beleg nicht als VERIFIZIERT-EXAKT oder als ganzer Klassenabschluss gezählt.

Die separate Machbarkeitssuche auf derselben Acht-Quadrate-Box liefert nach zwölf Starts nur lokale zulässige Endpunkte ungefähr bei L=4,683159>T, 44,585754 CPU-s. Dies ist ausschließlich NUMERISCH und kein Minimalitätsbeweis. Eine zusätzliche Variante setzt zwei explizite, zum normalisierten Klassenprofil passende Eckkontakte ein; sie ist noch offen. Der freie vollständige Beleg braucht diese Zusatzhypothesen nicht.


## 79. Fokusplan: freie Taschen und vollständige Kopienzuordnung

Die weiteren Schritte sind festgelegt: (1) den freien f10_c4-Acht-Quadrate-Körper unabhängig exakt prüfen; (2) seine gemeinsamen D4-Bilder und alle Teilmengen gleicher Klassenkopien mit den bisherigen freien Karten kombinieren; (3) nur nach vollständiger endlicher Überdeckung einen ursprünglichen Klassenknoten schließen und als quellgebundenen Teilbaum exportieren; (4) dieselbe freie Taschenwahl getrennt für f11_c3 r.1 und r.2 untersuchen; (5) aus den gemessenen vollständigen Abschlüssen eine Skalierung ableiten. Die ursprünglichen Wurzeln bleiben bis zum Replay ihrer gesamten Restfront OFFEN.

**VERIFIZIERT-EXAKT, bisher Python:** Der freie f10_c4-Körper `focus_f10c4_pocket8_refine.json`, SHA `a96cc05bb004eaceca6ca643bf4f3ff5b74b7e4a1a575db1324286824f89ae9a`, besteht den frischen rationalen Python-Replay: 8 Quadrate, 2260 geschlossene / 0 offene Blätter, keine Kontakt- oder Klassenrestriktion; Prüf-CPU 272,375766 s. Der unabhängige JS-Replay läuft. Es wird deshalb noch kein beidseitig geprüfter neuer Knotenabschluss behauptet.

**BEWIESEN:** Ein freier Produktkörper darf derselben Klassenbox entstammende Quadratkopien beliebig umbenennen und jede Teilmenge verschiedener Kopien benutzen. Jede konkrete Zuordnung wird durch vollständige rationale Enthaltenheit ihrer Bildgruppen in den Körperkasten geprüft. Der Beweis ist das Unterpackungs- und Umbenennungsargument in `BILDPRODUKT_BLATT_BEWEIS.md`; kein neuer Blatttyp ist erforderlich. `free_product_cards.py` schlägt sämtliche passenden Kopienteilmengen vor. Die vorhandenen unabhängigen Prüfer prüfen jede ausgegebene Karte und die gesamte endliche Überdeckung weiterhin frisch. Ein SAT-UNSAT-Ergebnis des Erzeugers allein gilt nicht als Beweis.

**NUMERISCH / OFFEN:** Die freie Taschenwahl für f11_c3 ergibt acht Zeilen [6,16,14,15,10,4,1,7] im r.1-Fenster und [5,6,14,15,10,3,0,7] im r.2-Fenster. Die Burns-Referenz ist ausschließlich Auswahlhilfe. Die neuen Kästen werden aus den ursprünglichen Klassen und der bewiesenen Wandbeschneidung rekonstruiert; alle Kontaktannahmen entfallen. Die Kartenverfeinerungen laufen. Zwei erste Verfeinerungsaufrufe stoppten korrekt vor ihrer Arbeit, weil der vorgeschriebene JS-Quellreplay noch fehlte; die neuen Aufrufe führen ihn vor der Verfeinerung aus. G1 weiterhin 0/5, keine Fokuswurzel geschlossen.


## 80. Freie Acht-Quadrate-Tasche beidseitig exakt; restliche Bildbelegung

**VERIFIZIERT-EXAKT:** Der unabhängige JS-Replay bestätigt jetzt den freien f10_c4-Acht-Quadrate-Körper aus §78/79 mit derselben SHA, 2260 geschlossenen und null offenen Blättern. Python und JS rekonstruieren alle geometrischen Polynome und Teilungen unabhängig. Der Ausschluss braucht weder das breite Innenquadrat noch die neun übrigen Quadrate.

**NUMERISCH / OFFEN:** Die Kombination von acht gemeinsamen D4-Bildern mit den bisherigen 40 Karten bleibt bei der Bildbelegung [0,8,19,26,35,40,49,62,69,75,81,88,101,108,113,121,129] offen; gesamte Erzeugungs-/frische Aufnahmeprüfung 809,529602 CPU-s. Die Überdeckung mit allen gleichen Klassenkopienteilmengen besitzt 136 Karten und bleibt bei derselben Belegung offen (0,318779 CPU-s, reine Deckzusammensetzung/SAT). Diese SAT-Sichtung hat noch keinen unabhängigen Gesamtdeck-Replay und wird nicht als exakter Gesamtbeleg bezeichnet. Eine zweite freie Acht-Quadrate-Tasche wird ausschließlich aus dieser Restbelegung untersucht. Weiterhin drei vollständig exakt geschlossene Neigungs-Teilprofile, null ursprünglich vollständige Fokus-Knoten und null Fokuswurzeln.


## 81. Zweiter freier Taschenbeleg und exakte positive Gegenkontrolle

**VERIFIZIERT-EXAKT:** Der zweite freie f10_c4-Körper `focus_f10c4_pocket8_second_refine.json`, SHA `9314b2d516829539253e3651f3a679239ef7db1e0a6f660f52e106bcd1b108c2`, ist mit 20 Blättern vollständig ausgeschlossen, Python und JS PASS. Die stärkere Variante mit beiden Vorzeichen sämtlicher kleiner Rahmenwinkel ist ebenfalls vollständig beidseitig exakt: `focus_f10c4_pocket8_second_symmetric_refine.json`, SHA `78f376f7ac77312ee0aa0fb9ce1228d9644958aaf1321673ad5c031aa63c1968`, 20/0 Blätter, 2,621243 Erzeugungs-CPU-s und 2,660351 Python-Prüf-CPU-s. Die zwei Vorzeichen werden durch eine Oberbox eingeschlossen; keine geometrische Pose wird unabhängig gespiegelt.

**VERIFIZIERT-EXAKT, Grenze der Auswahl:** Der dritte zunächst ausgewählte freie Acht-Quadrate-Kasten besitzt tatsächlich eine Unterpackung bei T. `focus_f10c4_pocket8_third_feasible.json`, SHA `17cd0c1c7c54d94988724c8284a96b963feef6682a6db7092d47a58c56ea40ff`, besteht die unabhängigen rationalen Python- und JS-Prüfer mit positiver Wand-/Trennmarge. Dieser Kasten ist daher nicht ausschließbar. Er enthält das breite freie Innenquadrat; er ist kein Gegenbeispiel für 17 Quadrate. Die eigene erfolglose Kartensuche PID 48852 wurde nach dieser Gegenkontrolle gezielt beendet. Die nächste Auswahl vermeidet breite Klassen und vergleicht Quadratneigungen korrekt modulo π/2; diese Änderung betrifft nur die numerische Auswahlhilfe.

**BEWIESEN:** Ein freier Kartenkörper darf auf jede injektive Zuordnung seiner Zeilen zu verschiedenen Quadratkopien übertragen werden, sofern sämtliche rationalen Bildboxen enthalten sind. Die historischen Klassennamen der Kartenzeilen sind keine geometrische Hypothese. Das folgt direkt aus dem Produktlemma. `transfer_free_pool.py` erzeugt solche Karten; die vorhandenen exakten Prüfer prüfen weiterhin jede Enthaltenheit und alle verschiedenen Kopien. Die erste vollständige Suchübertragung besitzt 9603 Karten, ist nach 3,516906 CPU-s weiterhin OFFEN und hat noch keinen unabhängigen vollständigen Deck-Replay. Daraus folgt kein Originalknotenabschluss.

**NUMERISCH / OFFEN:** Die alte verengte 17er-Karte für f11_c3-r.1 bleibt nach nochmals 1200,280924 CPU-s mit 7282 geschlossenen und 22 Budgetblättern partiell. Die neuen freien Acht-Quadrate-Karten für f11_c3-r.1/r.2 laufen weiter. G1 bleibt 0/5; G3 ist weiterhin nicht belegt.


## 82. Rationale Koordinatendrehung als weiterer analytischer Versuch

**BEWIESEN:** `RATIONALE_KOORDINATENDREHUNG_BEWEIS.md` definiert eine gemeinsame rationale Drehung der Zentren, die vollständige Transformation sämtlicher Behälterwände und ursprünglicher Lageboxbedingungen sowie eine monotone rationale Halbwinkelabbildung. Die Darstellung eines einzelnen Quadrats darf dabei um eine Vierteldrehung wechseln, weil seine Punktmenge unverändert bleibt; keine unabhängige physische Spiegelung wird vorgenommen. Neue Typen: `geometric_rotated_poly_farkas_v1` (vollständige lokale Polynomkarte) und `rotated_poly_cover_v1` (freier physischer Kasten mit SHA-gebundenem gedrehten Ausschluss). Nur der zweite Typ darf in einen physischen Klassenüberdeckungsbeleg eingehen. Die unabhängigen Prüfer rekonstruieren die Transformation und alle Polynome frisch.

**NUMERISCH / OFFEN:** Die beiden freien f11_c3-Acht-Quadrate-Karten bleiben nach ihren ersten Budgets mit 3657 geschlossenen / 40 offenen Blättern für r.1 und 2221 / 41 für r.2 partiell, 900,099942 bzw. 900,259773 Erzeugungs-CPU-s. Der gedrehte Versuch verwendet p=2/5; die vier Blockrepräsentationen erhalten lokale Winkel nahe null. Der Vergleich läuft, ein Gewinn oder Ganzabschluss wird noch nicht behauptet. Die Hohlraum-Lagekontraktion derselben acht Kästen liefert nur drei bzw. zwei notwendige Verengungsschritte und bleibt partiell.

**VERIFIZIERT-EXAKT:** Die korrigierte dritte f10_c4-Auswahl ohne breite Klassen ist mit 32 Blättern vollständig ausgeschlossen und frisch durch beide Prüfer bestätigt (`focus_f10c4_pocket8_third_local_refine.json`). Eine begrenzte, protokollierte Suche weiterer Taschen arbeitet nun an den tatsächlichen Restbelegungen des vollständigen Klassendecks. Ganzknotenstatus weiterhin OFFEN; kein Wurzelabschluss, G1 weiterhin 0/5.


## 83. Analytische Wandverschiebung für die breite f11_c3-Rahmenbox

**BEWIESEN:** `MONOTONE_WANDVERSCHIEBUNG_BEWEIS.md` begründet eine neue notwendige Normalform. Ein niedrig geneigtes Quadrat A wird mit unverändertem Winkel entlang (tan φ,−1), φ=max(θ_A,θ_C), zur Bodenwand geschoben. Der Begleiter C besitzt nur passende horizontale Trennachsen; beim einzigen weiteren nahen Blockquadrat ist ausschließlich dessen gerichtete v-Achse möglich. Auf diesen Achsen wird die Trennmarge nicht kleiner. Alle übrigen fünf Quadrate bleiben während der ganzen Bewegung durch universelle x-/y-Abstände getrennt. Die seitlichen und obere Behälterwand werden rational geprüft. Der notwendige Endpunktkasten darf die kleine berechnete horizontale Erweiterung enthalten. Typ `monotone_wall_push_v1` ist kein Ausschlussblatt; erst ein vollständig geschlossener Endpunktbeleg erzeugt `wall_push_poly_cover_v1`.

**VERIFIZIERT-EXAKT:** Beide f11_c3-Acht-Quadrate-Fenster bestehen die frischen unabhängigen Normalformprüfer: r.1 SHA `fd06ecf138e7e981ddb26eeab7ca85929e96a40081c7cacd77543dc57cc870f3`, r.2 SHA `f3f8da3c25748d78eb48579c77313e21af924b7c7092f722a07edfc8b4f41ead`. Jeweils A=6, C=5; beim Paar (5,6) bleiben ausschließlich Optionen [0,5], beim Paar (6,7) ausschließlich [7]. Dies ist ein geometrischer Beweis über sämtliche übrigen Quadrate des Unterkastens, kein numerischer Poseversuch. Die breite y-Box des Rahmenquadrats [1/2,697/1024] wird auf [1/2,1/2+53/6000] reduziert, mit expliziter kleiner x-Erweiterung. Die Endpunktkarten werden separat untersucht; noch kein neuer Ganzknotenabschluss.

**VERIFIZIERT-EXAKT, Kontrollen:** Die rationale Koordinatendrehung aus §82 besteht einen vollständigen Überlappungsbeleg (SHA `95934d96d8c9d02e0000115b8acd97bb7d3ffa59fc25051a5b934a910cc16af6`) und lässt eine physisch gültige Einzelquadrat-Pose offen, deren lokale gedrehte y-Koordinate negativ ist. Acht Manipulationskontrollen werden von beiden Prüfern zurückgewiesen (`data/rotation_scope_controls.json`).

**NUMERISCH / OFFEN:** Die f10_c4-Resttasche der begrenzten Poolsuche endet mit 10413 geschlossenen / 35 offenen Blättern; kein Abschluss. Der erste gedrehte f11_c3-r.1-Versuch endet mit 769 / 46, 600,114945 CPU-s. Lageprodukte mit der vorhandenen Young-/Parabelobergrenze werden separat untersucht. Die Produktzeilen sind notwendige Polynome; dieselbe bewiesene Parabelobergrenze gilt auch für deren nichtnegative Kombination. G1 bleibt 0/5 und G3 unbelegt.


## 84. Drei analytische Achsennormalformen für die f11_c3-Achtertaschen

**BEWIESEN:** `AXIS_PAAR_NORMALFORM_BEWEIS.md` ersetzt ein tiefes positiv geneigtes
Eckquadrat gemeinsam mit seinem Wandnachbarn durch die festen Posen (1/2,1/2,0)
und (3/2,1/2,0). Die Stützdominanz gilt im Kegel wx≥0, wy≥wx/2. Vier rationale
Bernsteinbelege mit 112 nichtnegativen Koeffizienten sichern die zentrale
Ungleichung. `OBERE_LINKE_ECK_NORMALFORM_BEWEIS.md` setzt die obere linke Ecke
mittels Stützdominanz im südöstlichen Normalenkegel achsenparallel in die Ecke.
`RECHTE_WAND_ACHSE_BEWEIS.md` ersetzt den rechten Wandstein bei gleicher Höhe
durch ein achsenparalleles Quadrat in Wandkontakt; beide möglichen kritischen
Trennachsen sind geometrisch behandelt. Zusammen setzen diese Lemmas sämtliche
Rahmenwinkel der ausgewählten acht Steine auf null. Sie gelten über volle
freie Poseboxen, ohne gemeinsame Blockneigung und ohne vorausgesetzte Kontakte.

**VERIFIZIERT-EXAKT:** Die vier Bernsteinfälle und alle sechs notwendigen
Normalformbelege bestehen unabhängiges Python- und JS-Replay.

| freie Ausgangstasche | Paarersetzung SHA-256 | obere linke Ecke SHA-256 | rechte Wand SHA-256 | ursprünglicher Knoten geschlossen? |
|---|---|---|---|---|
| f11_c3 r.1, low180 | 6764675f6afcaa19c09e1e27c01fbc4056d8a8ceabd3f2b7eacbf17bc6e4190a | 2d8281201bf1ada902660324409953866bceb5c14785905e52778734ec2923d1 | 22da486c3c5cc4d1e775da7a5d9e1faba5f4a562b8c68f3dfce4b0c9d92fb339 | OFFEN |
| f11_c3 r.2, low360 | c0da4dbe99e6bf9e091af0530c6d32be51434fccb2f83a2d2c39ce9c44721bcc | d748f41711a1abad11179eb272bb425d747be90636d33a3503d1bdd72a78f9a7 | siehe JSON/Prüfprotokoll | OFFEN |

Zwölf Manipulationskontrollen für die ersten beiden Normalformen werden von
beiden Prüfern abgelehnt (`data/normalform_negative_controls.json`).
`normalform_poly_cover_v1` hat eine genaue Kompositionssemantik in
`NORMALFORM_KOMPOSITION_BEWEIS.md`: Jede mögliche Ausgangspackung führt durch
die frisch geprüften Stufen zu einem vollständig auszuschließenden Endkasten.
Die synthetische Dreiquadrat-Kontrolle ist in beiden Prüfern geschlossen; sie
ist kein Beitrag zu G1. Die echten Endkastenrechnungen laufen noch.

**NUMERISCH / OFFEN:** Reine Wandverschiebung endet bei r.1 mit 3814/40 und bei
r.2 mit 2472/44 geschlossenen/offenen Blättern, je 900,124 CPU-s. Rationale
Koordinatendrehung allein endet bei r.2 mit 987/73 in 600,061 CPU-s. Keiner
dieser Teilbäume darf als geschlossenes Ausschlussblatt verwendet werden.
Die neuen Achsennormalformen werden zunächst an denselben beiden Achtertaschen
gemessen; danach muss weiterhin die vollständige D4-/Kopienüberdeckung des
ursprünglichen Klassenprofils geprüft werden.

**G1–G3:** Die fünf ursprünglich vorgeschriebenen Testknoten bleiben unbehandelt
durch diesen neuen Fokusansatz, kein vollständiger Abschluss: G1=0/5, G2 für
Ganztestknoten OFFEN, G3 OFFEN. Bereits vorhandene drei vollständige
Neigungs-Teilprofile und drei freie f10_c4-Achtertaschen behalten ihren exakt
geprüften lokalen Geltungsbereich. Keine der drei Fokuswurzeln ist geschlossen.

**Lean:** Benötigt werden die drei Stütz-/Wandlemmas, vier zweivariate
Bernstein-Nichtnegativitätsbelege, sowie das elementare Kompositionslemma.
Die neuen Typen sind zunächst notwendige Transformationen. Der Aufwand für
den endgültigen Baumprüfer hängt von den noch offenen Endkasten- und
D4-Überdeckungsbelegen ab; eine CPU-Hochrechnung ist daraus noch nicht möglich.


## 85. Erste vollständige freie Taschen durch die analytischen Rahmenlemmas

**VERIFIZIERT-EXAKT:** Die folgende Tabelle beschreibt freie Achtertaschen,
nicht ganze Klassenprofile oder Wurzeln. Jeder Wrapper führt die notwendigen
Normalformen und den vollständig geschlossenen Endkasten frisch in Python und JS
aus. Keine externe SEMI-Burns-Karte wird dafür vorausgesetzt.

| freie Tasche | Endblätter geschlossen/offen | Verfeinerung CPU-s | physischer Wrapper SHA-256 |
|---|---:|---:|---|
| f11_c3 r.1 ursprüngliche Tasche | 8 / 0 | 7,661690 | 913a3189cfdde98e632d4a0a5556b170aac9d306a431b35625766a3117f611bd |
| f11_c3 r.2 ursprüngliche Tasche | 168 / 0 | 79,486825 | b20e1101b1c38258d0d41846cd9ccfed6e4ed9e5c1df84328b7acce31be7ce7b |
| f11_c3 r.1 mit positivem unteren Blocknachbarn | 2 / 0 | 1,013191 | siehe `focus_f11c3_low180_normalform_next_cover.json` |
| f10_c4 hartes freies Restfenster, beide Rahmenvorzeichen | 4 / 0 | 3,338536 | a03894f5bcceebc51f36e7c5ddd13d435525cc17746d41282a5915af131c2fba |

Die CPU-Werte sind die eigentlichen Verfeinerungsprozesse, ohne Erzeugung der
Startkarte und unabhängige Nachprüfungen. Die vollständigen Kosten des signierten
f10_c4-Piloten stehen in `data/focus_f10c4_signed_frame_pocket_run.json`.

**BEWIESEN:** `SIGNIERTE_RAHMEN_NORMALFORM_BEWEIS.md` erweitert die Paarersetzung
auf a,c∈[−1/100,1/100], C_y≤3/5 und den begrenzten positiven Normalenkegel.
Zwölf unabhängig rekonstruierte Bernsteinfälle mit 284 nichtnegativen rationalen
Koeffizienten sichern die Stützdominanz. Die Eckersetzung und die rechte
Wandersetzung gelten ebenfalls für beide kleinen Rahmenvorzeichen, mit ihren
jeweils ausdrücklich geprüften Normalen- und Höhenbedingungen.
Neue notwendige Typen: `axis_pair_normalform_v2/v3`,
`upper_left_corner_normalform_v2`, `right_wall_axis_normalform_v2`; derselbe
Kompositionssatz schließt sie in `normalform_poly_cover_v1` ein.

**NUMERISCH, Diagnose:** Je 65 getrennte Neigungsvektoren liefern keine zulässige
Lage-LP-Lösung: r.1 2240 Lage-LPs / 22,297568 CPU-s, r.2 2752 / 24,054517 CPU-s.
Dies allein ist kein Winkelbeweis. Der Verfeinerungsstillstand kam hier davon,
dass Winkelboxen an der Grenze einer noch nicht vollständig verzweigten
Trennachsen-Relaxation immer kleiner wurden. In den normalisierten Taschen
werden zunächst sämtliche verbleibenden Achsenfälle vollständig verzweigt;
danach schließen die exakten polynomiellen Blätter. Das ist keine Wiederholung
der erfolglosen starken Klassen-LP-Verzweigung, sondern eine vollständige
geometrische Fallzerlegung eines ausgewählten Unterkastens.

**OFFEN, vollständige Überdeckung:** Der erste r.1-Deck hat 97 Karten, nach der
zweiten Tasche 193; beide lassen noch eine D4-Belegung offen. Der r.2-Deck mit
96 Karten bleibt ebenfalls offen. Beim f10_c4-Deck erhöht der neue signierte
Beleg die freie Überdeckung auf 9987 Karten; auch dieser Deck bleibt offen.
Keiner dieser Decks wird als Ganzknotenbeweis ausgegeben. Acht größere freie
f11_c3-Taschen mit verschiedenen Blockvorzeichen werden als nächstes geprüft,
um die Eck- und Blockvarianten gleichzeitig zu überdecken.

**Gates:** G1 bleibt 0/5 für die ursprüngliche Testmenge. G2 gilt für die hier
ausdrücklich genannten lokalen Taschen; für ganze Testknoten OFFEN. G3 ist
weiterhin OFFEN: Aus der kleinen lokalen CPU-Zahl folgt ohne vollständige
Kopien-/D4-Abdeckung keine belastbare Wurzelhochrechnung.


## 86. Vollständiger tiefer Klassenknoten durch die analytischen Normalformen

**VERIFIZIERT-EXAKT:** Der niedrige Neigungssohn des Zensus-33-Knotens von
f11_c3 r.1 ist jetzt vollständig ausgeschlossen. Die freie Überdeckung umfasst
481 Karten aus sechs verschiedenen geometrischen Belegen. Python enumeriert
227745 Zustände vollständig, JS unabhängig 7819; beide finden keine offene
Belegung. Blattdatei `data/focus_f11c3_low180_wideneighbor_pool.json`, SHA-256
`5b6a592fa5dceecc0b0f6e906bd07058a3e6c9b0e1c5703edba52282b630b7c1`.
Python benötigt beim ersten endgültigen Replay 104,494992 CPU-s. Der Suchsolver
wird für diesen Schluss nicht vorausgesetzt.

Der bereits geschlossene hohe Sohn und der neue niedrige Sohn sind im
gewöhnlichen Teilbaum `state/tree_focus_f11c3_complete33.json` verbunden,
SHA-256 `59e2f8866e6b8f6e5091f5ee6734c13f12b4841851a81e9a5d9eaecc0a2c1be1`.
Python bestätigt beide geometrischen Blätter und `tbnb_certify.replay` mit
keinem offenen Knoten. Auch das unabhängige gesamte JS-Baumprotokoll meldet CLOSED ohne offenen
Knoten. Vollständige Original-ID und SHA-gebundener Quellsnapshot stehen
im Teilbaum. Dies ist ein ganzer ursprünglicher tiefer Klassenknoten mit
17 Quadraten; die Wurzel f11_c3 r.1 bleibt OFFEN.

**BEWIESEN / VERIFIZIERT-EXAKT:** Die äußeren Rahmenwinkel dürfen beide Vorzeichen
haben. Der Boden-Nachbar wurde auf x∈[7/5,8/5], y∈[1/2,4/5] erweitert.
Alle drei Normalform-Voraussetzungen sind über diese größeren freien Boxen
frisch exakt geprüft. Die Endkästen passen exakt in bereits geschlossene
Polynomkörper, sodass keine neue geometrische Suche erforderlich ist.
Diese Verbreiterung schließt gerade die vorher fehlenden D4-/Kopienfälle.

Alle acht freien f11_c3-Kernfenster mit den unabhängig gewählten Vorzeichen
der drei beweglichen Blocknachbarn sind geschlossen. Der vierte Blocknachbar
hat weiterhin seinen ausdrücklich genannten negativen Winkelbereich.
Die Rahmenbedingungen und räumlichen Boxen bleiben Bestandteil jeder Karte.

| Vorzeichenindex | geschlossene / offene Endblätter | gesamter Pilot einschließlich Prüfungen, CPU-s |
|---|---:|---:|
| 0 | 552 / 0 | 1042,695856 |
| 1 | 29 / 0 | 75,036463 |
| 2 | 8 / 0 | 16,940442 |
| 3 | 5 / 0 | 18,505619 |
| 4 | 8 / 0 | 26,342769 |
| 5 | 4 / 0 | 20,121599 |
| 6 | 4 / 0 | 28,856788 |
| 7 | 4 / 0 | 20,315657 |

Indexreihenfolge: lexikographisch aus drei Zeichen −/+, beginnend mit −−−.
Die Dateien heißen `data/focus_f11c3_uniform_<index>_cover.json`; unabhängige
Protokolle und konkrete Ein-/Endboxen liegen jeweils daneben. Diese Tabelle
ist eine lokale vollständige Fallfamilie, keine volle Wurzelüberdeckung.
Die r.2-Klassenüberdeckung bleibt zunächst OFFEN und wird mit passenden
weiteren freien Taschen ergänzt.

**VERIFIZIERT-EXAKT, positive Kontrolle:** Ein gültiges freies Dreiquadrat-Muster
mit negativ geneigtem Eck- und Bodenquadrat besteht beide Packungsprüfer vor
und nach der signierten Paarersetzung. Der Polynomprüfer lässt den Endkasten
korrekt offen. Dateien `data/control_signed_pair_positive_*`; Eingangszeuge
SHA-256 `90c45f4b70a665a2f6e783f4ace84f537af2d71111d2dddcd4dbc7bbcea9499c`.
Dies prüft insbesondere, dass die notwendige Normalform keine gültige kleine
Unterpackung als Ausschluss behandelt. Es ist keine Packung von 17 Quadraten.

**VERIFIZIERT-EXAKT, f10_c4:** Die nächste freie Achtertasche wird ebenfalls
geschlossen, `data/focus_f10c4_signed_frame_next_fixed_cover.json`,
Gesamtpilot 9,169824 CPU-s. Der erste Rollenversuch hatte die falsche gemeinsame
D4-Ecke gewählt und scheiterte an der exakten Achsen-Voraussetzung; er ist
unter `focus_f10c4_signed_frame_next_run.json` ausdrücklich OFFEN dokumentiert.
Die korrigierte freie Tasche benutzt nur ursprüngliche volle Poseboxen.
Der ergänzte Klassen-Deck bleibt zunächst OFFEN; weitere Restbelegungen
werden durch dieselben bewiesenen Normalformen behandelt.

**G1–G3:** Ursprüngliche Testmenge weiterhin 0/5 für diesen Fokusansatz;
keine Prioritätswurzel vollständig geschlossen. G2 ist für die aufgeführten
freien Taschen und den niedrigen ganzen Zensus-33-Sohn erfüllt. Der vollständige
Zensus-33-Baum besteht auch den abschließenden JS-Replay. Eine globale
CPU-Hochrechnung bleibt OFFEN, weil die Abdeckung aller übrigen Klassenprofile
nicht aus diesen lokalen Kosten folgt. Das neue Verfahren liefert erstmals
einen konkreten vollständigen tiefen Klassenabschluss aus den Rahmenlemmas.


## 87. Zwei größere analytische Profile schließen 13 ursprüngliche tiefe Knoten

**BEWIESEN:** Das Enthaltenheitslemma `KLASSENPROFIL_ENTHALTENHEIT_BEWEIS.md`
überträgt den Ausschluss eines größeren Klassenprofils auf jedes Profil,
dessen 17 Kopien durch eine exakt geprüfte Bijektion hineinpassen. Der neue
Blatttyp heißt `profile_monotone_cover_v1`. Box, Halbwinkelintervall, positive
Faltungszeichen, Summe 17 und sämtliche Kopienzuordnungen sind exakt geprüft.
Der größere geometrische Deck muss im selben Prüflauf frisch geschlossen
werden. Ein frischer Batch darf diesen gemeinsamen bewiesenen Deck anschließend
mehrfach verwenden. Python und JS implementieren die Prüfung unabhängig.

**VERIFIZIERT-EXAKT:** Zwei größere Profile verbreitern alle sechs Blockwinkel
auf k∈[2112,2486]. Die übrigen Klassenboxen bleiben explizit gebunden; im
zweiten Profil umfasst hugL das ganze x-Band [4/5,6/5]. Die freien Taschen
benutzen die bewiesenen signierten Rahmen-Normalformen. Beide größere Profile
haben 289 Karten und sind vollständig überdeckt. Daraus folgen 13 ganze
ursprüngliche tiefe Klassenknoten, jeweils mit allen 17 Quadraten.

| Gruppe | ursprüngliche Knoten laut Zensus | größerer Deck | frischer Python-Batch, CPU-s | Python / JS / Baum-Replay |
|---|---|---|---:|---|
| f11_c3 r.1 | 33,34,35,36 | `focus_f11c3_generic33_wide_pool.json` | 281,099027 | PASS / PASS / PASS |
| f11_c3 r.2 | 37,38,39,40,41,42,43,44,45 | `focus_f11c3_generic41_pool.json` | 134,812387 | PASS / PASS / PASS |

Jeder Originalknoten hat einen gewöhnlichen Einblatt-Teilbaum
`state/tree_focus_f11c3_generic33_profile<index>.json` beziehungsweise
`state/tree_focus_f11c3_generic41_profile<index>.json`. Die vollständigen
Original-IDs, Klassen, Quellsnapshot-SHA und Blatt-SHA stehen in diesen Dateien.
Die unabhängigen Prüfprotokolle liegen jeweils daneben. Die Batchdateien
`data/focus_f11c3_generic33_batch.json` und
`data/focus_f11c3_generic41_batch.json` enthalten die komplette Zuordnung und
alle Einzeldatei-SHA; daneben liegen beide Batchprotokolle. Beide bestätigen
jeweils einen frisch rekonstruierten gemeinsamen Deck.

Der früher separat berechnete Neigungsteilbaum von Zensus 37 besteht inzwischen
auch beide unabhängigen Gesamtprüfer:
`state/tree_focus_f11c3_complete37.json`, SHA-256
`6ea700353a13824ba05becf3cde5cb163bfc58593dbf68e3f6605f2d8a829cc2`.
Zensus 33 und 37 werden bei der Zahl 13 nur einmal gezählt.

Zehn Manipulationskontrollen werden in beiden Sprachen abgelehnt:
`data/profile_monotone_negative_controls.json`. Dazu gehört eine korrekte
Enthaltenheitsabbildung in einen noch offenen Deck; aus einem offenen Deck
wird ausdrücklich kein Ausschluss abgeleitet. 300 endliche Algorithmuskontrollen
vergleichen die Referenz-DFS mit einer indexierten, logisch identischen
Kartenprüfung: gleiche offene Belegung und gleiche Besuchszahl. Beim echten
Zensus-33-Deck bleibt die Besuchszahl 227745 unverändert. Der frisch geprüfte
Python-Lauf sinkt dort von 104,494992 auf 22,458332 CPU-s. Es bleibt eine
vollständige Enumeration ohne Suchsolverannahme.

**NUMERISCH / OFFEN, f10_c4:** Die erste Suchschleife ergänzt zwölf freie,
exakt geschlossene Achtertaschen. Die zweite ergänzt weitere Taschen; die
bisherige Klassenüberdeckung ist noch offen. Bereits geschlossene Endkörper
werden durch exakte Enthaltenheit wiederverwendet und der gesamte notwendige
Wrapper frisch in beiden Sprachen geprüft. Positive Wiederverwendungskontrolle:
`data/control_fresh_normalform_body_reuse_run.json`, geschlossen, 4,249212 CPU-s.
Das ist keine Abschlussbehauptung für den ganzen f10_c4-Knoten.

Zwei redundant gewordene eigene Such-Elternprozesse wurden anhand ihrer
explizit festgestellten PIDs 71300 und 71320 beendet. Laufende Kindprüfungen
wurden nicht signalisiert. Protokoll `data/own_redundant_search_cancellations.json`.
Fremde Prozesse und sämtliche fremden Zustandsdateien bleiben unangetastet.

**G1–G3:** Die ursprüngliche Fünfer-Testmenge bleibt 0/5 für diesen Fokusansatz;
G1 darf aus diesen anderen 13 Knoten nicht behauptet werden. G2 ist für alle
13 ausdrücklich genannten vollständigen tiefen Klassenknoten erfüllt. Die
priorisierten Wurzeln bleiben OFFEN. Eine Hochrechnung auf alle Wurzelprofile
ist weiterhin nicht begründet; die gemeinsamen lokalen Profile ersetzen
allerdings zahlreiche getrennte Neigungsfälle durch je einen exakt geprüften
Ausschluss. Lean braucht neben den Rahmenlemmas die bereits bewiesene endliche
D4-Überdeckung und das einfache Enthaltenheits-/Bijektionslemma.

## 88. Ganzer Originalknoten f10_c4 geschlossen

**VERIFIZIERT-EXAKT.** `data/focus_f10c4_generic0_pool.json` schließt alle
17 Quadrate des ursprünglichen Zensus-0-Profils. Der vollständige Python- und
unabhängige JS-Deckreplay bestehen; 2309 Karten, sechs freie Geometriekörper.
Der Profilname „generic0“ bezeichnet hier keine Winkelverbreiterung: Die
Klassen sind zum Originalprofil gleich. Eine breitere Variante „generic0b“
wird getrennt untersucht und ist zunächst **OFFEN**.

`data/focus_f10c4_generic0_batch.json`, SHA-256
`e1880b13d4b9707a94b55588553ca5ac3928a51e2a7911eeead764aa28ca3fcc`,
bindet den ganzen Original-Teilbaum
`state/tree_focus_f10c4_generic0_profile0.json` mit Blatt-SHA und Quellsnapshot.
Python und JS bestätigen den vollständigen Einblattbaum; Python führt zusätzlich
`tbnb_certify.replay` aus. Damit sind im aktuellen Fokus 14 ursprüngliche tiefe
Knoten geschlossen: 13 f11_c3 und einer f10_c4. Keine priorisierte Wurzel ist
geschlossen. G1 der ursprünglichen fünf Testknoten bleibt 0/5.

## 89. Neigungsbewusste analytische Wandkapazität

**BEWIESEN / VERIFIZIERT-EXAKT.** Im selben Wand-Mittelpunktstreifen mit Tiefe
4/5 gilt für N-Quadrate mit |t|≤1/100 und H-Quadrate mit 2/5≤|t|≤21/50:

2 n_N + 3 n_H ≤ 9.

Zwischenneigungen werden in dieser Zeile nicht gezählt. Die vollständige
geometrische Herleitung steht in `WAND_NEIGUNGS_KAPAZITAET_BEWEIS.md`.
Die elf Viererwörter mit mindestens zwei H verlangen Seitenlänge größer als T;
die kleinste rationale Schranke ist 355949/76125. Fünf beliebige Quadrate im
Streifen verlangen bereits Seitenlänge >24/5. Daraus folgt die gewichtete Zeile.

`data/wall_mixed_tilt_constants.json`, SHA-256
`7d3c8228cc5e0ba25a659b60231e8cbbac9dde43b4e28d7018594287b4c22aeb`,
besteht die unabhängige Rekonstruktion in Python und JS.
`wall_mixed_tilt_capacity_v1` wird als freier geometrischer Ausschluss geprüft:
vier ganze NHHN-Poseboxen und alle sieben weiteren D4-Bilder bestehen beide
Prüfer. Gültige HHH- und NNNN-Unterpackungen bleiben gültig; zehn verfälschte
Belege werden in beiden Sprachen verworfen. Diese Kontrollen schließen keinen
ursprünglichen Testknoten. Eine stärkere Zeile, die alle Zwischenneigungen mit
Gewicht zwei zählt, bleibt **OFFEN**; ein endlicher Float-Pilot beweist sie nicht.

## 90. Analytische Erweiterung der Rahmen-Normalformen

**BEWIESEN / VERIFIZIERT-EXAKT.** Die signierten Rahmen-Normalformen gelten
jetzt bis |t|≤17/100 mit den explizit erweiterten Voraussetzungen. Definition,
Vorzeichenargumente und Grenzen stehen in `SIGNIERTE_RAHMEN_NORMALFORM_BEWEIS.md`.
Der unabhängige Konstantenreplay bestätigt zwölf Polynome und 284 Koeffizienten.
Die neuen Typen v4/v3/v3 sind notwendige Normalformen, keine Ausschlussblätter.

**BEWIESEN / VERIFIZIERT-EXAKT.** Zusätzlich gilt
`axis_pair_quadrant_normalform_v1` für beliebige Trennnormalen im ganzen
Nordostquadranten, einschließlich alter A-eigener Achsen. Hier müssen beide
Mittelpunkte A_y,C_y≤4/5 erfüllen. Definition und vollständiger Stützbeweis stehen
in `QUADRANTEN_PAAR_NORMALFORM_BEWEIS.md`.
24 Polynome mit 736 nichtnegativen rationalen Bernstein-Koeffizienten werden
unabhängig in beiden Sprachen rekonstruiert. Zwei gültige Dreiquadrat-Packungen
mit mehreren Trennoptionen bleiben vor und nach der Ersetzung exakt gültig;
acht verfälschte Belege werden verworfen. Diese Unterpackungen sind positive
Gegenkontrollen und keine Gegenbeispiele mit 17 Quadraten.

G1 bleibt 0/5; G2 ist für die 14 ausdrücklich gebundenen Original-Teilbäume
lokal erfüllt. Eine belastbare G3-Hochrechnung auf ganze Wurzeln liegt nicht vor.

## 91. Größere Quadrantenformen und Wandwinkel

**BEWIESEN / VERIFIZIERT-EXAKT.** Der Paar-Stützbeweis gilt sogar für
|a|,|c|≤2/5, bei A_y,C_y≤4/5. `axis_pair_quadrant_normalform_v2`
bindet dazu 24 Polynome und 736 nichtnegative Bernstein-Koeffizienten auf
[0,2/5]². Die vollständige Definition und die neue positive Höhenabschätzung
stehen in `QUADRANTEN_PAAR_NORMALFORM_BEWEIS.md`.

**BEWIESEN.** Für eine obere linke Ecke gilt Stützdominanz im gesamten
Südostquadranten für alle erlaubten Winkel, nicht nur bis 17/100.
Neben den zwei Koordinatenrichtungen genügt die einzige Eckkante im Quadranten;
die Differenz ihres Stützwerts faktorisiert zu (cos θ+|sin θ|−1)²/2.
`upper_left_corner_quadrant_normalform_v1` verwendet diese Aussage nur unter
seinen exakt geprüften Voraussetzungen für alle Nachbarn.

**BEWIESEN.** Ein neuer quadratischer Optionstest kontrolliert alle vier
Ecken der Zentrendifferenzbox und das exakte Maximum des univariaten Polynoms
(1+t²)(n·delta−1). Die Mindeststützweite einer Quadrat-Trennachse ist eins.
Der Test kann außerdem die falsche Winkelhälfte einer Trennoption ausschließen;
damit sind bedingte Quadrantenrichtungen bei breiten signierten Rahmenbändern
zulässig. Es wird ausschließlich eine frisch bewiesene Winkelhälfte benutzt.

**BEWIESEN.** `wall_angle_restriction_v1` schränkt nur durch Behältercontainment
erzwungene Winkel ein. Der positive konkave Zähler
1−2H+2r−(1+2H)r² wird auf dem ganzen ausgelassenen Intervall über beide
Endpunkte geprüft. Die Stellung wird dabei nicht verändert.
Die drei Definitionen und Gültigkeitsargumente stehen vollständig in
`RAHMEN_QUADRANTEN_UND_WANDWINKEL_BEWEIS.md`.

**VERIFIZIERT-EXAKT.** `data/general_frame_controls.json` dokumentiert fünf
gültige Unterpackungen, zehn frische Vorher-/Nachher-Packungschecks sowie zehn
in beiden Sprachen verworfene Mutationstests. Eine breit signierte Paarbox
enthält tatsächlich bedingte Trennoptionen; sie besteht beide unabhängigen
Normalform-Prüfer. Die Kontrollbelege behaupten keine Wurzelabschlüsse.
Die erste freie f10_c4-Achtertasche und ein breiteres f11_c3-Originalprofil werden
jetzt mit diesen neuen Formen untersucht. G1–G3 bleiben bis zu ganzen neuen
Original-Teilbaumabschlüssen unverändert.

## 92. Gemischte Aufwärtsachsen ohne Zählverzweigung

**BEWIESEN / VERIFIZIERT-EXAKT.** Für die Paarersetzung können bestimmte
ursprüngliche Trennnormalen mit negativer x-Komponente erhalten werden. Ist die
Normale +v_A oder +v_B mit positivem Eigentümerparameter und Δx≥4/29,
erzwingt die ursprüngliche Trennung unter A_y≥h_A bereits B_y−h_B≥1.
B ist damit vom neuen Achsenquadrat A′ vertikal getrennt. Der volle Bereich
|a|≤2/5, |b|≤1/2 wird von sechs rationalen Polynomen mit 142 nichtnegativen
Bernstein-Koeffizienten überdeckt; beide Sprachen rekonstruieren sie unabhängig.
Definition und Beweis stehen in `GEMISCHTE_AUFWAERTSACHSE_BEWEIS.md`.
`axis_pair_quadrant_normalform_v3` bindet diesen zusätzlichen Beleg ausdrücklich.
Die neue Folgerung wird weder aus einem Floatgewinn noch aus einer unbewiesenen
Neigungskorrelation abgeleitet.

**NUMERISCH.** Die kombinierte freie f10_c4-Überdeckung schließt inzwischen
alle endlichen D4-Auswahlen des breiten „generic0b“-Profils. Es enthält die sechs
ursprünglichen Zensusprofile 0–5. Der vollständige Python-/JS- und Baum-Replay
läuft; bis zu dessen Erfolg werden die fünf zusätzlichen Frontknoten nicht als
exakt geschlossen gezählt.

Inventarkorrektur: Unter den vier zusätzlichen Enthaltenheitstreffern sind zwei
überlappende Elternknoten und zwei bereits ausgeschlossene Knoten. Sie sind keine
vier zusätzlichen offenen Frontknoten. Die separate Nachprüfung bindet ihre
Quellsnapshots und zählt solche alternativen Belege getrennt vom Fortschritt der
ursprünglichen offenen Front.

## 93. Vollständige exakte Überdeckungen: 20 Original-Frontknoten

Stand nach `date`: 04.10.2026, 14:52:21 CEST.

**VERIFIZIERT-EXAKT.** Die breiteren f10_c4- und f11_c3-Überdeckungen bestehen
jetzt beide unabhängigen vollständigen Prüfer. Insgesamt sind 20 ursprüngliche
Frontknoten geschlossen. Jeder enthält alle 17 Quadrate; sämtliche physischen
D4-Auswahlen sind überdeckt. Die vollständigen Original-IDs, Quellsnapshots,
Klassen, Teilbäume und SHA-256 stehen in den folgenden Batchdateien.

| Familie | ursprüngliche Zensus-Indizes | ganze Knoten | Karten / Geometriekörper | frischer Python-Batch, CPU-s | Python / JS / Replay |
|---|---|---:|---:|---:|---|
| f11_c3 r.1 | 33–36 | 4 | 289 / 4 | 281,099027 | PASS / PASS / PASS |
| f11_c3 r.2 | 37–45 | 9 | 289 / 2 | 134,812387 | PASS / PASS / PASS |
| f10_c4 r.0 | 0–5 | 6 | 2309 / 6 | 220,532183 | PASS / PASS / PASS |
| f11_c3 r.1 | 50 | 1 | 291 / 2 | 20,693257 | PASS / PASS / PASS |

Die Messwerte sind Prozess-CPU des endgültigen Python-Batchreplays, einschließlich
der frischen Geometrieprüfung und aller Enthaltenheits-/Baumbindungen innerhalb
dieses Batches. Sie enthalten weder Suche und verworfene Piloten noch JS-CPU.
Sie liefern keine Obergrenze für einen ganzen Wurzellauf.

| Batchdatei unter `data/` | SHA-256 |
|---|---|
| `focus_f11c3_generic33_batch.json` | `5629a53f8a41b7b491537ca9c348f9dc47f434934e87a593ab6457529cdfc7e7` |
| `focus_f11c3_generic41_batch.json` | `859b8a70122fcd810d1fd614baced89bc891ac8f66b18d348653c64c82a496ce` |
| `focus_f10c4_generic0b_compressed_batch.json` | `41fdadddcaf1b016d6e88631e6a12c37275a3c5914ee70adb6242bece5ff9896` |
| `focus_f11c3_general50_complete_batch.json` | `3d43af09c3fdb6852f03fd45b646c5fcfc4ed7cf55fc33dbd5f84a4526b861dd` |

Python führt `tbnb_certify.replay` aus; JS rekonstruiert die gewöhnliche
Teilungs- und Blattsemantik unabhängig. Der neue geometrische Blattadapter ist
ausdrücklich definiert und bewiesen. Die bestehenden reinen Ladungsprüfer
`verify_classprofile_rules.py` / `verify_box.js` prüfen diese geometrischen
Blätter nicht; sie werden nicht als dafür bestandene Prüfer ausgegeben.

**BEWIESEN, Kompression.** Aus einer endlichen Überdeckung dürfen ganze
Geometriekörper entfernt werden, sofern anschließend die verbleibende Menge
gültiger Karten die vollständige Auswahl weiter ausschließt. Ein numerischer
UNSAT-Suchtest entscheidet lediglich, welche Teilmenge versucht wird; erst
die vollständige rationale Python-/JS-Nachprüfung beweist deren Überdeckung.
Die Blattsemantik bleibt dieselbe. f10_c4 schrumpft von 36 auf sechs
Geometriekörper, f11_c3-Zensus 50 auf zwei. Die entsprechenden ganzen Decks:

* `focus_f10c4_generic0b_compressed_pool.json`, SHA-256
  `cf3012716de97d2fc7ffa3fe036865ff22087a7ee6fab975d29d9f0b9e187e04`;
* `focus_f11c3_general50_compressed_pool.json`, SHA-256
  `153ec017f1d658a4080bb484e89fe44d2ed4ee6fa4a86ac5b1ac410f9643a9c6`.

**VERIFIZIERT-EXAKT, getrennte Zusatzbelege.**
`focus_f11c3_contained_ancestors_batch.json`, SHA-256
`77c7198504c897b18abfc7b3c73a729f52bc0534dcc021f5f46283f2da121817`,
schließt zwei überlappende Elternknoten und bestätigt einen schon zuvor
ausgeschlossenen Knoten mit dem neuen Beleg. Beide Sprachen und Replay PASS.
Diese drei Belege werden nicht zu den 20 ursprünglichen Frontknoten addiert.
Auch der frühere f10_c4-Zensus-0-Abschluss und die Neigungskinder werden nicht
doppelt gezählt. Keine fremden Zustände oder Wächter wurden verändert.

**VERIFIZIERT-EXAKT, echte Achsenkontrolle.**
`data/actual_mixed_vertical_controls.json` enthält eine gültige Dreiquadrat-
Packung, deren tatsächlich benutzte +v_A-Normale eine negative x-Komponente
hat. Beide Prüfer bestätigen vor und nach der Paarersetzung Nichtüberlappung;
drei verfälschte Vertikalbelege werden verworfen. Dies prüft den neuen
gemischten Achsenfall, nicht nur einen unbenutzten Satzbeleg. Die Unterpackung
ist kein Gegenbeispiel mit 17 Quadraten.

**OFFEN, Gates und Gesamtauftrag.** f11_c3 r.1/r.2 sowie f10_c4 r.0 bleiben
als ganze Wurzeln offen. Die ursprünglichen fünf G1-Testknoten sind weiterhin
0/5 vollständig geschlossen; ihre LP-Lücken wurden durch diesen Fokusansatz
nicht neu gemessen. Die neuen 20 lokalen Teilbäume bestehen exakte Prüfungen,
ersetzen aber den festgelegten G1-Test nicht. G2 im definierten Gateablauf und
G3 bleiben deshalb offen. Aus der gezielt ausgewählten tiefen Front kann keine
belastbare Gesamtkostenhochrechnung abgeleitet werden.

Die fehlende analytische Brücke ist eine vollständige Überdeckung aller
Rahmen-/Wandnachbarschaften der Wurzeln. Sie muss die Lage-, Höhen- und
Trennachsenbedingungen der neuen Normalformen geometrisch erzwingen oder die
anderen Fälle separat ausschließen. Für diese Brücke liegt noch kein Beweis
vor. Eine bloße Übertragung von SEMI-Burns auf ähnlich aussehende Stellungen
ist nicht zulässig. Die Übergabe steht in `HANDOVER_FOKUS.md`; das Manifest
bindet ausschließlich lokale Belege und Prüfer. Eine Lean-Implementierung der
neuen Blatttypen und eine belastbare Lean-Aufwandsschätzung sind noch offen.

## 94. Erneuter Auftrag: vollständige Restüberdeckung; Vorbild f10_c2 r.5

Stand (`date`): Sun Oct  4 15:57:46 CEST 2026. Die Arbeit wurde erneut aufgenommen. Die 20 vollständigen lokalen Profilzertifikate aus §93 bleiben gültig; keine der drei Wurzeln ist bisher vollständig geschlossen. Das vorige Übergabemanifest ist ein unveränderter historischer Schnappschuss.

Vorgehen:

1. **BEWIESEN (vorhandene Ladungssemantik):** Die globalen Punkt- und Regelbahnen einer fertigen Ladung bleiben für jedes andere Klassenprofil gültig. Nur die Klassenminima und die Bindung an den Zielknoten werden neu geprüft. Es wird keine neue geometrische Regel angenommen.
2. **NUMERISCH:** Drei kompakte, fertig geprüfte Gewichte aus der anderen Sitzung werden in den eigenen Ordner kopiert. Ein optimistischer Winkel-Suchfilter prüft zuerst fünf schwierige Restprofile (Zensus 6, 32, 51, 52, 53), dann den Katalog. Ein positiver Filter wird mit allen Intervallen neu geprüft; ein negativer Filter ist kein Ausschluss.
3. **VERIFIZIERT-EXAKT, nur nach erfolgreicher Prüfung:** Für geeignete Zielprofile entstehen gewöhnliche Klassenprofil-Zertifikate, mit vollständiger Winkelkette, Python- und unabhängigem JS-Test sowie Baum-Replay. Kein neuer Blatttyp ist nötig.
4. **OFFEN:** Die bisherigen Spiegelbäume und ursprünglichen Wurzelereignisse werden mit exakt geprüften Teilungskanten zu einer Restfront zusammengeführt. Konflikte und fehlende Kanten werden ausdrücklich ausgewiesen. Der Katalog mit 801 Profilen allein ist kein Beweis einer vollständigen Wurzelüberdeckung.
5. **OFFEN:** Nicht geschlossene lokalisierte Fälle werden durch die bewiesenen Rahmen-Normalformen und neue exakt geprüfte geometrische Produktfenster bearbeitet. Für unlokalisierte Fälle wird geprüft, ob die vergrößerte globale Regelbibliothek hilft. Eine Wurzel wird erst nach vollständiger Überdeckung als geschlossen bezeichnet.

Read-only Befund f10_c2 r.5: Die andere Sitzung schloss die Wurzel mit `PR10L`; der exakte Überschuss beträgt 10 391 973 Ladungseinheiten bei Budget 119 999 995 000. Ursache des Fortschritts war eine gemeinsame Bibliothek bereits gültiger Bahnen mit regelmäßigem Nachladen fehlender Spalten. Quellen und Kopierhashes stehen in `data/reuse_sources/provenance.json`.

## 95. Drei zusätzliche vollständige f11_c3-Profilüberdeckungen

Stand (`date`): Sun Oct  4 16:16:56 CEST 2026. **VERIFIZIERT-EXAKT:** Die Zensusprofile 51 (r.1), 52 und 53 (r.2) sind jeweils vollständig ausgeschlossen. Alle 17 Quadrate, sämtliche D4-Bildzuweisungen und die gewöhnliche Einblatt-Baumstruktur wurden frisch in Python und JavaScript geprüft. Jeder Deck hat 291 Karten aus zwei bereits bewiesenen freien Normalform-Körpern.

| Profil | Familienwurzel | Python | JavaScript | Baum-Replay | ganze Wurzel |
|---|---|---|---|---|---|
| 51 | f11_c3 r.1 | PASS | PASS | PASS | OFFEN |
| 52 | f11_c3 r.2 | PASS | PASS | PASS | OFFEN |
| 53 | f11_c3 r.2 | PASS | PASS | PASS | OFFEN |

Zertifikate und Prüfprotokolle: `data/renewed_f11c3_{51,52,53}_batch.json`, jeweils `_python_verify.json` und `_js_verify.json`; die gebundenen gewöhnlichen Teilbäume stehen in `state/tree_renewed_f11c3_*`. Insgesamt liegen zu diesem Zwischenstand **23** vollständige ursprüngliche Profilknoten vor. Das ist keine vollständige Überdeckung einer der drei Wurzeln. Die erste JS-Ausgabeumleitung überschieb den automatisch geschriebenen JSON-Bericht; alle drei JS-Prüfungen wurden mit getrennter Logdatei erneut ausgeführt, die gültigen Berichte sind hashgebunden.

## 96. Erweiterte lokale Profilabschlüsse und abgegrenzter Pilot

Nach erneutem `date`: fortgesetzter lokaler Stand am 04.10.2026. Die vier
Profile 97, 109, 110 und 176 aus f10_c4 r.0 schließen zusätzlich durch die
freie Geometriebibliothek und Projektionsketten. Je Profil binden
`data/renewed_geometry_<Index>_batch.json`, `_python_verify.json` und
`_js_verify.json` den vollständigen ursprünglichen 17-Quadrat-Knoten,
Quellsnapshot, Einblattbaum und Zertifikat-SHA. Alle drei Prüfungsschritte
sind PASS. Somit **27 neue geometrische ganze ursprüngliche Profilknoten**.

Zusätzlich schließt Profil 160 aus f11_c3 r.1 mit übertragenen global
gültigen Gewichten aus f11_c2 r.2. Python und JS berechnen dieselben exakten
Klassenminima und denselben strikten Überschuss **72 778 035 Einheiten**.
`certs/reuse_weight_160_cert.json`, SHA
`65a2a924fb144cab3f21f45f2b6054a1274c7db2f7c06bbec94c0aa735efabbe`,
ist an `state/tree_reuse_weight_160.json` und die ursprünglichen Klassen
gebunden. Die beiden nativen Prüfberichte und beide gewöhnlichen
Einblatt-Replays bestehen. Zusammen **28 neue ganze Profilknoten**,
weiterhin **0 ganze Fokuswurzeln**.

Die neue Geometrieauswahl ist eine eigene Fokus-Testmenge. Sie ersetzt
nicht die ursprünglich festgelegte G1-Testmenge:

| Fokusprofil | Familie | neue LP-Lücke | vollständig exakt geschlossen? | erster Suchpilot: Prozess-CPU-s | zusätzliche lokale Geometrie |
|---|---|---|---|---:|---|
| 6 | f10_c4 r.0 | nicht neu LP-bewertet | OFFEN | 4,443056 | drei freie Produktversuche; dritter bleibt nach Verfeinerung partiell |
| 32 | f10_c4 r.0 | nicht neu LP-bewertet | OFFEN | 30,071017 | 20 neue freie Produktfenster, aber endliche Restbelegung vorhanden |
| 51 | f11_c3 r.1 | geometrischer Ausschluss | VERIFIZIERT-EXAKT | 4,061891 | vollständige Python-/JS-Enumeration und Baum-Replay |
| 52 | f11_c3 r.2 | geometrischer Ausschluss | VERIFIZIERT-EXAKT | 4,296486 | vollständige Python-/JS-Enumeration und Baum-Replay |
| 53 | f11_c3 r.2 | geometrischer Ausschluss | VERIFIZIERT-EXAKT | 4,322682 | vollständige Python-/JS-Enumeration und Baum-Replay |

Die CPU-Spalte bezeichnet ausschließlich den ersten Suchpilot, nicht die
ganze Folge oder eine Wurzelsuchzeit. Der anschließende freie Produktlauf
für 6 kostet 223,475376 Prozess-CPU-s und bleibt offen; die Fortsetzung
seines dritten Körpers besitzt 2 386 geschlossene und 39 offene Blätter.
Der freie Produktlauf für 32 kostet 1 067,052407 Prozess-CPU-s und bleibt
offen. Die vollständigen Körper und Prüfkosten stehen in den einzelnen
`*_run.json`, `*_loop.json` und Verifikationsberichten. Kein Float-UNSAT
aus der Suchhilfe wird als geometrischer Nachweis gezählt.

**Korrektur einer Dateinamenszuordnung:** Zensusindex 32 gehört zu
**f10_c4**, nicht f11_c3. Einige historische Suchdateien tragen den
irreführenden Präfix `renewed_f11c3_32`. Die gebundenen Klassen, Familie
und Quellsnapshots waren und sind f10_c4. Die Belege werden nicht durch
Umbenennung ihrer SHA-gebundenen Pfade verändert.

**G1–G3:** In dieser gesonderten Fokusauswahl sind 3/5 ganze Profile exakt
geschlossen. G1 der ursprünglichen fünf Knoten bleibt **0/5**, nicht
erreicht. G2 ist für die gelieferten einzelnen Fokusprofile bestanden,
nicht für ganze Wurzeln. G3 bleibt OFFEN; diese lokalen Kosten erlauben
keine belastbare Hochrechnung auf alle Wurzeln.

## 97. Read-only-Vorbild f10_c2 r.5 und Übertragung seiner Gewichte

Die vom Nutzer genannte andere Sitzung wurde ausschließlich gelesen.
`F/schranke/state/tree_f10_c2_r.5.json` enthält einen Wurzelabschluss.
Der Beleg `f10_c2_r.5_PR10L_cert.json`, SHA
`b2289c8cdad3445be87df656b415419c71ad9df152b2414782fab7bba6e66534`,
besitzt übereinstimmende native Python-/JS-Berichte. Für
`[7 int,2 corner,2 hugL,6 mid]` gilt exakt
`Σ nΓ = 120010386973 > M = 119999995000`.

Der relevante Unterschied zu den früher ausgeschöpften Ansätzen ist die
Aktualisierung fehlender Spalten mit reduziertem Kostenwert im bestehenden
globalen Regelpool. Die anderen Treiber und Plätze bleiben unverändert.
Drei echte Zustandskopien samt Herkunfts-SHA stehen unter
`data/reuse_sources/`. Ein Gewicht wird übernommen, sein ursprüngliches
Profilminimum hingegen **nicht**: Die Minima der neuen Klassen müssen
erneut berechnet werden.

**NUMERISCH:** Die vollständigen 801-Profil-Screens
`reuse_f10c2r5_screen.json`, `reuse_f11c2r2_screen.json` und
`reuse_f11c2r4_screen.json` schließen mit diesen festen Gewichten nur
wenige Profile. Die 16er-Vorfilter dürfen aussichtslose Kandidaten
verwerfen; jeder als positiv ausgegebene Kandidat wird auf der ganzen
Kette mit Schrittweite 1 bewertet. Keine Beweisaussage folgt allein aus
diesen Float-Minima. Profil 160 hat die anschließenden exakten Prüfungen
bestanden. Die Kandidaten 310, 527 und 528 besitzen positive
Python-Nativberichte; solange ihre unabhängigen JS-Prüfungen nicht
ebenfalls bestanden sind, werden sie nicht zu den 28 Abschlüssen addiert.

## 98. Vollständige Wurzelpartition mit expliziten Restverpflichtungen

Ein Zensus offener IDs ist keine Überdeckung einer Wurzel. Deshalb wurden
die Wurzelereignisse aus D/d1 und die Mac-Teilbaumsnapshots vereinigt.
`tools/focus_rest_front.py` rekonstruiert jeden verwendeten Schritt
mit `tbnb_certify.split_children_tied`. Fehlende Kinder bleiben offen.
`data/focus_complete_rest_front_inventory.json` enthält 2 246 eindeutige
Knoten und **keinen Klassen- oder Teilungskonflikt**.

`tools/build_focus_root_partial.py` bindet die Wurzelprofile an die
vollständige Eckzonen-Fallregel. Er verwendet nur gewöhnliche q/a/x/y/t-
Teilungen, die bewiesenen geometrischen Vollprofilblätter, nachgeprüfte
Ladungsblätter und erneut berechnete Leerblätter. Ein fremder Float-Status
allein schließt nichts.

Die drei `state/tree_focus_root_*_imported_partial.json` besitzen frische
Python- und JS-Berichte mit identischem Baum-SHA und identischer offener
Knotenmenge. Python benutzt zusätzlich `tbnb_certify.replay`; JS
implementiert die gewöhnlichen Teilungen unabhängig:

| Wurzel | Teilungen | exakte Leerblätter | geometrische Vollprofilblätter | gebundene Ladungsblätter | offene Verpflichtungen | Wurzel |
|---|---:|---:|---:|---:|---:|---|
| f10_c4 r.0 | 424 | 108 | 10 | 124 | **446** | OFFEN |
| f11_c3 r.1 | 195 | 76 | 6 | 12 | **210** | OFFEN |
| f11_c3 r.2 | 136 | 58 | 10 | 0 | **169** | OFFEN |

Die **825 Verpflichtungen** sind noch nicht in diese exakte Wurzelpartition
eingebundene Abschlüsse. Sie sind nicht gleichbedeutend mit 825 erwiesenermaßen
geometrisch schwierigen Fällen: Darunter liegen bisher ungeprüfte
Float-Abschlüsse und frühere SEMI/g10-Blätter. Vollständige Partition
bedeutet vollständige Aufzählung des Beweisbedarfs, nicht Ausschluss des
gesamten Raums. Die Prüfer geben ausdrücklich
`PASS_EXACT_PARTIAL_GEOMETRIC_SUBTREE` und `whole_original_node_closed=false` aus.

**Historische Ladungsbelege, gesondert gezählt:** Die read-only-Prüfung
`data/foreign_charge_cert_readonly_audit.json` bestätigt 136 von 215
vorhandenen historischen Ladungsblättern ohne FAIL; bei 79 fehlt auf dem
Mac mindestens der vollständige Beleg. `data/imported_charge_subtrees.json`
bindet die eigenen Kopien an Originalklassen und Quellsnapshots. Native
Klassenminima dieser historischen Blätter wurden nicht erneut berechnet:
Die vorhandenen unabhängig ausgeführten Python-/JS-Berichte sind an ihre
Zertifikats-SHA gebunden und stimmen bitgenau überein. Frisch geprüft
wurden Übernahme, Klassenbindung und gewöhnliche Baumsemantik, in beiden
Sprachen. Diese 136 zählen nicht als neue Forschungsabschlüsse.

**Leerblätter:** 242 ursprüngliche Frontprofile besitzen die neu gebundene
rationale Wandhüllenprüfung aus `WAND_LEERBLATT_DEFINITION_BEWEIS.md`.
Beide Implementierungen und Einblatt-Replay bestehen. Auch diese
Buchführungs- und Leerabschlüsse werden nicht zu den 28 schwierigen
neuen Profilen addiert.

**Prüferkontrollen:** `data/root_replay_controls.json` bestätigt sechs
gültige kleine echte Wurzelpartitionen und 14 abgelehnte Manipulationen
in beiden Sprachen: fehlende Kinder und veränderte Kindklassen für alle
fünf Teilungsarten, falsches Leerblatt, falsche Ganzabschlussbehauptung,
falscher Quellhash und falscher Wurzelfall. Eine vollständig ausstehende
Wurzel wird als offen angenommen; ihr Bericht behauptet keinen ausgeführten
vollständigen Baum-Replay. Die zusätzlichen Kontrollen ersetzen keine
geometrische Blattprüfung.

## 99. Neuer analytischer Eck-Wand-Satz, Wirkung bislang null

**BEWIESEN / VERIFIZIERT-EXAKT:**
`ECK_WAND_HOHE_NEIGUNG_BEWEIS.md` schließt zwei vollständige rationale
Zweiquadrat-Produktkörper für beide Vorzeichen aus. Bei normalisierter
besetzter Ecke mit `|t_C|<=17/100` kann ein Wandquadrat mit
`|t_B|>=7/25` sein wandparalleles Zentrum nicht im Endbereich
`[6/5,31/20]` haben. Vier besetzte Ecken und der bewiesene globale
Eckersatz erlauben daher in f10_c4 r.0 die Vereinigungsdomäne:
zwei Endbereiche mit `|t|<=7/25` und der volle Mittelbereich
`[31/20,T-31/20]`. Dieser Schluss darf bei f11_c3 nicht ohne Nachweis
der betreffenden physischen Eckbesetzung benutzt werden.

**NUMERISCH:** Feste vorhandene Gewichte bleiben trotz dieser gültigen
Geometrieverengung unverändert schwach:

| Gewichtquelle | `Σ nΓ-M` vorher | nach Ecknormalisierung | nach Winkel-/Lagefilter | Wurzel geschlossen? | Prozess-CPU-s |
|---|---:|---:|---:|---|---:|
| f10_c2 r.5 PR10L | −0,227514993174 | −0,227514993174 | −0,227514993174 | OFFEN | 93,330800 |
| f11_c2 r.4 PR16L | −0,282469218809 | −0,282469218809 | −0,282469218809 | OFFEN | 96,603435 |

Hier ist das Vorzeichen die Ladungssumme minus Budget; positive Werte
wären Ausschlüsse. Das ist das Gegenteil der früher benutzten LP-Lücke
`M-need`. Die Werte werden deshalb nicht als LP-Lückengewinne bezeichnet.
Die vollständigen Berichte sind `data/c4_filter_w10.json` und
`data/c4_filter_w11.json`. Kein neuer LP-, Wurzel- oder G1-Abschluss.
Ein neu optimiertes Gewicht unter der Vereinigungsdomäne wurde damit
noch nicht getestet; ein Gewinn daraus bleibt eine offene Möglichkeit.

## 100. Neigungsabhängiger Hohlraum-Pilot an der breiten Reststellung

**VERIFIZIERT-EXAKT, partiell:** Im dritten noch offenen freien
17-Quadrat-Produktfenster von Fokusprofil 6 schließen garantierte
Minkowski-Kerne 20/32 Winkelzellen des breiten inneren Quadrats.
Sein verbleibendes Winkelintervall ist
`[20711/80000,20711/50000]`. Für das breite Wandquadrat schließen
27/32 Winkelzellen, auch nach der ersten Einschränkung; Restintervall
`[0,20711/320000]`. Zwölf anschließende Lagekontraktionen erhalten
alle verbleibenden Packungen.

Belege: `data/renewed_cavity6_int.json`,
`renewed_cavity6_joint_mid.json`, `renewed_cavity6_box.json` mit jeweils
frischen Python- und JS-Replays. Die gesamte ursprüngliche
Geometriefensterüberdeckung folgt erst, wenn auch der nach diesen
notwendigen Einschränkungen verbleibende Körper ausgeschlossen ist und
die Übergänge exakt gebunden sind. `data/renewed_cavity6_poly_*` ist
der Suchpilot dieses Restkörpers. Bis dahin bleibt Fokusprofil
6 vollständig OFFEN. Ein abgeschlossener Zwischenkörper allein darf
nicht als Ausschluss seines größeren Ausgangskörpers übertragen werden.

### 100.1 Gemessener Rest nach der ersten vollständigen Verfeinerung

Die Endkarte `data/renewed_cavity6_poly_refine.json` ist **partiell**:
2 014 geschlossene und **27 offene** Blätter nach 900,372758
Prozess-CPU-s Suche. Die frischen Python- und JS-Replays bestätigen
dieselben Zahlen und denselben SHA
`40ef52af23dd5c147d5304896b21a3a09b495fb35bdfc8bce520340d8b65f7c3`.
Die anschließende Young-Verfeinerung ist in
`data/renewed_cavity6_poly_continue.json` beziehungsweise dem zugehörigen
Suchlog dokumentiert. Bis zu deren vollständigem Ausschluss gibt es
keine gültige Übertragung dieses größeren Originalfensters.

Der alternative freie Achtquadrat-Unterkörper schließt nicht: nach
300,133246 Prozess-CPU-s Suche stehen 245 geschlossenen Blättern 1 326
offene gegenüber. Auch das wird ausdrücklich nicht als Ganzabschluss
oder Gegenbeispiel ausgegeben.

## 101. Neue geprüfte Wandkapazität, bislang kein unmittelbarer Restabschluss

**BEWIESEN / VERIFIZIERT-EXAKT:**
`ZWEI_HOCHGENEIGTE_WANDQUADRATE_BEWEIS.md` schließt die vollständige
Vierquadrat-Domäne von zwei normalisierten besetzten Ecken und zwei
mid-Wandquadraten mit `|t|>=2/5` aus. Zwei freie Produkte überdecken alle
Vorzeichen: 344/0 und 269/0 geschlossene/offene Blätter. Python und JS
bestätigen beide. Die vollständigen Such- und Prüfungskosten sind
172,851231 und 152,879475 gemessene Prozess-CPU-s.

In f10_c4 folgt `n_H<=1` je Wand und `n_H<=4` insgesamt. Anders als die
frühere N/H-Regel setzt dieser Satz bei den zwei Ecken nur die bereits
bewiesene Grenze `|t_C|<=17/100` voraus. Die benötigte globale
Eckersetzung verändert die H-Quadrate nicht. Bei f11_c3 wird nur die
bedingt gültige Ein-Wand-Aussage benutzt, wenn beide Ecken nachgewiesen
besetzt sind; eine globale Vierergrenze wird dort nicht verwendet.

`data/c4_high_wall_capacity_front_audit.json` findet in den 446 bisherigen
offenen f10_c4-Verpflichtungen **0 direkt durch diese Regel geschlossene
Profile**. Eine Zählregel für künftig erzeugte Bandfälle ist damit
bewiesen, die für G1 benötigte Schließungswirkung jedoch nicht erreicht.

## 102. Vier übertragene Ladungsabschlüsse und gebundene Prüfquittungen

Inzwischen bestehen alle vier Kandidaten beide **nativen** exakten
Minimaprüfungen sowie die Klassen-/Baumbindung:

| Zensusindex | Fokuswurzel | exakter Überschuss in Zertifikatseinheiten | Python | JS | gewöhnliches Einblatt-Replay |
|---|---|---:|---|---|---|
| 160 | f11_c3 r.1 | 72 778 035 | PASS | PASS | PASS |
| 310 | f10_c4 r.0 | 3 681 255 045 | PASS | PASS | PASS |
| 527 | f11_c3 r.2 | 11 773 566 505 | PASS | PASS | PASS |
| 528 | f11_c3 r.2 | 5 832 747 878 | PASS | PASS | PASS |

Die nativen Belege stehen in `certs/reuse_weight_<Index>_{cert.json,verify.json,cert_js.json,js_out.json}`.
Damit insgesamt **31 neue ganze ursprüngliche Profilknoten**:
27 geometrische und vier Ladungsabschlüsse. Die zusätzliche Bestätigung
von 136 historischen Ladungsprofilen und 242 Leerprofilen bleibt davon
getrennt.

`data/imported_charge_subtrees_bound.json` und
`data/own_charge_subtrees_bound.json` enthalten neue Quittungsbindungen,
welche zusätzlich die nativen Berichtdateien und den JS-Eingang per
SHA-256 festschreiben. Die ursprünglichen Baumquittungen bleiben als
historische Schnappschüsse unverändert erhalten. Diese Bindungsprüfung
ersetzt die nativen Minimaprüfer nicht; für die vier neuen Kandidaten
wurden beide Minimaprüfer tatsächlich frisch ausgeführt.

`data/charge_receipt_controls.json` bestätigt einen gültigen Beleg und
neun in beiden Sprachen abgelehnte Manipulationen. Die Kontrolle deckte
eine fehlende Konsistenzprüfung des Ganzabschluss-Metadatenfelds im
JS-Quittungsadapter auf; sie ist korrigiert. Sämtliche ursprünglichen
gültigen Belege haben dieses Feld `true`, ihre geometrische Aussage
ändert sich dadurch nicht.

Die neue Wurzelversion heißt `state/tree_focus_root_*_final_partial.json`.
Gewöhnlicher Struktur-Replay besteht; die frischen vollständigen
Python-/JS-Replays werden gesondert protokolliert:

| Wurzel | Teilungen | leer | Geometrie | Ladung | offene Verpflichtungen | Wurzel |
|---|---:|---:|---:|---:|---:|---|
| f10_c4 r.0 | 424 | 108 | 10 | 125 | **445** | OFFEN |
| f11_c3 r.1 | 195 | 76 | 6 | 12 | **210** | OFFEN |
| f11_c3 r.2 | 136 | 58 | 10 | 2 | **167** | OFFEN |

**822 verbleibende Verpflichtungen**, kein vollständiger Wurzelabschluss.

### 102.1 Was nach den zwei f11_c3-Ladungsabschlüssen fehlt

527 und 528 sind zwei von **drei**, nicht zwei von zwei Kindern einer
gewöhnlichen t-Teilung einer mid-Klasse mit n=2 bei k=1243. Ihr drittes
Geschwister ist Zensusindex 529, in dem beide Quadrate im niedrigen Band
liegen. Die exakten Minima dieses Geschwisters lassen sich aus den
identischen gewichteten Klassen in den beiden nativen Belegen
wiederverwenden. Sie ergeben für dieses eine Gewicht den Überschuss
**−108 070 749**, also keinen Ausschluss. Der exakte Herkunfts- und
Identitätsvergleich steht in `data/reuse_weight_529_derived_screen.json`.
Dies ist eine exakt bestätigte Wirkungslosigkeit dieses Gewichtsnachweises,
kein Beweis, dass das ganze Profil-LP offen sein muss, und kein
geometrisches Gegenbeispiel. Der Elternknoten bleibt offen, solange
dieses dritte Kind nicht ausgeschlossen ist.

## 103. Neue Kompositionsdefinition und Kontrollbelege

**BEWIESEN:** `HOHLRAUM_KONTRAKTIONSKETTE_BEWEIS.md` definiert
`core_constraint_chain_cover_v1`: vollständige notwendige Winkel- und
Lagerestriktionen eines freien Produktkörpers, gefolgt vom Ausschluss
des gesamten Restprodukts. Die Gültigkeit folgt durch Induktion über
die exakt gebundenen Restintervalle. Dieser Typ fügt keine unbewiesene
geometrische Ungleichung hinzu.

Der echte Zweiquadrat-Kontrollkörper besteht Python und JS.
`data/core_chain_controls.json` bestätigt darüber hinaus sechs in
beiden Sprachen abgelehnte Manipulationen: fehlende oder wiederholte
Reststufe, falscher Hash, partieller Endkörper, zu kleiner Endkörper
und eine fehlende Winkelzelle. Die n=17-Anwendung bleibt bis zum
vollständigen Ausschluss ihrer Endkarte OFFEN. Eine neue, geprüfte
Kompositionssemantik ist kein Beleg für eine geschlossene Wurzel.

## 104. Endstand der frischen Wurzelprüfung und weiterer analytischer Pilot

Unmittelbar gelesene Uhr: `Sun Oct  4 18:55:44 CEST 2026`.

**VERIFIZIERT-EXAKT, vollständige partielle Partitionen:** Alle sechs
frischen Python-/JS-Berichte zu `tree_focus_root_*_final_partial.json`
stehen auf `PASS_EXACT_PARTIAL_GEOMETRIC_SUBTREE`. Beide Implementierungen
bestätigen je Wurzel denselben SHA und dieselben geschlossenen/offenen
Blätter; Python bestätigt zusätzlich `tbnb_certify.replay`.
Die offenen Verpflichtungen sind weiterhin **445 / 210 / 167 = 822**.
Die Anzahl neuer ganzer ursprünglicher Profile bleibt **31**, davon
27 Geometrie- und vier nativ geprüfte Ladungsabschlüsse. Kein vollständiger
Wurzelabschluss.

### 104.1 Exakt bestätigte Grenze des Hohlraumansatzes

Die zweite Verfeinerung `data/renewed_cavity6_poly_continue.json`, SHA
`f07006aed179ffc84328eead0b56a355606556189be49db82108f146667ed30f`,
besitzt **4 385 geschlossene und 25 offene Blätter**. Python und JS
bestätigen diesen partiellen Körper. Die zusätzliche Suche kostete
900,030393 Prozess-CPU-s; die offene Blattzahl sinkt gegenüber der
vorherigen Stufe nur von 27 auf 25. Diese Messung begründet keine
Hochrechnung auf eine vollständige Schließung. Eine gültige Komposition
mit den zuvor bewiesenen notwendigen Einschränkungen verlangt weiterhin
Ausschluss jedes Restblatts.

### 104.2 Analytische Winkelkappen für das dritte f11_c3-Kind

**VERIFIZIERT-EXAKT, notwendige Einschränkungen:** Im ersten freien
Geometriefenster von Profil 529 liefert die tatsächliche Lagehöhe sieben
Winkelkappen. Die drei Eckquadrate erfüllen dort bereits
`|tan(θ/2)|<=21/1000`. `renewed_f11c3_529_wallcaps.json` besteht beide
rationalen Prüfer. Eine anschließende freie Produktverfeinerung bleibt
nach 60,080231 Prozess-CPU-s Suche bei **112 geschlossenen / 509 offenen
Blättern**; beide exakten Prüfer bestätigen diese Zahlen. Sie deckt nur
dieses Produktfenster ab, nicht sämtliche D4-Zuordnungen des Profils.

Für das ganze gebundene Profil vermeiden gewöhnliche t-Teilungen die
unmöglichen Winkelbereiche. `state/tree_wallcap_profile529.json`
überdeckt das vollständige Originalprofil: vier Teilungen, sechs exakt
leere Kinder und **ein offenes Restkind**. Beide Prüfer bestätigen den
partiellen Baum. Gültigkeitsargument und Reproduktionspfade stehen in
`WANDWINKEL_TEILUNG_BEWEIS.md`. Die drei betroffenen mid-Klassen erhalten
k=317,868,868; die Eckklasse k=126. Keine neue Blattart.

### 104.3 Optimierung vorhandener globaler Spalten

**NUMERISCH, kein Ausschluss:** Der erneute LP-Pilot für das vollständige
Profil 529 benutzt 154 vorhandene globale Punktbahnen und 1 054 Regelbahnen
von f11_c2 r.4. Alle Warmzeilen werden nach Klassenenthaltenheit neu
zugeordnet. Die Quelle wird ausdrücklich nicht als Vorfahr behauptet;
`data/reopt_global_529_provenance.json` bindet die eigene Kopie.
Nach 26 Iterationen steht der Stichproben-LP-Wert bei M=1,995703069781
gegen need=2, also einer scheinbaren Lücke −0,004296930219. Der vollständige
Float-Minimatest liefert jedoch UB=2,130049647925 und **keinen Ausschluss**.
Der Lauf endet am Budget; 233,7 Prozess-CPU-s einschließlich Initialisierung
und abschließendem Minimatest. Ein negativer Stichproben-LP-Wert ersetzt
keinen vollständigen Minimatest und darf nicht als Blattbeweis gelten.

Auch das feste Endgewicht dieses Piloten schließt das analytisch
verengte Restprofil nicht: schon der optimistische Schritt-16-Test liefert
Ladungssumme minus Budget **−0,071573327459**. Der vollständige Schritt-1-
Test ist deshalb nicht ausgeführt. Beleg:
`data/wallcap_profile529_weight_screen.json`. Auch die eigene Optimierung des verengten Restprofils endet ohne Ausschluss:
29 Iterationen, M=1,997974952384 gegen need=2 im Stichproben-LP, aber
UB=2,051442199883 im vollständigen Float-Minimatest. Gemessene Kosten
235,8 Prozess-CPU-s einschließlich Initialisierung und Abschlussprüfung.
Beide Läufe stehen vollständig in `data/reopt_global_529_pilots.json`.
Der niedrigere Float-UB ist kein exakter Abschluss; der ganze Knoten 529
bleibt offen. Die gesamte notwendige Einschränkung wird mit dem partiellen
gewöhnlichen Teilbaum separat übergeben.

### 104.4 Urteil und fehlende universelle Brücke

**G1 NICHT ERREICHT:** ursprünglich 0/5 ganze Testknoten. Die nach dem
Fokuswechsel untersuchten fünf anderen Profile besitzen 3/5 ganze
geometrische Abschlüsse; diese andere Auswahl erfüllt das ursprüngliche
Gate nicht rückwirkend. **G2** ist für die gelieferten lokalen ganzen
Profile bestätigt, nicht für die verlangten vollständigen G1-Teilbäume.
**G3 OFFEN:** Kein gemessener vollständiger Wurzelabschluss erlaubt eine
belastbare CPU-/Wanduhrhochrechnung oder eine Zusage unter 40 CPU-h.

Zum Schließen fehlt eine universelle Überdeckung der offenen Rahmen- und
Nachbarschaftstopologien: Jeder verbleibende Fall muss entweder die
Voraussetzungen einer geprüften Normalform / SEMI-Burns-Domäne erfüllen
oder anderweitig vollständig ausgeschlossen werden. Die neuen lokalen
Wand- und Ecklemmata beweisen diese Brücke bislang nicht. Eine bloße
Sammlung weiterer Beinahe-Fenster wäre kein Beweis. Priorität hat daher
für einen Architekturumbau diese globale Fallüberdeckung; die hier
bewiesenen lokalen Lemmata und nativen Ladungspools stehen als geprüfte
Bausteine zur Verfügung. Ihr Lean-Anschluss ist definiert, aber hier
nicht implementiert oder mit belastbarer Aufwandsschätzung versehen.

Die aktuelle Übergabe ist `HANDOVER_FOKUS.md`, der maschinenlesbare
Registerstand `CURRENT_STATUS.json`. Das v3-Manifest
`data/focus_partial_handover_manifest.json` bindet Dateien und vorhandene
Prüfquittungen. Seine Prüfung ist ausdrücklich eine Hash- und Bindungs-
prüfung, kein neuer Geometriereplay. Das ältere v2-Manifest bleibt als
historischer Schnappschuss erhalten.
