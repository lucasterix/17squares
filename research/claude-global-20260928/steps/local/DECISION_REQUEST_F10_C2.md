# Entscheidungsvorlage: Tiefen-Explosion und `File name too long` in tbnb_f10_c2 (Hetzner)

Stand 29.09.2026 16:04 UTC. Code überall: `tbnb.py` aus Nachtrag 4 (Commit 338cc04a), seit 14:22 UTC (Server) bzw. 14:11 UTC (Mac).
Daten im Branch `local-results`: `tbnb_f10_c{1,2}/{root.json,events.jsonl,lib/}`, `log_tbnb_f10_c{1,2}.txt`; Auswertung mit `famstat.py DIR CUT`.

## Kurzfassung
- Nur **f=10 c=2** ist betroffen. Ein einzelner Ast taucht seit Nachtrag 4 von Tiefe 51 auf **Tiefe 113** ab.
- Ab Tiefe 112 überschreitet die Knoten-ID als Dateiname 255 Byte → **722 `error`-Ergebnisse** (`OSError(36, 'File name too long')`, secs=0). Das sind Lücken im Baum.
- f=10 c=1 (Server), c=3 und c=4 (Mac) laufen mit demselben Code unauffällig (max. Tiefe 69 / 36 / 71, keine Fehler).
- Vermutete Ursache: **V1 (früher Abbruch, `EARLY_SPLIT=0.05`)** teilt in diesem Ast nach sehr kurzer LP-Rechnung mit unausgereiften Dualen → wenig informative Teilungen → Kaskade.

## Fakten

### Vergleich alter Code (bis 14:22 UTC) vs. Nachtrag 4, je Familie

| Familie | Code | fertig | split | excl_lp | excl_lib | empty | error | Ø split | max. Tiefe |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| f10 c2 (Server) | alt | 784 | 545 | 139 | 18 | 81 | 0 | 285 s | 51 |
| | **neu** | 4452 | 2268 | 376 | 514 | 572 | **722** | 41 s | **113** |
| f10 c1 (Server) | alt | 924 | 603 | 197 | 13 | 110 | 0 | 303 s | 61 |
| | neu | 249 | 99 | 91 | 33 | 26 | 0 | 109 s | 69 |
| f10 c4 (Mac) | alt | 949 | 372 | 357 | 163 | 56 | 0 | 302 s | 73 |
| | neu | 154 | 48 | 48 | 58 | 0 | 0 | 95 s | 71 |
| f10 c3 (Mac) | alt | 618 | 209 | 384 | 24 | 0 | 0 | 253 s | 33 |
| | neu | 104 | 35 | 44 | 10 | 15 | 0 | 116 s | 36 |

c2: Knoten gesamt 7021, offen 1785 (nach Tiefenband 0–19: 803, 20–39: 484, 40–59: 201, 60–79: 51, 80–99: 110, 100–119: 136).
Der Großteil der offenen Arbeit liegt also weiter in den flachen Ebenen; der tiefe Ast erzeugt vor allem viele billige Knoten.

### Der tiefe Ast (Pfad `r.3.5.2.7.5.7.7.6.6.5.5.5.5.5.5.5.4.4.4.4.2.2.2.2.1.1.1…`)

| Tiefe | Status | M | need | Teilung | secs |
|---:|---|---:|---:|---|---:|
| 1 | split | 7.3358 | 7 | [0,'a','3/2'] | 19 |
| 13 | split | 6.2550 | 6 | [5,'t',552] | 54 |
| 31 | split | 6.2659 | 6 | [8,'t',107] | 69 |
| 43 | split | 3.2751 | 3 | [0,'t',621] | 77 |
| 55 | split | 3.0653 | 3 | [9,'y','611/512'] | 60 |
| **61** | split | **5.0000** | 3 | [3,'y','205/512'] | **12** |
| 73 | split | 2.5000 | 2 | [11,'t',583] | 12 |
| 85 | split | 4.0000 | 2 | [4,'y','615/1024'] | 13 |
| 97 | split | 4.0000 | 2 | [13,'x','97/64'] | 10 |
| 109 | split | 4.0000 | 1 | [0,'x','191/128'] | 10 |

- Bis Tiefe ≈ 55 (größtenteils alter Code) liegt M knapp über need (≈ +0,07 … +0,3), Knotendauer 50–80 s.
- Ab Tiefe ≈ 60 (neuer Code): runde M-Werte weit über need (5,0 bei 3; 4,0 bei 2; 4,0 bei 1), Knotendauer 8–15 s.
  Das passt zu einem LP, das nach wenigen Iterationen mit M ≥ need + 0,05 abbricht (V1). Die Teilung wird dann aus
  unausgereiften Dualen gewählt; viele Geschwister werden an identischer Stelle geteilt (z. B. [9,'x','3/8'] und
  [0,'x','559/256'] mehrfach in Tiefe 96–98).
- Beim tiefsten Knoten (d = 113) sind alle 17 Klassen mit n = 1 belegt; Kästen in der Größenordnung 1/10 … 1/5,
  Winkelketten 29–99 Intervalle. `res_pos = 0.05`, `res_deg = 2.0` – die Residual-Grenze greift hier offenbar noch nicht.

### `File name too long`
- Knoten-IDs der Fehlerknoten: 225–227 Zeichen, Tiefe 112–113. Die Dateinamen `rows/<id>.log|.pkl`, `lib/<id>.npy` plus
  Kinder-IDs überschreiten NAME_MAX = 255 Byte (Linux wie macOS).
- Unabhängig von V1 ein Fehler: jede Familie, die tiefer als ≈ 110 geht, erzeugt Lücken.

## Optionen

| | Maßnahme | Wirkung | Aufwand |
|---|---|---|---|
| **A** | Dateinamen kürzen (z. B. `sha1(id)[:16]` + Index-Datei), kompatibel in `tbnb.py` und `tbnb_certify.py` | beseitigt die Fehlerursache für alle Familien | Code (Cloud) |
| **B** | V1 für c2 zurücknehmen: `EARLY_SPLIT=0.25` (nur Umgebungsvariable, V2/V3 bleiben) | alte Teilungsqualität, Beschleunigung durch V2/V3 bleibt teilweise | sofort, lokal |
| **C** | V1 an Bedingungen knüpfen (z. B. nur wenn parent_M − need klein oder nach ≥ k LP-Iterationen) | Nutzen von V1 bleibt, Kaskade vermieden | Code (Cloud) |
| **D** | Teilbaum ab dem Ast-Knoten in Tiefe ≈ 56 verwerfen (Knoten-/Ergebniszeilen der Nachfahren aus `events.jsonl` entfernen) und neu rechnen lassen | räumt 700+ Fehler und die Kaskade auf | lokal, per Skript, nach A/B/C |
| **E** | c2 pausieren, Server-Worker an c1 geben | kein weiterer Aufwand in c2 bis zur Entscheidung | sofort |
| **F** | tiefe Knoten (z. B. d > 90) als `residual` markieren und in die Aufteilungsbehandlung der Cloud geben | begrenzt Tiefe hart | Code (Cloud) |

**Vorschlag lokal:** A ist in jedem Fall nötig. Bis dahin **B für c2 sofort** (reine Umgebungsvariable) und nach dem Fix **D**,
damit die 722 Fehlerknoten mit sauberen Teilungen neu gerechnet werden. c1, c3, c4 unverändert weiter mit Nachtrag 4.

Benötigte Antwort: Welche Optionen (A–F), und für welche Familien? Bei D: ab welchem Knoten verwerfen?
