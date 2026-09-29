# Schnittstelle Schritt 2c → SEMI-E1: verbindliches Übergabekriterium (Entwurf, 29.09.2026)

Stand: Entwurf des Solo-Leads. Die Herleitung ist BEWIESEN (elementar), die Zahlen sind exakt bzw. auf 10⁻⁶ gerundet. Ein unabhängiges Review steht aus.

## 1. Was SEMI-E1 misst

Quellen: LOCAL-E1, Def. 4.1 (`S3/s3-tex/local_e1_v2.tex`); SEMI-E1, Theoreme C und x (`S1/s13-semi/tex/semi_e1.tex`).

- δ(P) = min über g ∈ D4 (wirkt auf [0,L]²) und injektive Beschriftungen π des Supremums über die **13 Kernquadrate** C = {0,1,3,5,6,7,8,10,11,12,14,15,16}. Gemessen werden Zentrumsabweichung (Sup-Norm, Längeneinheiten) und Winkelabweichung (mod π/2, Radiant).
- **Verankert:** Die Ecke (0,0) ist fest, der Container wird nie umskaliert.
- **Quadrate 2, 4, 9 und 13 gehen nicht ein.** Das sind Rattler, Slider und das gleitende Eckquadrat 2.
- **Theorem C(i):** Jede Packung in [0,U]² mit δ ≤ 3/100 liegt in der Gleichheitsfamilie Fam.
- **Theorem x(i):** dasselbe bis δ ≤ 17/500 = 0,034; reviewt (rv-semi-e1).

## 2. Verschiebungslemma: Das Maß ist zentriert, nicht verankert

- **Befund** (40 Stellen, aus den exakten E1-Daten `phase1/shared/e1_exact.json`): Die Kernquadrate von E1 berühren alle vier Wände.
  - x = 1/2: Quadrate 1, 6, 15;
  - x = U − 1/2 bzw. rechter Rand: Quadrate 5, 11, 14, 16;
  - y = 1/2: Quadrate 11, 12;
  - y = U − 1/2: Quadrate 1, 10, 14.
  - Jedes Element von Fam berührt daher alle vier Wände von [0,U]².
- **Lemma.** Sei P eine Packung in [0,L]² mit L < U und t ∈ [0, U−L]². Dann ist P + t eine Packung in [0,U]², liegt aber nicht in Fam. Denn P + t liegt in [t, t+L]², und wegen L < U verfehlt es mindestens eine der gegenüberliegenden Wände.
- **Folge.** Gibt es t ∈ [0, U−L]², g und π mit δ_{g,π}(P + t) ≤ r (D4 wirkt auf [0,U]², r ∈ {3/100, 17/500}), dann existiert P nicht. Grund: Theorem C(i) bzw. x(i) erzwingt g(P+t) ∈ Fam, was dem Lemma widerspricht.
- Wir wählen t = ((U−L)/2, (U−L)/2), also die Platzierung in der Mitte.

## 3. Übertrag von P_T auf P

**Skalierung der Cloud-Session:** c^T = (T/L)·c, gestreckt um den Ursprung (FRAMEWORK §0). Das ist gleichwertig zur Streckung um die Mitte mit anschließender Platzierung in [0,T]².

**Abweichung.** Für ein Kernquadrat mit Koordinate x^T in P_T und E1-Koordinate a gilt

    e(L) = x^T·L/T + (U−L)/2 − a.

- e ist linear in L; die Extrema liegen bei L = L_min und L = U. Für L ∈ [U, T] ist nichts zu zeigen.
- Das Rahmenelement g kommutiert mit der mittigen Platzierung: x^T ↦ T − x^T ist gleichwertig zu x ↦ U − x.
- Winkel ändern sich weder durch Skalierung noch durch Verschiebung. Die Winkelbedingung gilt also direkt mit r.

**Gleichmäßige Schranke:**

    |e| ≤ δ_pos(P_T) + (1 − L_min/T)·(T/2 − 1/2) + ε.

- Mit L_min = 466001/100000 (Kleddamag, exakt nachgerechnet von Cloud und Astra) ist (1 − L_min/T)·1,837765 = 0,0061003.
- Ohne das Verschiebungslemma, also rein verankert, wäre der Term (1 − L_min/T)·(T − 1/2) = 0,01386.

**Zulässige Radien in P_T:**

| Satz | Radius r | Position (gleichmäßig) | Winkel |
|---|---|---|---|
| Theorem C | 3/100 | δ_pos(P_T) ≤ 0,02389 | ±0,03 rad = ±1,7189° |
| Theorem x | 17/500 | δ_pos(P_T) ≤ 0,02789 | ±0,034 rad = ±1,9481° |

Der Wert der Cloud-Session, 0,0222, ist mit diesem Lemma korrekt, aber konservativ. Ohne das Lemma wäre er nicht gedeckt, weil SEMI-E1 verankert misst.

## 4. Verbindliches Kriterium für 2c (Vorschlag)

**Übergabe einer Restbox an SEMI-E1**, exakt rational geprüft:
- Es gibt eine injektive Zuordnung der 13 Kernquadrate (nur diese!) zu Klassen mit n = 1.
- Es gibt ein Rahmenelement g, so dass für jedes Kernquadrat i gilt:
  - **Winkel:** Das Winkelintervall nach g, Repräsentant nächst θ_i^E1, liegt in θ_i^E1 ± r.
  - **Position:** Für beide Endpunkte L ∈ {L_min, U} und alle Boxecken gilt |x^T·L/T + (U−L)/2 − a_i| ≤ r, ebenso für y.

**Konsequenzen für den B&B:**
- **Quadrate 2, 4, 9 und 13 nicht lokalisieren.** In E1s Familie bewegen sie sich stetig; der LP-Wert bleibt dort beim Bedarf. Wer auf ihnen teilt, terminiert nie.
- **Auflösung:** Eine Positionsbox kann nur bestehen, wenn sie höchstens 2·0,0239 = 0,048 breit ist, bei r = 0,034 höchstens 0,056. Die Voreinstellung 0,05 ist also zu grob.
  - Vorschlag: res_pos = 0,02 und res_deg = 2° im E1-Bereich.
  - Maßgeblich ist immer der exakte Enthaltenseins-Test, nicht die Größe.
- **Genauer je Quadrat:** Nahe der Mitte ist der Übertragsterm fast 0. Für Quadrat 8 etwa bleibt fast der volle Radius 0,03.

## 5. Noch offen (A3, Teil 2)

- Übergabe von Restboxen der E1-Familie mit anderen Blockwinkeln an S1.6 (19 Forcing-Zellen, Fenster W*).
- Übergabe an die Typsätze für Burns, L3, M2 und Cantrell. Deren Fenster sind 0,1°, also viel kleiner als res_deg; das misst der Fenster-Test B2.
