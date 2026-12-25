# Abnahme und Qualitätssicherung

## Fünf Zustände statt „fertig“

| Zustand | Wer stellt ihn fest |
|---|---|
| **T** technisch funktionsfähig | automatische Tests |
| **V** visuell korrekt | Messung **und** Durchsicht der Bilder |
| **K** spielerisch verständlich | Menschen ohne Vorwissen |
| **Ü** spielerisch überzeugend | Menschen, die weiterspielen wollen |
| **F** freigegeben | du |

**Stand 0.3.2, 25. Dezember 2026:** Licht, Kamera im Raum, Bedienung und Handy zuletzt in 0.3.1 gemessen, dort hat 0.3.2 nichts geändert.

| Bereich | T | V | K | Ü | F |
|---|:-:|:-:|:-:|:-:|:-:|
| Bewegung zu Fuß | ja | überwiegend, Ruck beim Tempowechsel nicht | offen | offen, vorher nein | nein |
| Waffenhaltung | ja | überwiegend, BASALT in 10 von 264 Haltungen nicht | – | offen, vorher nein | nein |
| Licht am Tag, außen | ja | überwiegend | offen | offen | nein |
| Licht nachts und innen | ja | überwiegend, Gegner in 10 von 108 Ansichten schlecht zu sehen | offen | offen | nein |
| Kamera | ja | überwiegend, in der engen Spielhalle springt sie noch | offen | offen | nein |
| Bedienung mit Tastatur und Controller | ja | ja | offen | offen | nein |
| Bedienung am Handy | nur auf dem PC nachgestellt | teilweise | offen | offen | nein |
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
| Fuß rutscht, normal | höchstens 5 % des Tempos | `gait`, `stride` |
| Fuß rutscht, Zielen und Schleichen | höchstens 8 % | `gait` |
| Waffe in der Hand | höchstens 8° schräg, rechte Handfläche höchstens 15 mm entfernt, linke 20 mm, höchstens 10 mm im Körper | `grips_juno`, `grips_halcyon`, `grips_basalt` |
| Helligkeit, begehbarer Ort draußen, Nacht | Median mindestens 40 | `light` |
| Helligkeit, begehbarer Innenraum | Median mindestens 45 | `light`, `views` |
| Nahezu schwarze Fläche | höchstens 35 % des Bildes | `light` |
| Figur gegen Hintergrund | Unterschied mindestens 20 in Helligkeit oder 14 in Farbe | `sight` |
| Kamera | keine Linse in Wand oder Figur, kein Sprung über 0,5 m | `camera`, `camerarooms`, `camerafights`, `cameraviews` |
| Neue Wörter in der ersten Viertelstunde | höchstens 40 je Minute | `words` |
| Neue Bedienung in der ersten Viertelstunde | höchstens 1 je 90 Sekunden | Ablaufplan |
| Bildzeit auf RTX 5060, 1080p, *High* | 95 % unter 16,7 ms, 99 % unter 25 ms | alle Teile, einzeln gespielt |
| Laden im Spiel | kein Bild über 50 ms | alle Teile |

Schwellen dürfen nur mit schriftlicher Begründung gelockert werden. Bewusst dunkle Orte (Rätsel mit Licht) bekommen eine benannte Ausnahme und einen gut sichtbaren Weg.

## Teststufen

| Stufe | Wann | Inhalt |
|---|---|---|
| 1 | bei jeder Änderung | Prüfung des Quelltexts, Übersetzung, 278 Einheitentests |
| 2 | vor jedem Commit am Spiel | betroffene Spielteile und Messteile |
| 3 | vor jeder Testerversion | alle 68 Prüfteile auf **einem** unveränderten Build mit Prüfsumme |
| 4 | vor Abschluss einer Phase | zusätzlich 60 Minuten Dauerlauf, alte Spielstände, alle Grafikprofile, vier Seitenverhältnisse, beide Sprachen |
| 5 | Freigabe | Menschen: du und mindestens drei Tester ohne Vorwissen |

## Was neu dazukommt

| Test | Warum |
|---|---|
| **Ehrlicher Durchlauf:** verwundbar, ohne zugewiesene Punkte oder Gegenstände | Heute helfen sich viele Prüfungen mit Abkürzungen |
| **Neuling:** Testspieler, der nur tut, was auf dem Bildschirm steht, und bei Unklarheit wartet | findet fehlende Hinweise |
| **Kamera:** alle Räume und Bosse | **vorhanden** seit 0.3, vier Teile |
| **Text:** Überlappung, Abschneiden, gemischte Sprache | **vorhanden** seit 0.3, Teil `texts` |
| **Profile:** jede Einstellung muss etwas bewirken | **vorhanden** seit 0.3, Teil `fields`: alle 31 Einstellungen wirken messbar |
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
