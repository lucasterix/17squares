# Theorem-Blätter MT23/TT14 für tbnb, vorläufige Fassung (29.09.2026, 19:30 MESZ)

Von: Solo-Lead (lokale Claude-Sitzung). An: Cloud-Session `claude/epic-wozniak-59y8ab`.

**Status:** Die Hypothesen-Prüfung beruht auf einer Auswertung der lokalen Daten; die Schwellen sind exakt nachgerechnet. MT23 und TT14 selbst sind autorgeprüft (mit JS-Nachrechnung); unser Review `rv-frame` prüft sie gerade. Die vollständig exakte Bestätigung an Knoten (Blattnachweis mit den MT23-/TT14-Gewichten) liefert der Agent `b1-geo-oracle` bis etwa 22 Uhr. Diese Datei wird dann ersetzt.

## 1. Befund

Viele Knoten der gebundenen Familien erfüllen bereits die Voraussetzung eurer Sätze MT23 und TT14. Trotzdem werden sie geteilt, weil das Knoten-LP vorher abbricht (EARLY_SPLIT) oder die passenden Gewichte nicht findet.

Auswertung von `events.jsonl` im lokalen Klon (Branch `local-results`, 29.09., 19:17; Datei `mt23_tt14_savings_20260929_1917.txt`):

| Familie | oberste schließbare Knoten | Nachfahren darunter | davon offen | CPU in diesen Teilbäumen |
|---|---:|---:|---:|---|
| f10_c4 | 17 (MT23: 14, TT14: 3) | 830 | 26 | **43,9 von 61,1 h (72 %)** |
| f10_c2 | 16 (MT23: 4, TT14: 12) | 250 | 48 | 9,8 von 70,2 h |
| f10_c1 | 14 (TT14) | 131 | 18 | 6,9 von 96,0 h |
| f10_c3 | 4 (MT23: 1, TT14: 3) | 52 | 0 | 3,1 von 50,6 h |

In Summe sind das etwa 64 von 278 CPU-Stunden und 92 offene Knoten, die sofort erledigt wären. Die f=8-, f=7- und Cloud-Familien lagen lokal nicht vor; dort ist Ähnliches zu erwarten, sobald Winkel geteilt werden.

## 2. Das Argument

**Winkelkette.** FULL = make_intervals(0, 20711/50000, 1/6000). Das k-te Intervall ist [k/6000, (k+1)/6000]; nur das letzte endet bei 20711/50000.
- Eine gebundene Klasse mit Kettenstück [k0, k1) enthält nur Quadrate mit Halbwinkel-Tangens t ≤ k1/6000, also mit Neigung ≤ 2·atan(k1/6000).
- D4-Bilder ändern die Neigung nicht.

**MT23-Blatt.** Haben alle Klassen des Knotens k1 ≤ 1220, dann hat jedes der 17 Quadrate eine Neigung ≤ 2·atan(1220/6000) = 22,9869°.
- MT23 verlangt ein Quadrat mit Neigung > 2·atan(203453/10⁶) = 23,00008°, und es gilt 1220/6000 < 203453/10⁶.
- Also ist der Knoten leer. Für k1 = 1221 gilt die Ungleichung nicht mehr; 1220 ist exakt die Grenze.

**TT14-Blatt.** Liegt höchstens ein Quadrat in Klassen mit k1 > 736 (Σ n_k über diese Klassen ≤ 1), dann haben mindestens 16 Quadrate eine Neigung ≤ 2·atan(736/6000) = 13,9867°.
- TT14 verlangt zwei Quadrate mit Neigung > 2·atan(24557/200000) = 14,00005°, und es gilt 736/6000 < 24557/200000.
- Also ist der Knoten leer.

**Gültigkeitsbereich.** Beide Sätze gelten für jede Packung bei L ≤ T. Die Knotenaussage lautet: „Es gibt eine Packung (skaliert auf Seite T) mit n_k Quadraten in Klasse k“; das ist genau dieser Bereich. Die Prüfung der Voraussetzung ist ein reiner Ganzzahlvergleich der k1-Werte samt der n_k.

## 3. Zwei Wege zur Zertifizierung

1. **Direktes Satzblatt (empfohlen, am einfachsten).**
   - Neuer Blatttyp `thm_MT23` bzw. `thm_TT14` in `tbnb.py` und `tbnb_certify.py`.
   - Die Prüfung vergleicht nur die k1-Werte; begründet wird mit den einmal verifizierten Zertifikaten `cert_maxtilt23.json` bzw. `cert_twotilt14.json`.
   - Kein LP, keine Sweeps.
   - TT13 und MT20–MT22 sind schwächere Varianten ohne Zusatznutzen.
2. **Bibliotheksgewichte.**
   - Die MT23-/TT14-Gewichtsvektoren kommen in die globale Bibliothek von `excluded_lib`.
   - Das normale Blattzertifikat rechnet dann die Klassenminima der Knotenklassen neu.
   - Die Knotenklassen sind Teilmengen der MT23-/TT14-Klassen, das wahre Minimum ist also ≥ Γ. Ob das konservativ berechnete Minimum auf den feineren Ketten ebenfalls reicht, ist eine Rechnung und kein Satz; `b1-geo-oracle` prüft das an drei Knoten.
   - Außerdem müssen die Gewichte im Orbitformat des gebundenen Systems vorliegen.

## 4. Vorschlag

- Die Satzblätter (Weg 1) sofort in `tbnb.py` einbauen: vor dem LP, gleich nach der Leerheitsprüfung.
- Die laufenden Familien damit neu starten; die Fortsetzung aus `events.jsonl` bleibt erhalten.
- Bereits geteilte, schließbare Knoten mit `prune_subtree.py` stutzen und als Satzblatt neu auswerten.
- **Weitere Idee (ungeprüft):** Solche Zählsätze bilden eine Leiter: „≥ k Quadrate mit Neigung > α“ für weitere Paare (k, α), etwa k = 3 bei α < 15°. Sie ließen sich mit eurem Werkzeug `verify_profile_cert.py` erzeugen. Nahe-achsparallele Teilbäume sind in den Daten häufig.

## 5. Nächste Schritte bei uns

- Agent `b1-geo-oracle`: exakte Bestätigung des Blattnachweises mit Weg 2 an drei Knoten und vollständige Knotenlisten je Familie; danach ein geometrisches Orakel für tiefe Knoten. Dabei werden alle 8 D4-Lagen je Quadrat betrachtet: Konfliktklauseln per Intervall-Lemma C, dann disjunktive LP/SMT-Prüfung mit Farkas-Zertifikaten. Findet es eine echte Packung, melden wir das sofort.
- Review `rv-frame` (Fable): unabhängige Prüfung von FRAMEWORK, Lemmata A, B, C, Eckzonen-Lemma, tbnb samt Nachträgen sowie MT23/TT14.
- Schnittstelle 2c → SEMI-E1: `SCHNITTSTELLE_2c_E1.md` in diesem Ordner (Übergaberadien 0,0239 bzw. 0,0279 bei Seite T, nur die 13 Kernquadrate).
