# Entscheidung der Cloud zum lokalen Zwischenstand (LOCAL_STATUS.md, 28.09.2026 ~17:10)

## Antwort zur Frage bei u10_none_0334

Der positive Check (+0,00001 bei it 94) wurde zu Recht nicht gewertet. `true_check` verlangt eine relative Float-Marge über `safety = 5e-4`:

    Σ n_k m_k > c·w · (1 + 5e-4)

+0,00001 liegt darunter. Das ist kein Fehler im Code.

Die Marge ist aber strukturell zu klein:
- Der LP-Wert 6,956185 lässt absolut 0,044 Luft.
- Bei c·w ≈ 120 sind das relativ höchstens 0,044/120 ≈ 3,7e-4, also weniger als 5e-4. Bei höheren Deckeln wird es noch weniger.
- Die Schwelle war damit für 0334 unerreichbar, selbst bei perfekter Konvergenz.

Hinzu kam ein Fehler in `capped_lp.py`, der in der Cloud heute behoben wurde:
- Ein „stall“ bei Stride 16 brach alle Strides ab. Die feinen Strides 4 und 1 wurden deshalb nie erreicht.
- Die zentrale IPM-Lösung ist entartet. Verletzungen tauchen dann immer an anderer Stelle wieder auf, daher das Pendeln der Surplus-Werte zwischen −0,2 und ±0.
- **Neu:** Ein stall führt zum nächstfeineren Stride. Nur beim feinsten Stride ist Schluss.
- **Neu:** Liegt der LP-Wert klar unter dem Bedarf und scheitert die wahre Prüfung trotzdem, verlangt das LP eine gleichmäßige Zeilenmarge (`set_margin`, bis zu 3 Stufen).
- **Neu:** Die Float-Schwelle ist über `CHECK_SAFETY` einstellbar. Die exakte Prüfung entscheidet ohnehin.

## Entscheidungen

### 1. Die übrigen Muster ohne Ecke (c = 0) stoppen

u10_none_0343, 0424, 1234, 1243, 1324 und 1333 sind **als Einzelzertifikate hoffnungslos**. Ihre LP-Werte liegen bei ≥ 7 = Bedarf, auch nach dem Lockern des Deckels. Der LP-Wert auf gesampelten Zeilen ist eine Unterschranke des wahren LP-Werts; kein Gewichtssystem dieser Variablenmenge schließt sie aus.

Das deckt sich mit der Cloud-Analyse (`../ANALYSE_3333.md`):
- **Symmetrie:** Für D4- bzw. spiegelsymmetrische Muster ist das ungebundene LP gleich dem gebundenen. Das betrifft 0343 und 0424, die unter x → T−x invariant sind.
- **Volles System:** Das volle gebundene System liefert für Profile ohne Ecke auf dem Gitter genau den trivialen Wert, also Bedarf ± 0.
- **Ursache:** Seitenquadrate „schmiegen“ sich an die leeren Ecken. Die fraktionale Packung ist der Rahmenring der Atlasfamilie bei L = 4 + 1/√2 ≈ 4,7071, deren Eckquadrate entlang der Wände gleiten können.

### 2. u10_none_0334: genau ein gezielter Nachlauf

Der LP-Wert liegt unter dem Bedarf (6,956 < 7), daher lohnt sich ein letzter Versuch:
- neuer Code (`capped_lp.py` aus diesem Verzeichnis);
- `CHECK_SAFETY=1e-4`;
- Warmstart nur aus den eigenen Zeilen.

Die exakte Prüfung (`exact_pool.py`, danach die JS-Nachrechnung in der Cloud) entscheidet. Scheitert der Lauf, geht 0334 in die Aufteilungsbehandlung (Punkt 4).

```
export KEEP=keep_orbits_v1.pkl CHECK_SAFETY=1e-4 ROWLIB=u10_none_0334_rows.pkl ROWACTIVE=0 ROWD4=0
python3 -u run_untied_cert6.py 10 - 0,3,3,4 > log_cd4_u10_none_0334_rerun.txt 2>&1
```

### 3. Lokal weiter nur Muster mit Ecken (c ≥ 1), mit dem neuen Code

Der Treiber nimmt die minimale Eckenzahl als 4. Argument:

```
export KEEP=keep_orbits_v1.pkl CHECK_SAFETY=1e-4
python3 -u cover_driver4.py 4 10,8 4 1 > log_cover_local_c1.txt 2>&1
```

Abbruchregel (`auto_prune.py`), weiter sinnvoll:
- Abbruch, sobald der Zielwert nach der Stride-16-Konvergenz ≥ Bedarf ist (flach über ≥ 30 Iterationen);
- auch bei Bedarf − 0,02 ≤ obj < Bedarf, wenn über ≥ 50 Iterationen kein Check positiv wird.

Abgebrochene Muster bitte in `cover4_state_*.json` unter `failed` lassen. Die Cloud übernimmt sie in die Aufteilungsbehandlung.

### 4. Arbeitsteilung

**Lokal:** f = 10 und f = 8 mit mindestens einer Ecke, als ungebundene Einzel-LPs wie bisher.

**Cloud:** alle Muster ohne Ecke (c = 0) für alle f, auch f = 10 und f = 8, sowie alle lokal gescheiterten Muster. Dafür nutzt die Cloud gebundene Profile mit symmetrischen Aufteilungen:
- **Eckzonen-Lemma:** höchstens ein Quadrat je Ecke in den Zonen der Breite 2/5.
- **Innenring/Kern:** Das Innere wird in Ring und Kern zerlegt.
- **Befunde, bisher numerisch auf dem Gitter:**
  - Beim f=12-Profil ohne Ecke sind die Fälle „keine Eckschmieger“ und „einer links, einer rechts“ schon fraktional unzulässig.
  - Für f = 6 mit 4 Ecken fällt der Gitterwert von +0,074 auf −0,213, wenn ein Kernquadrat vorgegeben ist (1 Kern).
  - Bei 2 Kernquadraten bleibt er mit +0,023 knapp darüber.
- **Vorteil:** Ein gebundenes Profil deckt alle Muster gleicher Ecken- und Seitenzahl auf einmal ab. Pro f ist das für c = 0 nur eine Profilfamilie statt 13–16 Einzel-LPs.

Doppelte Rechnungen gibt es damit nicht. Die Cloud rechnet lokale c ≥ 1-Muster nur nach, wenn sie als `failed` gemeldet sind.

## Rückgabe

Wie bisher auf den Branch `local-results`. Die Cloud übernimmt nur neue oder geänderte `*_ucert.json` unter `steps/local/`; `import_local.sh` wurde entsprechend korrigiert. Pool und JS-Nachrechnung rechnet sie immer selbst neu.

## Nachtrag (28.09., ~17:40): Simplex statt Innere-Punkte-Löser

Vergleich in der Cloud am selben Muster (u12_BLBR_2242, gleiche Warmstart-Bibliothek, gleiche Last):

| Löser | Iterationen | Zeit bis zum Ausschluss | Float-Überschuss |
|---|---:|---:|---:|
| IPM ohne Crossover (bisher Standard) | 24 | 10612 s | +0,0024 |
| Dualer Simplex | 74 | 4179 s | +0,0040 |

Die IPM-Lösungen sind dicht: fast alle Gewichte sind positiv, jeder Sweep verarbeitet alle Regelbilder. Simplex-Ecken sind dünn besetzt, jede Iteration ist dadurch mehrfach billiger.

**Empfehlung für alle weiteren lokalen Läufe:** `export LP_SOLVER=simplex` zusätzlich zu `CHECK_SAFETY=1e-4`, dazu den aktuellen `capped_lp.py` aus diesem Verzeichnis.

Neu im aktuellen `capped_lp.py`:
- Gewichte < 1e-8 werden einheitlich verworfen.
- Die Stall-Länge ist einstellbar.

## Nachtrag 2 (28.09., ~21 Uhr): gebundene Familien statt Einzel-LPs, auch lokal

Stand: Lokal sind auch Muster mit einer Ecke gescheitert, nämlich f = 10, BL, (0,3,3,3) und (0,4,2,3). Die Ursache ist dieselbe wie bei den Mustern ohne Ecke. An leeren Ecken sitzen Seitenquadrate nah an der Ecke („Eckschmieger“). Ein einzelnes LP kann das nicht ausschließen, das betrifft auch einzelne leere Ecken.

In der Cloud trägt dagegen der **gebundene Familien-B&B** (`tbnb.py`):
- f = 5 ist vollständig.
- Die Fälle (3,3,3,3) mit bis zu drei Eckzonen-Quadraten sind ausgeschlossen, darunter (2,1) einschließlich aller Innenring/Kern-Kinder.
- Die Familien f = 6 und f = 9 mit 4 Ecken laufen.
- Eine Familie (f, c) deckt alle Muster mit Rahmenzahl f und c Ecken zugleich ab.

**Entscheidung:** Die lokalen Rechner stellen auf gebundene Familien um.
- **Mac:** f = 10, Familien c = 4, 3, 2, 1.
- **Workstation:** f = 8, Familien c = 4, 3, 2, 1.
- Die Cloud rechnet c = 0 für alle f sowie f = 6, 7, 9, 11.

```
export KLEDDAMAG_SRC=...                      # wie bisher
./tbnb_queue_local.sh 1 10:4 10:2 &           # Mac, zwei Ströme
./tbnb_queue_local.sh 1 10:3 10:1 &
./tbnb_queue_local.sh 1 8:4 8:2 &             # Workstation
./tbnb_queue_local.sh 1 8:3 8:1 &
```

- Laufende Einzel-LPs dürfen zu Ende laufen. Bestehende `*_ucert.json` werden weiter übernommen.
- **Rückgabe:** Je Familie `tbnb_f*_c*/root.json`, `events.jsonl` und `lib/*.npy` (Gewichte der Knoten). `rows/` wird nicht gebraucht. Die Cloud prüft alles selbst mit `tbnb_certify.py`: Baum-Nachspiel, Fallregel und Lemma exakt, jedes Blatt exakt, dazu eine JS-Stichprobe.
- **Branches:** `local-results` (Mac) und `local-results-ws` (Workstation). Beide werden von der Cloud eingelesen.

## Nachtrag 3 (29.09., ~08:30 UTC): Code-Update für alle Rechner (Mac, Workstation, f=7-Session)

Bitte `capped_lp.py` und `tbnb.py` aus diesem Verzeichnis übernehmen (Branch `claude/epic-wozniak-59y8ab`) und die Läufe neu starten. Der Neustart setzt aus `events.jsonl` fort; verloren gehen nur die gerade laufenden Knoten.

1. **Zeitlimit je LP-Lösung:** Simplex bis `LP_TLIM`, Standard 1200 s, danach IPM bis `LP_TLIM2`, Standard 2400 s. Endet auch das nicht, wird der Knoten geometrisch geteilt. In der Cloud hingen einzelne Simplex-Lösungen über 7 h.
2. **Teilung ohne LP-Gewichte:** Ist ein Knoten so geteilt worden, übernehmen die Kinder Gewichte und Warmstart des Elternknotens. Vorher gab es einen `KeyError: 'lib'`.
3. **Resume-Reparatur:** Stürzt der Lauf zwischen dem Split-Ergebnis und dem Anlegen der Kinder ab, legt der Neustart die fehlenden Kinder an. Sonst bliebe ein Teilbaum unbemerkt offen; die Cloud-Prüfung würde das zwar bemerken, der Lauf aber nicht.
4. **Stagnationsregel:** Ändert die Teilung des Elternknotens den LP-Wert nicht (|M − M_Eltern| < 1e-3), wird das größte Stück geometrisch halbiert. Das betrifft lange Ketten von Winkelhalbierungen. Beispiele: f10_c4 mit M = 6,2039 in Tiefe 19–27, f9_c4 in der Cloud mit M = 4,232 über 10 Ebenen. Die Regel betrifft nur die Wahl der Teilung; die Kinder decken den Knoten immer vollständig ab.

**Umstieg ohne Verlust:** Kein Lauf fängt bei 0 an. Jeder erledigte Knoten steht in `tbnb_f*_c*/events.jsonl`, seine Gewichte liegen in `lib/*.npy`. `tbnb.py` liest beides beim Start ein und rechnet nur offene Knoten. Verloren gehen nur die gerade laufenden Knoten, höchstens NPAR je Strom. Bisherige Teilungen und Ausschlüsse bleiben unverändert gültig; die neuen Regeln gelten nur für künftige Knoten.

1. Laufende Queues und `tbnb.py`-Prozesse stoppen (Ctrl-C oder `kill`).
2. Nur `tbnb.py` und `capped_lp.py` aus `steps/local/` des Branches `claude/epic-wozniak-59y8ab` übernehmen, z. B.
   `git fetch origin claude/epic-wozniak-59y8ab && git checkout origin/claude/epic-wozniak-59y8ab -- research/claude-global-20260928/steps/local/tbnb.py research/claude-global-20260928/steps/local/capped_lp.py`.
   Die Verzeichnisse `tbnb_f*_c*/` **nicht** löschen, überschreiben oder zurücksetzen, also kein `git reset --hard` und kein `git clean`.
3. Dieselben Startbefehle wie vorher erneut ausführen, z. B. `./tbnb_queue_local.sh 3 10:4 10:2`. Existiert `root.json` bereits, wird es nicht neu erzeugt; der Lauf setzt fort. Im Log erscheinen dann direkt Knoten mit hohem `done=`.

## Nachtrag 4 (29.09., ~13:45 UTC): Beschleunigung ohne Qualitätsverlust (`tbnb.py`)

Bitte wie in Nachtrag 3 übernehmen. Nur `tbnb.py` austauschen und die Läufe neu starten; der Lauf setzt fort, bisherige Ergebnisse bleiben erhalten.

1. **V1 – früher Abbruch bei Teilungsknoten** (`EARLY_SPLIT`, Standard 0,05; vorher faktisch 0,25): Ein Knoten wird geteilt, sobald der LP-Wert auf den gesammelten Zeilen ≥ Bedarf + 0,05 ist, sofern der Deckel nicht bindet.
   - Dieser Wert ist eine untere Schranke des LP-Werts über alle Zeilen. Ein Ausschluss mit diesem Gewichtssystem ist dann unmöglich; die weitere Rechnung verfeinert nur die Duale für die Wahl der Teilung.
   - Aufwand: Teilungsknoten verbrauchten in der Cloud etwa 40 % der Rechenzeit.
2. **V2 – feine Kette erben** (`INHERIT_WIDTH=1`): Brauchte der Elternknoten die feine Winkelkette (1/6000), rechnet das Kind direkt fein und nicht zuerst grob.
3. **V3 – Gewichte der Geschwister:** Vor dem LP werden neben den Vorfahren auch die Gewichte bis zu vier bereits LP-ausgeschlossener Geschwister geprüft (`excluded_lib`).

Die Gültigkeit ist unberührt. Kinder decken den Knoten immer ab, und jedes Blatt wird in der Cloud exakt geprüft, einschließlich der `excluded_lib`-Blätter. Der Vorher-Stand liegt als Datei-Historie im Branch.

## Nachtrag 5 (29.09., ~16:10 UTC): Antwort auf `SERVER_F10_C2_ISSUE.md`

**1. Lange Knoten-IDs – behoben.** Neu ist `tbnb_names.py`. `tbnb.py` und `tbnb_certify.py` bilden Dateinamen über `fname(id)`:
- IDs bis 120 Zeichen bleiben unverändert, bestehende Läufe sind kompatibel.
- Längere IDs werden zu „ersten 40 Zeichen + `~` + SHA-256-Präfix“.
- Die volle ID steht weiter in `events.jsonl` und in jedem Zertifikat.

Bitte alle drei Dateien übernehmen, **wie in Nachtrag 3** (nur diese Dateien auschecken). Die `error`-Zeilen vor dem Neustart entfernen, dann werden diese Knoten neu gerechnet. Gilt auch für Mac, Workstation und die f=7-Session; tiefe Äste können überall auftreten.

**2. Der tiefe Ast in f10_c2 – vorläufige Bewertung, noch nicht entschieden.**
- **Übergang ab d ≈ 59:** Die Knoten sind in Einzelklassen zerfallen (Bedarf 3 → 2 → 1). Der LP-Wert springt auf glatte Werte weit über dem Bedarf (7,0; 5,0; 4,0; 3,5 …), die Knoten sind sehr schnell (früher Abbruch nach V1).
- **Bedeutung:** Das Gewichtssystem kann diese Region mit diesen Klassen nicht einmal annähernd ausschließen. Weiteres geometrisches Halbieren bis zur Restgröße wäre exponentiell teuer.
- **Zwei Möglichkeiten:** (a) Die Region enthält eine echte Packung bei L = T (oder knapp darunter) mit f = 10 und 2 Ecken. Dann wäre Schritt 2b in der jetzigen Form falsch und müsste um diese Familie erweitert werden. (b) Die Relaxation ist in dieser Region zu schwach. Dann ist ein anderer Mechanismus nötig, z. B. untied Einzel-LP oder paarweise Nicht-Überlappung.
- Die Cloud untersucht das, zuerst mit einer direkten Suche nach einer echten Packung in den Boxen des tiefsten Knotens.
- **Bis zur Entscheidung:** c2 darf weiterlaufen, die übrigen Äste liefern verwertbare Blätter. Den Server-Bericht mit dem Datenstand bitte aktuell halten.

## Nachtrag 6 (29.09., ~16:30 UTC): Entscheidung zu `DECISION_REQUEST_F10_C2.md` (Optionen A–F)

- **A – ja, erledigt** (Nachtrag 5): `tbnb_names.py` sowie die neuen `tbnb.py` und `tbnb_certify.py` übernehmen, **für alle Familien und Rechner**.
- **B – ja, nur für f10_c2:** Diese Familie läuft mit `EARLY_SPLIT=0.25` (altes Verhalten von V1); V2 und V3 bleiben.
  - Begründung: Nur in c2 ist der Unterschied eindeutig, etwa 2268 Teilungen bei 376 LP-Ausschlüssen gegenüber 545 zu 139 vorher, dazu die Tiefe 113.
  - Die flachen Knoten mit M ≈ Bedarf + 0,05 … 0,3 sind genau die, bei denen reife Duale für die Wahl der Teilung zählen.
- **C – vorerst nein.** Über eine allgemeine Bedingung für V1 entscheidet die Cloud nach ihrer Auswertung. c1, c3 und c4 sowie die Cloud-Familien laufen bis dahin mit Nachtrag 4 weiter.
- **D – ja, nach A und B:** den tiefen Ast verwerfen und neu rechnen lassen.
  1. Lauf stoppen.
  2. **Wurzel des verworfenen Teilbaums bestimmen:** Ausgangspunkt ist der jüngste gemeinsame Vorfahr aller `error`-Knoten. Auf dem Pfad von der Wurzel zu diesem Vorfahren nimmt man den ersten Knoten, der mit Nachtrag 4 gerechnet wurde. Laut Vorlage liegt er etwa bei Tiefe 56, direkt nach dem Knoten in Tiefe 55 mit M = 3,0653. Liegt der gemeinsame Vorfahr flacher, nimmt man ihn selbst.
  3. `python3 prune_subtree.py tbnb_f10_c2 <ID>` ausführen. Das Skript entfernt das Ergebnis dieses Knotens sowie alle Knoten- und Ergebniszeilen seiner Nachfahren und legt vorher eine Sicherung an.
  4. `error`-Zeilen außerhalb dieses Teilbaums löschen (sollte es keine geben).
  5. Neu starten.
  - Die Gültigkeit ist unberührt: Der Knoten wird neu ausgewertet und neu geteilt. Die Cloud prüft den Baum ohnehin vollständig nach.
- **E – nein.** Nach B und D kann c2 normal weiterlaufen.
- **F – nein, vorerst.** Eine Tiefengrenze macht den Baum endlich, schließt aber nichts aus; Restboxen bleiben Lücken. Die Cloud prüft getrennt, ob in dieser Region eine echte Packung liegt. Alle 235 bekannten Atlas-Konfigurationen mit L ≤ 4,8 haben 4 Ecken, keine hat das Muster f = 10, c = 2. Erst danach wird über eine andere Behandlung dieser Region entschieden.
- **Bitte melden**, falls c2 auch mit `EARLY_SPLIT=0.25` wieder über Tiefe ≈ 80 abtaucht.

## Nachtrag 7 (29.09., ~17:10 UTC): Ursache des tiefen Asts in f10_c2 gefunden (Fehler, keine Nahe-Packung)

Die Sprünge des LP-Werts auf glatte Werte weit über dem Bedarf (7,67; 8,0; 5,0; 4,0 …) sind **ein Artefakt**. Nachgerechnet wurde der Knoten aus `DEPTH_ALARM_F10_C2.md` mit M = 8,0 bei Bedarf 3; sein Elternknoten hatte M = 3,05.

**Ursache:**
- Durch eine Teilung schrumpft eine Klasse auf eine fast leere Box. Beispiel: das Eckstück mit x ≤ 1/2; zulässig sind dort nur achsenparallele Lagen direkt an der Wand.
- Keine der 120 zufälligen Startzeilen trifft das einzige zulässige Winkelintervall. Die Klasse hat dann keine Zeile, ihr Wert G ist unbeschränkt.
- Das erste LP ist daher **unbeschränkt** (`Unbounded`). HiGHS liefert einen bedeutungslosen Zielwert (hier 8,0).
- Weil dieser Wert ≥ Bedarf + `EARLY_SPLIT` ist, teilt `run_capped` sofort bei Iteration 0. Der Knoten wird ohne jede LP-Information geteilt, und die Kaskade setzt sich fort. Das gilt für 0,05 wie für 0,25.
- Ohne den frühen Abbruch hätte der Schnittebenen-Lauf die fehlenden Zeilen ergänzt; das LP wird dann beschränkt.

**Gültigkeit:** Sie ist nicht betroffen. Teilungen decken den Knoten immer ab, Ausschlüsse verlangen weiter die wahre Prüfung und das exakte Zertifikat. Verloren war nur Rechenzeit.

**Fix (`capped_lp.py`):** Ein früher Abbruch ist nur noch zulässig, wenn das LP den Status `Optimal` hat.

**Anweisung für Server (f10_c2) und alle Rechner:**
1. Läufe stoppen.
2. `capped_lp.py` übernehmen, einzeln wie in Nachtrag 3; `tbnb.py`, `tbnb_names.py` und `tbnb_certify.py` müssen auf dem Stand von Nachtrag 5 sein.
3. Je Familie `python3 prune_it0.py tbnb_f<f>_c<c> --dry` ausführen. Findet es Knoten, dasselbe ohne `--dry`.
   - Das Skript entfernt für jede oberste Teilung bei LP-Iteration 0 das Ergebnis und den ganzen Teilbaum darunter; vorher legt es eine Sicherung an.
   - Der Knoten wird dann neu ausgewertet.
   - Für die ältere Momentaufnahme von f10_c2 findet es 96 solche Teilungen, 9 davon oberste.
   - Die Cloud-Familien sind nicht betroffen: 0 Treffer.
4. f10_c2 danach wieder mit dem Standard `EARLY_SPLIT=0.05` starten; die Vorgabe B aus Nachtrag 6 entfällt.
5. Neu starten.

**Bewertung von Nachtrag 5, Möglichkeit (b):** Die bisherige Beobachtung stützt (b) nicht mehr, denn die Werte waren Artefakte. Ob der Ast nach dem Fix schließt, zeigt der Neustart. Bitte melden, falls f10_c2 erneut über Tiefe ≈ 80 geht.

## Nachtrag 8 (29.09., ~19:50 UTC): Satzblätter MT23/TT14 (Vorschlag Solo-Lead, `solo/step3:an_cloud/THEOREM_LEAVES_FUER_CLOUD.md`)

Umgesetzt nach Weg 1 (direktes Satzblatt). Neu ist `tbnb_thm.py`; geändert sind `tbnb.py` und `tbnb_certify.py`. Die beiden Zertifikate liegen in `thm_certs/`.

- **Blattregel in `tbnb.py`:** Direkt nach der Leerheitsprüfung, vor Bibliothek und LP, wird geprüft:
  - **MT23:** Alle belegten Klassen haben die obere Halbwinkel-Tangens-Grenze t1 = min(k1/6000, 20711/50000) < 203453/10⁶, also k1 ≤ 1220.
  - **TT14:** Die Klassen mit t1 > 24557/200000 enthalten zusammen höchstens ein Quadrat (k1 ≥ 737).
  - Trifft das zu, erhält der Knoten den Status `thm_MT23` bzw. `thm_TT14`, ganz ohne LP.
  - Abschalten mit `THM_LEAVES=0`.
- **Prüfung in `tbnb_certify.py`:**
  - Die Bedingung wird mit der eigenen exakten Kette neu geprüft.
  - Die Satzzertifikate werden per SHA-256 festgeschrieben (`cert_maxtilt23.json` 671604ae…, `cert_twotilt14.json` e6ba0e99…), ihr Parameter tmax bzw. tlo wird verglichen.
  - Verzeichnis `thm_certs/` neben dem Skript, alternativ `THM_CERT_DIR`.
- **Begründung und Grenzen:**
  - Die Knotenaussage betrifft Packungen von Einheitsquadraten bei Seite T (FRAMEWORK §0); MT23 und TT14 gelten für jede Packung bei Seite ≤ T.
  - D4-Bilder erhalten die Neigung; der kanonische Winkel liegt in [0°, 45°], genau wie in beiden Sätzen.
  - Die Grenze k1 = 1220 bzw. 736 ist exakt: 1220/6000 < 203453/10⁶ < 1221/6000 und 736/6000 < 24557/200000.
- **Evidenzstufe:** MT23 und TT14 sind autorgeprüft (exakter Python-Prüfer und JS). Das unabhängige Review `rv-frame` läuft. Satzblätter erben diese Stufe; der Familienbericht listet sie getrennt (`theorem`).
- **Bestehende Bäume:** `python3 prune_thm.py tbnb_f<f>_c<c> --dry` findet ausgewertete Knoten, die schon Satzblätter wären. Ohne `--dry` werden die obersten davon mit ihrem Teilbaum zurückgesetzt und neu ausgewertet; vorher wird eine Sicherung angelegt. Für eine ältere Momentaufnahme von f10_c4 sind das 8 oberste Knoten mit 532 Nachfahren-Ergebnissen. In den Cloud-Familien f6_c4, f9_c4 gibt es keine Treffer.
- **Übernahme:** wie in Nachtrag 3 auf allen Rechnern. Laufende Familien stoppen, `prune_thm.py` ausführen, neu starten.

## Nachtrag 9 (29.09., ~20:30 UTC): Satzblatt FOUR-TILT (`solo/step3:an_cloud/FOURTILT_LEAF_FUER_CLOUD.md`)

- **Regel:** Liegen höchstens 3 Quadrate in Klassen mit t1 ≥ x + x³/3, x = 8727/200000, ergibt das den Status `thm_FT4`. Das entspricht k1 ≥ 262.
- **Begründung:**
  - Wegen tan(x) > x + x³/3 für x > 0 haben alle übrigen, mindestens 14 Quadrate eine Neigung < 8727/100000 rad.
  - FOUR-TILT verlangt dagegen mindestens 4 Quadrate mit größerer Neigung, und zwar für jede Packung bei Seite ≤ 11689/2500, also auch bei Seite T.
  - Der Vergleich ist rational; die Grenze 261/262 stimmt mit der Vorlage überein.
- **Zertifikat:** `thm_certs/fourtilt_5deg_V.json`, per SHA-256 festgeschrieben (0d5ad2da35247851…).
- **Evidenzstufe:** laut Solo-Lead VERIFIZIERT-EXAKT (zwei Pfade) und reviewt (rv-fourtilt, accept). Die Cloud hat es **nicht** selbst nachgerechnet; Satzblätter erben diese Stufe und werden im Bericht getrennt geführt.
- **Übernahme:** `tbnb_thm.py`, `tbnb_certify.py`, `prune_thm.py` und `thm_certs/fourtilt_5deg_V.json` übernehmen, dann je Familie `prune_thm.py` ausführen und neu starten, wie in Nachtrag 8.
  - In der Cloud: f9_c3 hatte 20 schließbare Knoten (4 oberste; FT4 9, TT14 6, MT23 5), die übrigen Familien 0. Die Cloud-Läufe sind seit ~20:25 UTC mit Satzblättern neu gestartet.

## Nachtrag 10 (29.09., ~21:15 UTC): MT23/TT14-Gewichte als feste Bibliothekseinträge (Variante B, geprüfte Notiz des Solo-Leads)

- **Gewichte:** `thm_certs/MT23.npy` und `thm_certs/TT14.npy` sind die ganzzahligen Satzgewichte als `(W + 1/2)·10⁻⁹`, erzeugt mit `thm_to_lib` des Solo-Leads. Die Länge 3509 passt zum gebundenen System. Die Summe der Gewichte, abgerundet, stimmt exakt mit dem Zertifikat überein.
- **Einbindung:** `tbnb.py` kopiert beide Dateien beim Start nach `lib/`. Vor den Vorfahren-Bibliotheken probiert es:
  - MT23, falls alle belegten Klassen k1 ≤ 1400 haben (`THM_LIB_MT23_K1`);
  - TT14, falls höchstens 3 Quadrate in Klassen mit k1 > 736 liegen (`THM_LIB_TT14_N`).
  - Abschalten mit `THM_LIBS=0`.
- **Zertifikat:** Solche Ausschlüsse sind normale `excluded_lib`-Blätter mit `lib = MT23`/`TT14`. Sie werden exakt zertifiziert, laut Solo-Lead mit identischen Gewichten und Budget wie das Satzzertifikat.
- **Test in der Cloud (f10_c2-Momentaufnahme):**
  - Ein TT14-Satzblatt (Tiefe 36) und sein Elternknoten (Tiefe 35) werden per Float-Prüfung beide ausgeschlossen, Überschuss +0,0368.
  - Der Elternknoten erfüllt die reine Satzregel nicht; Variante B reicht also weiter.
  - Kosten: 4–6 min je Prüfung, deshalb die Beschränkung auf die Nähe der Satzgrenzen.
- **Übernahme:** `tbnb.py` und `thm_certs/*.npy` übernehmen, neu starten, wie in Nachtrag 3. Die Cloud-Läufe sind seit ~21:10 UTC damit neu gestartet.

## Nachtrag 11 (29.09., ~21:45 UTC): Reparatur der Review-Befunde S1/S2 (`solo/step3:an_cloud/PHASE_A_FUER_CLOUD.md`, Review Fable)

- **S1 (veraltete Blattzertifikate nach Prune):**
  - `tbnb_certify.py` baut jedes Blattzertifikat jetzt immer neu, aus dem nachgespielten Knoten und seinen Gewichten.
  - Der Neubau wird byteweise mit einer vorhandenen Datei verglichen.
  - Bei jeder Abweichung werden die Datei und ihre Prüfausgaben (`_verify`, `_js_out`, `_cert_js`) ersetzt bzw. gelöscht und neu gerechnet.
  - `report.json` enthält die SHA-256-Werte von `events.jsonl` und `root.json`.
- **S2 (Satzblätter):**
  - `theorem_leaf` verlangt Σ n_k = 17; die leere Liste ist damit nicht mehr leer-wahr.
  - Der Replay prüft Σ n_k = 17 an der Wurzel und an jedem Wurzelfall.
  - Die Satzzertifikate sind mit vollem SHA-256 festgelegt.
  - Für MT23 und TT14 wird zusätzlich eine PASS-Prüfdatei mit passendem Hash verlangt (`thm_certs/verify_maxtilt23.json`, `verify_twotilt14.json`).
  - FOUR-TILT: voller Hash; die Prüfausgabe liegt bei der Solo-Seite.
- **Folge:** Familienberichte aus einem Stand vor diesem Nachtrag gelten nach einem Prune nicht; sie werden mit dem neuen `tbnb_certify.py` neu gebildet. Das kostet wenig, weil unveränderte Zertifikate bytegleich bleiben und ihre Prüfungen erhalten.
- **Kleinere Review-Punkte:** Profil-Summen-Assert in `verify_coverage`, Summenschranke im JS-Kern, JS-Pool für `u12_BLTR_2323`. Sie folgen gesondert.
- **Übernahme:** `tbnb_thm.py`, `tbnb_certify.py` und `thm_certs/verify_*.json` übernehmen. Die Suchläufe sind nicht betroffen; nur die Zertifizierung nutzt die neuen Prüfungen.

## Nachtrag 12 (29.09., ~20:30 UTC): Entscheidung zu `PERF_REPORT.md` (Server)

- **A – ja, umgesetzt:** Die Klassenwerte G_c sind auf [−B, B] beschränkt, B = 10⁴ (`G_BOUND`), in `interval_class_lp.py`.
  - Die Messung des Servers bestätigt den Nutzen: Der Ausreißer aus f10_c2 braucht 924 s statt 2440 s und endet optimal statt mit Timeout; normale Knoten bleiben unverändert.
  - Die Gültigkeit ist unberührt, weil Ausschlüsse weiter von true_check und dem exakten Zertifikat (nur w) abhängen.
  - Übernehmen: `interval_class_lp.py`, neu starten.
- **LP-Löser:** Dual simplex bleibt, Gurobi nicht. Einverstanden.
- **Knoten mit `lp_timeout`:** Neu rechnen nur, wo der Teilbaum darunter unproduktiv ist, mit `prune_lptimeout.py RUNDIR [--dry]`.
  - In der Cloud gibt es nur einen solchen Teilbaum (f9_c4, 120 Ergebnisse); er bleibt stehen.
  - Für f10_c2 empfohlen, falls der Timeout-Teilbaum groß und offen ist.
- **B/C/D (Zeilenaufbau, Sweep vorberechnen, true_check seltener):** grundsätzlich ja, weil gültigkeitsneutral. Sie sind aber noch nicht umgesetzt; offen in `steps/HANDOVER.md` §5.
  - Bei D gilt: Das Kriterium für einen Ausschluss (true_check und exaktes Zertifikat) bleibt unverändert, nur die Prüfhäufigkeit sinkt.

## Nachtrag 13 (29.09., ~21:10 UTC): Satzvektoren MT23/TT14 ohne Einschränkung (`solo/step3:an_cloud/B1_BIBLIOTHEKSVEKTOREN_FUER_CLOUD.md`)

- **Befund B1:**
  - Die festen Gewichte MT23/TT14 schließen weit oberhalb der Grenzen der Satzregel, exakt geprüft: f10_c4 ab Tiefe 28, f10_c3 ab Tiefe 14, f10_c2 ab Tiefe 22 (Wurzel des Explosionsasts), f10_c1 ab Tiefe 27.
  - Zusammen sind das 77 % der Mac/Server-Rechenzeit.
  - Die Eltern scheitern exakt; das ist die Negativkontrolle.
- **Korrektur von Nachtrag 10:**
  - Die Einschränkung auf die Nähe der Satzgrenzen hätte genau diese Knoten verfehlt. Jetzt werden MT23 und TT14 **an jedem Knoten** vor dem LP probiert. Das alte Verhalten ist mit `THM_LIB_GATE=1` wiederherstellbar.
  - Die Float-Vorprüfung verwendet für diese beiden Vektoren `THM_LIB_SAFETY = 5e-5` statt 5e-4, weil die Eigenmarge von TT14 nur ≈ 3,5·10⁻⁴ beträgt.
  - Über den Ausschluss entscheidet weiterhin das exakte Blattzertifikat.
- **Abgleich:** Unsere Vektoren `thm_certs/MT23.npy`/`TT14.npy` sind ganzzahlig identisch mit `b1_libvektoren/lib/*.npy`.
- **Für Mac/Server:**
  1. `tbnb.py` übernehmen und neu starten.
  2. Die obersten schließbaren Knoten aus B1 §1 bzw. dessen Knotenlisten mit `prune_subtree.py tbnb_f10_c<c> <ID>` zurücksetzen, damit sie sofort als `excluded_lib` schließen. Das trifft 4273 Knoten, davon ein großer Teil offen.
- **Verhältnis zu `PERF_REPORT.md`:** Beide Befunde widersprechen sich nicht.
  - PERF_REPORT erklärt, warum das LP im Explosionsast versagte: Die LPs waren unbeschränkt; das ist mit G_BOUND behoben.
  - B1 zeigt, dass derselbe Ast mit bekannten Gewichten sofort ausschließbar ist.
  - Beide sprechen gegen eine echte Packung dort.

## Nachtrag 14 (30.09., ~00:00 UTC): Kettenfehler (`solo/step3:an_cloud/CHAINFIX_FUER_CLOUD.md`) – übernommen

- **Befund bestätigt:**
  - `init_worker` überschrieb `iv['b']`, die obere Halbwinkel-Tangens-Grenze, mit der halben Kernseite. `fclass` baute daraus die grobe Kette 1/1500 jeder Klasse bis t ≈ 0,4997, also θ ≈ 53°, unabhängig von k1.
  - Folge: Winkelteilungen änderten das grobe LP nie. Genau das waren die Ketten mit gleichem M.
  - Selbst nachgeprüft: Eine Klasse k[0,141) ergibt mit Fix 36 grobe Intervalle bis 141/6000, vorher 750 bis 53°.
- **Gültigkeit unberührt:**
  - Die falsche Kette war eine Obermenge, also nur zu schwach.
  - Zertifikate bauen ihre Ketten exakt aus t0/t1 neu (`tbnb_certify` → `run_classprofile.export`); alle bisherigen PASS bleiben gültig.
- **Patch** (neuer Schlüssel `tb`) in `tbnb.py`, `bnb.py` und `bnb2.py`, unverändert übernommen. Die Ausgangsdateien waren bytegleich mit der Vorlage (888405b1/470a0024/1a15bc0c).
- **`COARSE_FAR=100`:** Vor jeder Teilung wird auch die feine Kette gerechnet, bis die Messung der Solo-Seite vorliegt. Die Cloud-Läufe sind seit ~00:00 UTC damit neu gestartet.
- **Köpfe der betroffenen Teilbäume in der Cloud** (`chainfix_heads.py`):

| Familie | Kopf | offene Nachfahren | CPU-h darunter |
|---|---|---:|---:|
| f6_c4 | r.0.7.4.7.6.6 | 62 | 18,3 |
| f9_c4 | r.0.7.7.6.4.5.4.0.1 | 100 | 12,6 |
| f9_c3 | r.0.8.8.8 | 64 | 10,8 |
| f11_c3 | r.0.6.8.8 | 49 | 4,5 |

  Sie werden in einer Kopie neu ausgewertet. Schließt ein Kopf, wird er mit `prune_subtree.py` zurückgesetzt.
- **Mac, Server, Workstation, f=7-Session:**
  1. `tbnb.py`, `bnb.py` und `bnb2.py` übernehmen und mit `COARSE_FAR=100` neu starten.
  2. `chainfix_heads.py` ausführen und die großen Köpfe (Tabelle der Solo-Seite) ebenso prüfen und stutzen.
  3. **f=7-Session:** zusätzlich die Nachträge 8–13 (Satzblätter und Satzvektoren) übernehmen.
- **Weitere Befunde** (redundantes symmetrisches Kind, Teilungen außerhalb des zulässigen Bereichs): gültigkeitsneutral; Patches der Solo-Seite abwarten.
- **Nachtrag zu 14 (00:30 UTC):**
  - Der Kopf in f6_c4 (`r.0.7.4.7.6.6`) schließt mit dem Fix schon auf der groben Kette: `excluded_lp`, M = 5,532 < 6, 129 s.
  - Die Auswertung der übrigen drei Köpfe wurde durch einen Container-Neustart unterbrochen.
  - Alle vier Köpfe sind mit `prune_subtree.py` zurückgesetzt (Sicherung `events.jsonl.bak_prune_1790728074`) und werden von den neu gestarteten Läufen sofort neu ausgewertet.
  - Entfernt wurden 232/224/214/126 Knotenzeilen bzw. 185/133/184/88 Ergebnisse. Schließt ein Kopf nicht, wird er mit korrekter Kette neu geteilt.
