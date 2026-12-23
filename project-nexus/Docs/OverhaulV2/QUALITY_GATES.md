# Abnahme und Qualitätssicherung

## Fünf Zustände statt „fertig“

| Zustand | Wer stellt ihn fest |
|---|---|
| **T** technisch funktionsfähig | automatische Tests |
| **V** visuell korrekt | Messung **und** Durchsicht der Bilder |
| **K** spielerisch verständlich | Menschen ohne Vorwissen |
| **Ü** spielerisch überzeugend | Menschen, die weiterspielen wollen |
| **F** freigegeben | du |

**Heutiger Stand:**

| Bereich | T | V | K | Ü | F |
|---|:-:|:-:|:-:|:-:|:-:|
| Bewegung zu Fuß | ja | nein | offen | nein, deine Rückmeldung | nein |
| Waffenhaltung | ja | nein | – | nein | nein |
| Licht am Tag, außen | ja | überwiegend | offen | offen | nein |
| Licht nachts und innen | ja | nein | nein | nein | nein |
| Eröffnung | ja | ja | nein, deine Rückmeldung | offen | nein |
| Kampagne Kapitel 2 bis 6 | ja | überwiegend | offen | offen | nein |
| Kampf gegen Trupps | ja | teilweise | offen | offen | nein |
| Klang und Musik | ja | – | offen | offen | nein |
| Online | nur auf einem Rechner | teilweise | offen | offen | nein |
| Android | nein | nein | nein | nein | nein |

Ein grüner Testbericht bedeutet nur die Spalte T.

## Messwerte

| Wert | Schwelle | Messteil |
|---|---|---|
| Fuß rutscht, normal | höchstens 5 % des Tempos | `gait` |
| Fuß rutscht, Zielen und Schleichen | höchstens 8 % | `gait` |
| Waffe in der Hand | höchstens 8° schräg, Handfläche höchstens 15 mm entfernt | `grips` |
| Helligkeit, begehbarer Ort draußen, Nacht | Median mindestens 40 | `light` |
| Helligkeit, begehbarer Innenraum | Median mindestens 45 | `light` |
| Nahezu schwarze Fläche | höchstens 35 % des Bildes | `light` |
| Figur gegen Hintergrund | Unterschied mindestens 20 | `light` |
| Neue Wörter in der ersten Viertelstunde | höchstens 40 je Minute | `words` |
| Neue Bedienung in der ersten Viertelstunde | höchstens 1 je 90 Sekunden | Ablaufplan |
| Bildzeit auf RTX 5060, 1080p, *High* | 95 % unter 16,7 ms, 99 % unter 25 ms | alle Teile, einzeln gespielt |
| Laden im Spiel | kein Bild über 50 ms | alle Teile |

Schwellen dürfen nur mit schriftlicher Begründung gelockert werden. Bewusst dunkle Orte (Rätsel mit Licht) bekommen eine benannte Ausnahme und einen gut sichtbaren Weg.

## Teststufen

| Stufe | Wann | Inhalt |
|---|---|---|
| 1 | bei jeder Änderung | Prüfung des Quelltexts, Übersetzung, 105 Einheitentests |
| 2 | vor jedem Commit am Spiel | betroffene Spielteile und Messteile |
| 3 | vor jeder Testerversion | alle 21 Spielteile, `gait`, `grips`, `light`, `words` auf **einem** unveränderten Build mit Prüfsumme |
| 4 | vor Abschluss einer Phase | zusätzlich 60 Minuten Dauerlauf, alte Spielstände, alle Grafikprofile, vier Seitenverhältnisse, beide Sprachen |
| 5 | Freigabe | Menschen: du und mindestens drei Tester ohne Vorwissen |

## Was neu dazukommt

| Test | Warum |
|---|---|
| **Ehrlicher Durchlauf:** verwundbar, ohne zugewiesene Punkte oder Gegenstände | Heute helfen sich viele Prüfungen mit Abkürzungen |
| **Neuling:** Testspieler, der nur tut, was auf dem Bildschirm steht, und bei Unklarheit wartet | findet fehlende Hinweise |
| **Kamera:** alle Räume und Bosse | bisher keine Messung |
| **Text:** Überlappung, Abschneiden, gemischte Sprache | bisher Stichproben |
| **Profile:** jede Einstellung muss etwas bewirken | zwei tun es nicht |
| **Spielstände:** Archiv ab 0.2.3 | Schutz deiner Tester |
| **Bildvergleich** mit gleichen Kameras | zeigt ungewollte Änderungen |
| **Dauerlauf** mit Speicherkurve | bisher nicht vorhanden |

## Regel bei Fehlern

1. Nachstellen und messen am **unveränderten** Stand.
2. Test schreiben, der daran scheitert.
3. Beheben.
4. Test besteht, alle anderen auch.
5. Eintrag mit Vorher und Nachher.

## Menschliche Tests

Ein Durchgang dauert höchstens 30 Minuten. Fünf Fragen, bevor jemand etwas erklärt:

1. Was war deine Aufgabe?
2. Wann wusstest du nicht weiter?
3. Was hat sich komisch angefühlt?
4. War etwas schlecht zu sehen?
5. Würdest du weiterspielen, und warum?

Der Bildschirm wird nur mit Einwilligung aufgenommen und bleibt lokal.
