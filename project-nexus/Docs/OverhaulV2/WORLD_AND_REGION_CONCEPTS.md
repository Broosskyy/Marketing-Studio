# Welten und Regionen

Stand: Vorschlag zur Abstimmung. Gebaut ist nur, was unter „Heute vorhanden“ steht. Namen sind Arbeitstitel.

## Heute vorhanden

Gezählt aus `Resources/Data/layout.json`: 9.257 gesetzte Objekte aus 277 Bausteinen, 24 benannte Zonen, 190 Ankerpunkte, 744 Lampen, 1.275 Plätze für Passanten.

| Gebiet | Inhalt |
|---|---|
| Meridian | Concord Plaza, Allee, Altstadt, Bahnhof, Hafen, Zoll, Werke, Technikviertel, begehbare Räume |
| Umland | Wildnis, Wasserfall, Lager, Ringruine, Sunder Gorge mit schwebenden Inseln |
| Unter der Stadt | Undercroft, Metro mit unterer Halle |
| Eigene Räume | Terrassen (Bauen), Atelier |

Alles liegt in **einer** Szene, getrennt durch große Abstände. Das reicht für diese Größe, aber nicht für mehrere Welten.

## Wie sollen die Welten zusammenhängen?

Vier Möglichkeiten, bewertet von 1 (schwach) bis 5 (stark):

| Möglichkeit | Spielspaß | Technik skaliert | Später erweiterbar | Passt zur Geschichte | Summe |
|---|---:|---:|---:|---:|---:|
| **A** Eine große Welt mit Kontinenten | 5 | 1 | 2 | 2 | 10 |
| **B** Getrennte Welten, Auswahl im Menü | 2 | 5 | 5 | 3 | 15 |
| **C** Zusammenhängende Regionen je Welt, dazwischen begehbare Übergänge | 5 | 4 | 5 | 5 | **19** |
| **D** Eine Stadt als Drehscheibe mit vielen kleinen Portalräumen | 3 | 5 | 4 | 4 | 16 |

- **A** klingt am besten, zwingt aber Burgen und Hochhäuser auf dieselbe Landkarte. Jede Erweiterung müsste an einen Rand passen, und Server lassen sich schlecht aufteilen.
- **B** ist technisch einfach, fühlt sich aber wie eine Liste von Levels an.
- **D** hat die gleiche Schwäche in klein.
- **C** ist die Empfehlung: Innerhalb einer Welt reist man ohne Ladebild. Zwischen Welten geht man durch ein **Nahttor**, einen echten Ort, an dem man die andere Seite schon sieht und hört. Technisch ist das eine Schleuse, in der die nächste Region geladen wird.

Folge für die Technik: Jede Welt ist ein eigenes Paket mit eigenem Lichtplan, eigener Musik und eigenem Speicherbudget. Später ist sie auch die Einheit, die ein Server verwaltet. Einzelheiten in [MULTIVERSE_MULTIPLAYER_ARCHITECTURE.md](MULTIVERSE_MULTIPLAYER_ARCHITECTURE.md).

## Die Welten

| Welt | Gesetz | Stimmung und Licht | Gelände | Besondere Fortbewegung |
|---|---|---|---|---|
| **Meridian** (gebaut) | **Maß**: Gebautes funktioniert | warme Hafenstadt, goldener Nachmittag | Stadt, Schlucht | Flug, Kestrel, Metro |
| **Valdrun** | **Eid**: Ein gegebenes Wort bindet | hell, weit, Wolkenschatten auf Wiesen | Königreich, Wälder, Burgen, im Norden Eis | Reittiere, Flussfähren, Greifen |
| **Kharst** | **Gewicht**: Stein erinnert sich an seine Last | Kupfer, Glut, kühles Tageslicht aus Schächten | Gebirge, Vulkan, Städte im Fels | Loren, Kletterseile, schwere Sprünge |
| **Ysmere** | **Strömung**: Nichts bleibt stehen | Türkis, Gischt, klare Fernsicht | Inseln, Riffe, Gezeiten | Segeln, Tauchen, Windbahnen |
| **Tahr** | **Erinnerung**: Tote werden gehört | Ocker, blaue Schatten, Sternennächte | Wüste, Ruinen, Oasen | Sandsegler, Geisterpfade |
| **Corrow** | **Abbild**: Jeder Körper ist umschreibbar | Neon und Regen, helle Dachgärten | dichte Metropole in drei Etagen | Magnetbahnen, Motorräder, Seilzüge |
| **Das Raster** (Bewohner gebaut) | **Regel**: Alles ist ein Spiel | kräftige Grundfarben auf Schwarz | Brettspiel-Landschaften | je Ort eine eigene Regel |
| **Halde Neun** | **Stille**: Schall und Schwere sind Vorräte | Sternenlicht, weiße Flächen | Raumstation, Asteroiden, fremde Gärten | Schweben, Abstoßen |

Damit sind alle gewünschten Landschaften untergebracht: Akademien und mittelalterliche Städte in Valdrun, Vulkane und unterirdische Welten in Kharst, Tropeninseln in Ysmere, Wüste in Tahr, Cyberpunk in Corrow, Weltraum und Fremdes in Halde Neun, schwebende Inseln in Sunder Gorge.

## Pilotregion 1: Harrenmark in Valdrun

Die erste neue Region soll beweisen, dass das Spiel auch **hell, natürlich und ohne Technik** funktioniert.

- **Größe:** etwa 700 × 700 m begehbar, also deutlich kleiner als Meridian mit Umland (rund 1,2 × 1,1 km). Lieber dicht als groß.
- **Orte:** Marktstadt *Eichfurt* mit Fluss, Mühle, Schmiede und Taverne; Burg *Harrenstein* auf dem Hügel; *Flüsterforst* mit Lichtungen; Moor mit Stegen; Ruine der alten Akademie; Nahttor in einer verlassenen Poststation.
- **Regel vor Ort:** Wer an einem Eidstein etwas verspricht, bekommt eine Stärkung, solange er sich daran hält. „Ich ziehe heute kein Schwert“ öffnet andere Wege als „Ich weiche nicht zurück“.
- **Bewohner:** Müllerin, Fährmann, Schmied, Wache, Studierende, Kinder nur als friedliche Stadtbewohner. Der Tagesplan aus `Crowd.cs` wird weiterverwendet.
- **Gegner:** Wegelagerer (nutzen die vorhandene Trupp-Logik), Moorlichter, Wurzelwölfe als erste Vierbeiner, Rüstungen ohne Träger.
- **Boss:** *Der Brückenzoll*, ein Golem, dessen Körper Teil der Brücke ist, auf der man kämpft.
- **Tätigkeiten:** Kräuter und Holz, Schmiedeauftrag, Reiten, Bogenschießen, Angeln, eine Wirtshausgeschichte.
- **Licht:** Mittagssonne und lange Abende. Nachts Mond und Fenster, nie unter den Messwerten für Lesbarkeit.
- **Klang:** Laute, Drehleier, Holzbläser. Dieselbe Melodie wie in Meridian, anders gespielt.
- **Belohnung:** Siegel der Eidritterin, erstes Reittier, Berufe Schmied und Kräuterkunde.

**Fertig ist sie erst**, wenn zehn Minuten Spaziergang ohne Auftrag Spaß machen.

## Pilotregion 2: Untermarkt in Corrow

Eine einzige Marktebene von etwa 300 × 300 m, dafür drei Stockwerke hoch. Sie zeigt, dass Cyberpunk hier anders aussieht als Meridian und trotzdem lesbar bleibt: helle Garküchen, nasse Planen, farbige Leuchttafeln als echte Lichtquellen. Sie kommt erst nach der Abnahme von Harrenmark.

## Pflichtliste je Region

| Baustein | Mindestens |
|---|---|
| Architektur | 12 bis 20 eigene Bauteile, 3 begehbare Gebäude |
| Vegetation | 5 eigene Pflanzen, 1 Bodenart mit eigenem Schrittgeräusch |
| Gegner | 3 neue mit eigener Bewegung, 1 Boss mit eigener Regel |
| Bewohner | 6 Berufe mit Tagesplan, 3 Figuren mit Namen |
| Aufgaben | 1 Hauptkapitel, 3 Nebengeschichten, 2 wiederholbare Tätigkeiten |
| Belohnung | 1 Siegel, 1 Beruf oder Rezeptsatz, 5 Geheimnisse |
| Klang | 2 Musikstücke mit ruhiger und bewegter Lage, 1 Klangteppich |
| Bewegung | 1 Fortbewegung, die es sonst nirgends gibt |
| Ereignis | 1 seltenes Ereignis, das die Region sichtbar verändert |
| Technik | Speicher- und Bildzeitbudget auf Windows **und** Android gemessen |

## Lebendig auch ohne Mitspieler

Vorhanden sind Tagesplan, Verkehr, Tiere, drei Arten Stadtereignisse und Reaktionen auf Entscheidungen. Es fehlen vor allem **Gründe zum Stehenbleiben**: kleine Szenen zwischen Bewohnern, Läden mit Personal, wiedererkennbare Gesichter und Leute, die sich an einen erinnern. Diese Schicht wird in Harrenmark zuerst gebaut und danach auf Meridian übertragen.

## Bauen und Besitz

| Fläche | Regel |
|---|---|
| Öffentliche Welt | nicht dauerhaft veränderbar, zerstörte Dinge kehren zurück |
| Eigener Hof oder Wohnung | feste Hülle, freie Einrichtung. Die Wohnung in Meridian ist ein Anfang |
| Terrassen | freies Bauen aus Blöcken, vorhanden |
| Gildenhof (später) | gemeinsames Grundstück mit Rechten je Rang |

## Reihenfolge

1. Harrenmark, 2. Untermarkt in Corrow, 3. Kharst mit erstem Gruppenverlies, 4. Ysmere mit Schwimmen und Segeln, 5. Tahr, 6. Halde Neun. Das Raster taucht in jeder Welt als Störung auf.
