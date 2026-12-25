# Entwicklungsstand 0.4.0: Das Tor

Stand 25. Dezember 2026. **Zwischenstand, nicht abgeschlossen.** Die letzte abgeschlossene Version ist 0.3.2. Die neue Welt und die neuen Gestalten sind gekennzeichnete Entwürfe und lassen sich in den Einstellungen ausblenden. Halt 1 bleibt offen.

## Was neu und spielbar ist

| Bereich | Inhalt |
|---|---|
| Harrenmark | zweite Welt hinter dem Tor auf dem Concord-Platz: Eichfurt, Burg Harrenstein, Königsbrücke, Mühle, Wurzelwald, Laternenmoor, gestürzte Akademie, schwebende Inseln |
| Geschichte dort | ein zusammenhängender Faden mit Edda und Hauptmann Ruprecht, Eide an Eidsteinen, eine Schlacht mit 35 leeren Rüstungen in drei Wellen |
| Boss | Der Brückenzoll: drei Abschnitte, am Ende bezahlt statt besiegt |
| Gegner | leere Wächter und Axtträger, Räuber mit Lager, Wurzelwölfe |
| Entdecken | sieben Verstecke, Windspiele auf den Inseln, Kranzflug über der Stadt, Murmelbahn, Ruine mit Himmelsmodell |
| Gestalten | Eidritterin, Glutkern, Umlauf, Perlenschnur, Luftikus. Vier werden in Harrenmark freigeschaltet, Luftikus gibt es nur im Atelier und im Training |
| Bild | räumliche Wolken, Ringplanet, Spiralnebel, vier Wetterlagen, eigenes Klima je Welt, dichtere Wiesen, neuer Fels, echte Wasserfälle, Kristalle, Kantenlicht |

## Bildrate

Gemessen ohne andere Last, GeForce RTX 5060, 1920 mal 1080, Stufe Ultra, ohne Bildbegrenzung.

| Prüfteil | Bilder je Sekunde im Mittel | mittlere Bildzeit | langsamste 1 % |
|---|---|---|---|
| Meridian, Spielen in der Stadt (`play`) | 129 | 6,8 ms | 18,8 ms |
| Harrenmark, Erkunden (`harrenwonder`) | 133 | 6,9 ms | 17,0 ms |
| Harrenmark, Hinweg und Rückweg (`harrenway`) | 114 | 7,4 ms | 20,5 ms |
| Harrenmark, Schlacht (`harrenline`) | 66 | 14,6 ms | 35,1 ms |

4K, Android und Browser sind nicht gemessen. Für Android und Browser ist nur geprüft, dass der Code übersetzt.

## Bekannte Mängel

| Bereich | Was | Was du davon merkst |
|---|---|---|
| Kamera | Steckt die Faust des Brückenzolls fest, steht Stein etwa eine halbe Sekunde vor der Kamera | kurz keine Sicht |
| Kamera | In einem Gespräch mit Edda ragt ein Marktdach ins Bild | oberer Bildrand verdeckt |
| Übergang | Beim Wechsel durch das Tor steht ein Bild rund 0,3 Sekunden | kurzer Ruck |
| Schlacht | langsamste Bilder 35 ms, Boden im Abendrot sehr rot, Freund und Feind auf Entfernung schwer zu trennen | einzelne Ruckler, unruhiges Bild |
| Harrenmark | Bewohner sehen sich ähnlich, Moor neben dem Steg kahl, wenig Leben in den Nebengassen | wirkt stellenweise leer |
| Gegner | Wurzelwölfe wirken wie Holzgestelle, dunkle Rüstungen im dichten Wald schwer zu sehen | weniger bedrohlich, spät erkannt |
| Gestalten | Kampfzeiten streuen stark. Im letzten Lauf lagen alle innerhalb der Grenze (höchstens doppelt so lang wie HALCYON), davor einzelne bei bis zu 2,4-mal so lang | manche fühlen sich schwach an |
| Gestalten | Luftikus wirkt aus der Nähe wie Glas, Gegner zielen beim Riesen auf eine menschengroße Fläche | |
| Gestalten | in Online-Spielen gesperrt, mit Pad und Touch nicht von Hand geprüft | |
| Nacht | vier von dreizehn Ansichten etwas dunkler als in 0.3.2, alle über der Grenze | |

## Was nur ein Mensch beurteilen kann

Spielgefühl, Schwierigkeit, Klang und ob die neuen Farben gefallen. Kein Mensch hat diesen Stand bisher gespielt. Alle Filme stammen vom Prüfspieler.

## Prüfungen

**Die Prüfrunde über die älteren Spielteile ist unterbrochen (25. Dezember 2026, 22:00 Uhr) und noch nicht vollständig.**

- Unit-Tests: 296 von 296, zuletzt vor der letzten Änderung an den Gestalten im Hauptstand gelaufen.
- Harrenmark: alle Kontrollen der neuen Prüfteile bestanden, ein Teil davon auf dem Build davor.
- Gestalten: 68 von 68.
- Kampagne 184 von 184, Kapitel 2 bis 5 und Nebenaufgaben ohne Fehler, Stadt 4 von 4, Bezirke 65 von 65.
- Kapitel 6: 18 von 19. Nach dem Kapitelende startete sofort die Einführungsszene des Tors. Die Korrektur (zwölf ruhige Sekunden) ist übersetzt, aber noch nicht gebaut und gespielt.

Noch nicht auf 0.4.0 geprüft: `replay`, Spielanfang, Menüs, Bedienung, Waffen, Bewegung, Griffe, Kamera in Räumen und Kämpfen, Klang, Online, Touch und Handyansicht.
