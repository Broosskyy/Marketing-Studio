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

<!-- Regionen: Anfang, erzeugt aus Tools/vista/inhalt.py -->

# Ausarbeitung: die Welt als Ganzes und zwölf Regionen

Stand: Vorschlag zur Entscheidung. **Es wird nichts davon gebaut, bevor du zugestimmt hast.** Bilder zum Durchblättern und Ankreuzen: [welten/uebersicht.html](welten/uebersicht.html). Alle Bilder in diesem Teil sind Konzeptbilder aus eigenem Code (`Tools/vista`), keine Spielbilder.

## Der Zusammenhang

Die zwölf Regionen haben auf den ersten Blick nichts gemeinsam, und das ist gewollt. Verbunden sind sie durch etwas Altes und Untechnisches: **die Post.** Früher stellte das Nexusamt zu, was Welten einander schuldeten. Der Fold war sein Postweg. Seit das Amt fehlt, bleiben die Sendungen liegen, und wo zu viele liegen, reißt die Naht. So steht es schon in der Geschichte des Spiels. Hier wird daraus die Ordnung der ganzen Welt.

Damit braucht niemand eine technische Erklärung dafür, warum es Elfen und Straßenbahnen gibt. Es genügt: *Sie haben sich einmal Briefe geschrieben.*

### Woran man die Welt überall wiedererkennt

| Zeichen | Bedeutung |
|---|---|
| Gelber Postkasten mit Lampe | steht in jeder Region. Wer ihn sieht, weiß: Hier kann ich speichern, Briefe holen und Freunde treffen. |
| Posthaus | kleines Steinhaus mit blauer Tür und Glocke, in jeder größeren Siedlung. Der sichere Ort. |
| Rotes Siegel | markiert einen Auftrag, auf Papier, Holz, Leder oder als Leuchtzeichen. Immer dieselbe Form. |
| Nahttor | alter Steinbogen in einer Poststation, dessen Rand golden leuchtet. Man sieht und hört die andere Seite. |
| Eine Melodie | wird überall anders gespielt: Laute, Männerchor, Akkordeon, Bass. |
| Warnzeichen im Kampf | Farbe, Klang und Zeitpunkt der Ankündigung sind in allen Welten gleich. |
| Motte | kommt überallhin mit. |

### Was wo gilt

Damit nicht alles technisch wird, reist Technik nicht einfach mit. Von zwölf Regionen haben acht gar keine Technik als Teil ihrer Welt.

|  | Fantasy-Regionen | dazwischen (Tiefenhall, Windkliff) | Städte (Meridian, Corrow) |
|---|---|---|---|
| Zu Fuß, klettern, springen | ja | ja | ja |
| Reittier, Boot, Schlitten | ja | ja | nur in Parks und am Wasser |
| Klinge, Bogen, Stab | ja | ja | ja, aber auffällig |
| Zauber und Eide | voll | schwach | kaum |
| Junos Anzug | nur Kleidung, kurzes Gleiten | Gleiten, ein Schub | voll, mit Flug |
| Schusswaffen, Fahrzeuge | nein | einzelne, laut und selten | ja |

### Reisen

**Innerhalb einer Welt** reist man ohne Ladebild: zu Fuß, mit Reittier, Boot, Lore, Schlitten oder Seilzug. Jede Region hat eine Art der Fortbewegung, die es sonst nirgends gibt.

**Zwischen den Welten** führen Nahttore. Man muss sie einmal selbst gefunden und geöffnet haben, danach kann man von jedem Posthaus aus reisen. Der erste Durchgang ist immer ein Erlebnis zu Fuß, kein Menü.

**Grenzländer** wie das Schimmermoor liegen dort, wo die Naht dünn ist. Dort mischen sich zwei Welten sichtbar. Nur dort, sonst verliert jede Region ihr Gesicht.

### Klima und Sitten

In jeder Welt bedeutet ein Brief etwas anderes. Das ist der einfachste Weg, eine Kultur zu zeigen, ohne sie zu erklären.

| Welt | Klima | Was ein Brief dort bedeutet |
|---|---|---|
| Valdrun | vier Jahreszeiten, Regenschauer, lange Abende, im Norden Dauerwinter | Ein Brief ist ein Versprechen. Man liest ihn laut vor Zeugen. |
| Kharst | im Berg gleichbleibend kühl, oben klar und windig, am Vulkan warm mit Ascheregen | Ein Brief ist eine Last. Man bedankt sich, wenn sie einem jemand abnimmt. |
| Ysmere | schnelle Wechsel, Sturm zu festen Stunden, starke Gezeiten | Ein Brief ist eine Flasche im Meer. Ob er ankommt, entscheidet das Wasser. |
| Tahr | trocken, heiße Tage, kalte klare Nächte, selten Sandsturm | Ein Brief ist eine Stimme. Man schreibt auch den Toten. |
| Meridian | mild, Seewind, goldene Nachmittage | Ein Brief ist Arbeit. Er hat eine Nummer und eine Frist. |
| Corrow | unten Dauerregen, oben Sonne | Ein Brief ist eine Seltenheit. Papier kann niemand heimlich mitlesen. |

### Fraktionen und ihre Gegenspieler

Ergänzt die Tabelle in [STORY_AND_CAMPAIGN.md](STORY_AND_CAMPAIGN.md). Niemand hat ganz recht.

| Fraktion | Zu Hause in | Will | Reibt sich an |
|---|---|---|---|
| Eidkrone | Harrenmark, Skarheim | alte Versprechen eintreiben | Flüsterforst, der Vergessen für gesund hält |
| Steinleser | Tiefenhall, Hohenklang | nichts mehr annehmen | Aschgärten, die den Berg heilen wollen statt ihn zu fürchten |
| Lotsen von Windkliff | Windkliff, Ebbstadt | jeden aufnehmen, der angespült wird | Kommissariat, das zurückschicken will |
| Haus der Stimmen | Sarhim | Erinnerung bewahren | Händler, die sie verkaufen |
| Kommissariat | Meridian mit Sonnenkai | Ordnung, notfalls Grenzen | Cinder-Syndikat |
| Die Umgeschriebenen | Untermarkt | sich selbst neu zustellen | alle, die Namen und Herkunft festhalten |

### Wege durch die Stufen

| Weg | Charakter | Regionen |
|---|---|---|
| Wiesenweg | klassische Fantasy | Harrenmark (1 bis 15) → Flüsterforst (8 bis 20) → Schimmermoor (15 bis 30) → Skarheim am Glasfjord (25 bis 40) |
| Bergweg | Stein, Klang und Glut | Tiefenhall (15 bis 30) → Hohenklang (20 bis 35) → Aschgärten (20 bis 35) |
| Küstenweg | Meer und Hafen | Sonnenkai (1 bis 20) → Windkliff (10 bis 25) → Ebbstadt (30 bis 45) |
| Fernweg | Wüste und Großstadt | Sarhim (25 bis 40) → Untermarkt (30 bis 45) |

Zwei Wege beginnen bei Stufe 1: einer in der Wiese, einer am Hafen. Man darf jederzeit wechseln. Wer mit Freunden in eine niedrigere Region geht, wird dort auf deren Stufe angeglichen, damit beide etwas davon haben.

## Die zwölf Regionen

| Nr. | Region | Welt | Motiv | Technik (0 bis 5) | Stufen | Aufwand |
|---|---|---|---|---|---|---|
| 1 | Harrenmark | Valdrun | Wiesenkönigreich | 0 | 1 bis 15 | XL, erste Pilotregion |
| 2 | Flüsterforst | Valdrun | Elfenwald | 0 | 8 bis 20 | L, grenzt an Harrenmark |
| 3 | Tiefenhall | Kharst | Zwergenstadt im Berg | 1 | 15 bis 30 | XL, mit erstem Gruppenverlies |
| 4 | Hohenklang | Kharst, über den Wolken | Kloster auf Felsnadeln | 0 | 20 bis 35 | L |
| 5 | Windkliff | Ysmere | Küste mit Wind und Salz | 1 | 10 bis 25 | L |
| 6 | Skarheim am Glasfjord | Valdrun, hoher Norden | Eis und Nordlicht | 0 | 25 bis 40 | L |
| 7 | Aschgärten | Kharst, am Fuß der Mutter Glut | Vulkan mit Gärten | 0 | 20 bis 35 | L |
| 8 | Schimmermoor | Valdrun, im dünnen Süden | Sumpf der Riesenpilze | 0 | 15 bis 30 | L |
| 9 | Ebbstadt | Ysmere, vor der Küste | Ruine zwischen Ebbe und Flut | 0 | 30 bis 45 | XL, braucht Schwimmen und Tauchen |
| 10 | Sarhim | Tahr | Marktstadt in der Wüste | 0 | 25 bis 40 | XL |
| 11 | Sonnenkai | Meridian, neuer Hafen im Süden | moderne Stadt von heute | 3 | 1 bis 20 | L, baut auf der Stadt auf |
| 12 | Untermarkt | Corrow | Cyberpunk in Etagen | 5 | 30 bis 45 | XL, zweite Pilotregion |

### 1. Harrenmark: Wiesenkönigreich

Ein helles Königreich mit Fluss, Feldern, Burg und einer Marktstadt mit steilen Dächern. Hier soll man gern spazieren gehen.

![Weit: Morgen über dem Tal der Harr, links die Felder, rechts Burg Harrenstein.](welten/harrenmark_weit.jpg)
*Weit: Morgen über dem Tal der Harr, links die Felder, rechts Burg Harrenstein.*

![Nah: Marktplatz von Eichfurt zur blauen Stunde.](welten/harrenmark_nah.jpg)
*Nah: Marktplatz von Eichfurt zur blauen Stunde.*

![Materialtafel Harrenmark](welten/tafel_harrenmark.jpg)
*Materialtafel, von links: Kalkstein, Eiche, Lehmputz, Dachziegel, Stroh, Pflaster*

|  |  |
|---|---|
| **Farben** | Wiese `#62783a`, Weizen `#d8b45a`, Dachziegel `#b0573a`, Kalkstein `#a89c86`, Sommerhimmel `#7fa6c8` |
| **Material** | Kalkstein, Eiche, Lehmputz, gebrannte Ziegel, Stroh, Leinen |
| **Bauweise** | Fachwerk mit vorspringenden Stockwerken, steile Dächer mit leichtem Durchhang, runde Türme mit Spitzhauben, Steinbrücke mit fünf Bögen. |
| **Pflanzen** | Alte Eichen, Hecken zwischen den Feldern, Weizen, Mohn und Margeriten, Schilf am Fluss. |
| **Bewohner** | Müllerin, Fährmann, Schmied, Wachen, Studierende der alten Akademie, Marktleute. |
| **Wesen** | Pferde, Störche, Wurzelwölfe, Rüstungen ohne Träger, der Brückenzoll als Golem. |
| **Klang** | Lerchen, Wind im Korn, Hammer in der Ferne, Kirchenglocke. Laute und Drehleier. |
| **Eigene Bewegung und Spielidee** | Reiten, und Versprechen: Am Eidstein gibt man ein Wort und wird stärker, solange man es hält. |
| **Problem und Aufhänger** | Der König hat vor Jahren etwas versprochen, das niemand mehr halten kann. Die leeren Rüstungen fordern es ein. |
| **Wahrzeichen** | Burg Harrenstein auf dem Felsen, von jeder Wiese zu sehen. |
| **Leistung** | Weite Sicht ist teuer. Wälder ab 120 m als einfache Formen, Felder als Bodenbild mit wenig echtem Korn in der Nähe, Stadt in Häuserblöcken zusammengefasst. |
| **Vorhandene Generatoren** | `city_quarter.py` (Häuser), `city_nature.py` (Bäume, Fels), `city_gorge.py` (Gelände), `city_layout.py` (Platzierung) |

### 2. Flüsterforst: Elfenwald

Bäume, so dick wie Häuser, und eine Stadt, die in ihnen wohnt. Lindenhall ist mit Stegen und Wendeltreppen verbunden, gebaut wird nur mit dem, was der Wald abgibt.

![Weit: Lindenhall am Vormittag, hinten die Erste Linde.](welten/fluesterforst_weit.jpg)
*Weit: Lindenhall am Vormittag, hinten die Erste Linde.*

![Nah: Waldboden in der Dämmerung mit Laternen und Glühwürmchen.](welten/fluesterforst_nah.jpg)
*Nah: Waldboden in der Dämmerung mit Laternen und Glühwürmchen.*

![Materialtafel Flüsterforst](welten/tafel_fluesterforst.jpg)
*Materialtafel, von links: helles Holz, Rinde, Blattschindeln, Goldschindeln, Moosfels, Waldboden*

|  |  |
|---|---|
| **Farben** | Laub im Licht `#5f8a34`, helles Holz `#e6e0cc`, Goldlaub `#c99a3a`, Moos `#39513a`, Dämmerung `#8fb6b8` |
| **Material** | Helles gewachsenes Holz, Rinde, Moos, Messing, Glas in Tropfenform |
| **Bauweise** | Runde Plattformen um die Stämme, Dächer wie gefaltete Blätter, tropfenförmige Lampen, Hängebrücken, kein rechter Winkel. |
| **Pflanzen** | Riesenlinden, Farne, Waldmeister, blaue Glockenblumen, Pilze. |
| **Bewohner** | Elfen als Förster, Bogenbauer, Glasbläser und Vorleser. Sie sprechen leise, weil der Wald mithört. |
| **Wesen** | Hirsche, Eulen, Wurzelwölfe, Flüsterer, die Gesagtes wiederholen. |
| **Klang** | Hohes Laubrauschen, Tropfen, ferne Flöte. Eigene Schritte sind lauter als alles andere. |
| **Eigene Bewegung und Spielidee** | Leise sein lohnt sich: Wer langsam geht, wird von Tieren geführt. Seilbahnen aus Ranken verbinden die Stege. |
| **Problem und Aufhänger** | Die Erste Linde trägt Blätter mit Schrift. Seit einem Jahr stehen darauf Briefe, die noch niemand geschrieben hat. |
| **Wahrzeichen** | Die Erste Linde, über 130 m hoch, das ganze Jahr golden. |
| **Leistung** | Viel durchscheinendes Laub übereinander ist die größte Last, besonders auf dem Handy. Kronen als grobe Hüllen mit Laub nur am Rand, Sicht durch Dunst bei etwa 150 m begrenzt. |
| **Vorhandene Generatoren** | `city_nature.py` (Stämme und Äste), `city_gorge.py` (Bach, Boden), Flug und Seil aus dem Spiel für die Ranken |

### 3. Tiefenhall: Zwergenstadt im Berg

Eine Stadt im Inneren eines Berges, groß genug für eigenes Wetter. Unten fließt Glut, oben fällt Tageslicht durch Kristalle, dazwischen führt eine Brücke zum Tor der Könige.

![Weit: die Königsbrücke mit den Terrassenhäusern.](welten/tiefenhall_weit.jpg)
*Weit: die Königsbrücke mit den Terrassenhäusern.*

![Nah: der stille See unter den Hallen, zwei Bergleute machen Pause.](welten/tiefenhall_nah.jpg)
*Nah: der stille See unter den Hallen, zwei Bergleute machen Pause.*

![Materialtafel Tiefenhall](welten/tafel_tiefenhall.jpg)
*Materialtafel, von links: Höhlenfels, behauener Stein, polierter Basalt, Gold, Glut, Kristall*

|  |  |
|---|---|
| **Farben** | behauener Fels `#6e6a66`, Gold `#d9a441`, Glut `#e8712a`, Lichtkristall `#8cc4ff`, Tiefe `#2f3238` |
| **Material** | Behauener Basalt, polierter Stein, Gold in schmalen Bändern, Eisen, Kristall |
| **Bauweise** | Achteckige Säulen, nach unten breitere Wände, abgetreppte Türstürze, Standbilder von 50 m Höhe. |
| **Pflanzen** | Bleiche Pilze, Moos an warmen Rissen, Steinfarn am Wasser. |
| **Bewohner** | Zwerge als Schmiede, Steinleser, Lastenträger, Köche. Klein, breit, höflich, sehr genau mit Schulden. |
| **Wesen** | Grubenpferde, Höhlenkrabben, Lastgolems, Schuttgeister. |
| **Klang** | Hämmer im Takt, tiefes Grollen, Hall. Am See nur Tropfen. Männer- und Frauenchor ohne Worte. |
| **Eigene Bewegung und Spielidee** | Gewicht zählt: Wer schwer beladen ist, öffnet Bodenplatten und wird nicht umgeworfen, klettert aber schlecht. Loren als Fahrt und als Rennen. |
| **Problem und Aufhänger** | Die Stadt trägt eine Last, die ihr nicht gehört: Hinter dem Tor liegt eine Sendung, die seit Jahrhunderten niemand abholt, und sie wird schwerer. |
| **Wahrzeichen** | Die beiden Könige am Tor, dazwischen das Herzfeuer. |
| **Leistung** | Günstig, weil die Sicht durch Wände endet. Teuer sind viele Lichter: feste Lampen vorab berechnen, höchstens acht bewegte Lichter gleichzeitig. |
| **Vorhandene Generatoren** | `city_places.py` und `city_works.py` (Gießerei, Unterstadt), `city_lib.py` (Fassaden), `city_gorge.py` (Höhlenboden) |

### 4. Hohenklang: Kloster auf Felsnadeln

Felsnadeln ragen aus einem Wolkenmeer, auf ihnen Hallen mit geschwungenen Dächern. Hier wird gelehrt, mit Klang und Wind umzugehen. Es ist zugleich die Akademie der Weber.

![Weit: Morgen über dem Wolkenmeer, Hängebrücken von Nadel zu Nadel.](welten/hohenklang_weit.jpg)
*Weit: Morgen über dem Wolkenmeer, Hängebrücken von Nadel zu Nadel.*

![Nah: Abendglocke im Hof.](welten/hohenklang_nah.jpg)
*Nah: Abendglocke im Hof.*

![Materialtafel Hohenklang](welten/tafel_hohenklang.jpg)
*Materialtafel, von links: rotes Holz, Glasurziegel, Kalkwand, Bronze, Karst, Papierfenster*

|  |  |
|---|---|
| **Farben** | rotes Holz `#8a3324`, Glasurziegel `#2f6f78`, Papier `#f1e9da`, Blüten `#f0a4b8`, Karst `#9b9184` |
| **Material** | Lackiertes Holz, glasierte Ziegel, Papierfenster, Bronze, Karstfels |
| **Bauweise** | Gestaffelte Dächer mit hochgezogenen Ecken, Säulengänge, Glockenhäuser, Treppen am Abgrund. |
| **Pflanzen** | Windkiefern, Kirschbäume, Polster aus Steinbrech. |
| **Bewohner** | Mönche und Nonnen in Orange, Schülerinnen und Schüler, Glockengießer, Drachenbauer. |
| **Wesen** | Wolkenreiher, Bergziegen, Papierdrachen mit eigenem Willen. |
| **Klang** | Tiefe Glocken, deren Ton man als Welle im Nebel sieht. Bambusflöte, Stille dazwischen. |
| **Eigene Bewegung und Spielidee** | Gleiten auf dem Klang: Eine geschlagene Glocke trägt einen für einige Sekunden. Rätsel aus Tonhöhen und Echo. |
| **Problem und Aufhänger** | Die größte Glocke schweigt. Wer sie läutet, weckt jemanden, der darum gebeten hat, schlafen zu dürfen. |
| **Wahrzeichen** | Der fünfstöckige Turm auf der höchsten Nadel, nachts von innen erleuchtet. |
| **Leistung** | Günstig: wenig Boden, das Wolkenmeer verdeckt alles unten. Der dichte Nebel muss auf schwachen Geräten durch eine einfache Fläche ersetzt werden. |
| **Vorhandene Generatoren** | `city_gorge.py` (schwebende Inseln, Felsnadeln), `city_towers.py` (gestufte Türme), Kitesail aus dem Spiel |

### 5. Windkliff: Küste mit Wind und Salz

Weiße Häuser mit blauen Dächern an der Steilküste, rosa Salzbecken, bunte Segelmühlen und ein Leuchtturm auf einer Kreidenadel. Alles hier wird vom Wind bewegt.

![Weit: Salzgärten und Hafen am Mittag.](welten/salzwind_weit.jpg)
*Weit: Salzgärten und Hafen am Mittag.*

![Nah: Der Hafen, kurz bevor der Sturm kommt.](welten/salzwind_nah.jpg)
*Nah: Der Hafen, kurz bevor der Sturm kommt.*

![Materialtafel Windkliff](welten/tafel_salzwind.jpg)
*Materialtafel, von links: Kalkputz, blaue Ziegel, Kreide, Segeltuch, Stegholz, Salz*

|  |  |
|---|---|
| **Farben** | Kalkweiß `#f4f1ea`, Dachblau `#2f6f9f`, Sole `#ee9fa8`, flaches Meer `#35a0a0`, Segelrot `#d8492f` |
| **Material** | Kreide, Kalkputz, Segeltuch, geteertes Holz, Salz |
| **Bauweise** | Kleine gekalkte Häuser in Reihen, Segelmühlen mit acht Tüchern, Stege auf Pfählen. |
| **Pflanzen** | Strandnelken, Salbei, Dünengras, niedrige Büsche, die sich alle in eine Richtung neigen. |
| **Bewohner** | Salzbauern, Segelmacherinnen, Lotsen, Fischer. |
| **Wesen** | Möwen, Schafe, Windrochen, Strandkrabben, Sturmgeister. |
| **Klang** | Tuch, das schlägt, Brandung, Möwen. Akkordeon und Fass-Trommeln. |
| **Eigene Bewegung und Spielidee** | Segeln und Windbahnen: sichtbare Böen, in die man springt. Wer Segel an den Mühlen setzt, ändert den Wind für alle. |
| **Problem und Aufhänger** | Der Wind dreht seit Wochen immer zur selben Stunde. Jemand draußen zieht daran. |
| **Wahrzeichen** | Der blau-weiße Leuchtturm. |
| **Leistung** | Wasser und Fernsicht kosten am meisten. Wellen nur in der Nähe echt, Häuser in wenigen Grundformen, Tücher ohne eigene Berechnung auf dem Handy. |
| **Vorhandene Generatoren** | `city_shore.py` (Ufer), `city_quarter.py` (Häuser), `city_props.py` (Boote, Stege, Kisten), Wasser aus dem Spiel |

### 6. Skarheim am Glasfjord: Eis und Nordlicht

Langhäuser mit geschwungenen Firsten an einem gefrorenen Fjord. Draußen ist es blau und still, drinnen brennt das Feuer. Der Unterschied zwischen beidem ist das Spiel.

![Weit: Nacht mit Nordlicht über dem Fjord.](welten/eisfjord_weit.jpg)
*Weit: Nacht mit Nordlicht über dem Fjord.*

![Nah: Morgensonne am Eisbogen, der Schlitten ist bereit.](welten/eisfjord_nah.jpg)
*Nah: Morgensonne am Eisbogen, der Schlitten ist bereit.*

![Materialtafel Skarheim am Glasfjord](welten/tafel_eisfjord.jpg)
*Materialtafel, von links: geteertes Holz, Schnee, klares Eis, Torfdach, Fell, Eisen*

|  |  |
|---|---|
| **Farben** | Schnee `#dfe9f5`, altes Eis `#7fbddb`, geteertes Holz `#4f3a2a`, Herdfeuer `#ffa84a`, Nordlicht `#4fd0a0` |
| **Material** | Geteertes Holz, Schnee, klares Eis, Fell, Eisen |
| **Bauweise** | Langhäuser mit Drachenköpfen am Giebel, Bootshäuser, Steinsetzungen, Brücken aus Eis. |
| **Pflanzen** | Verschneite Fichten, Flechten, Wollgras im kurzen Sommer. |
| **Bewohner** | Fischerinnen, Schlittenführer, Erzähler, Schiffbauer. |
| **Wesen** | Rentiere, Wölfe, Schneefüchse, Eisriesen, die nur langsam sind. |
| **Klang** | Knacken im Eis, Wind, sonst nichts. Tiefe Stimmen, Rahmentrommel, Knochenflöte. |
| **Eigene Bewegung und Spielidee** | Wärme als Kreis: Feuer, Laternen und Freunde halten einen warm. Schlittenfahrt und Schlittern auf dem Eis. |
| **Problem und Aufhänger** | Im Eis stehen Schiffe, deren Mannschaft noch winkt. Die Dorfbewohner streiten, ob man sie auftauen darf. |
| **Wahrzeichen** | Die Glasnadel, ein blauer Eisfelsen, in dem ein Licht brennt. |
| **Leistung** | Günstig: wenige Materialien, wenig Pflanzen. Schneefall und Nordlicht in einfacher Form für schwache Geräte. |
| **Vorhandene Generatoren** | `city_gorge.py` (Fjordwände), `city_houses.py` (Hausformen), `city_nature.py` (Nadelbäume), Wetter aus dem Spiel |

### 7. Aschgärten: Vulkan mit Gärten

Schwarze Erde ist die beste Erde. Auf Terrassen wachsen Tee und violetter Lein, darüber raucht der Vulkan. Man lebt mit ihm wie mit einem launischen Nachbarn.

![Weit: Nachmittag über dem See, die Glut fließt am Hang.](welten/aschgaerten_weit.jpg)
*Weit: Nachmittag über dem See, die Glut fließt am Hang.*

![Nah: heiße Quellen zwischen Basaltsäulen bei Nacht.](welten/aschgaerten_nah.jpg)
*Nah: heiße Quellen zwischen Basaltsäulen bei Nacht.*

![Materialtafel Aschgärten](welten/tafel_aschgaerten.jpg)
*Materialtafel, von links: Basaltsockel, Ockerputz, rote Ziegel, Aschenboden, Lava, Basaltfels*

|  |  |
|---|---|
| **Farben** | Asche `#37302d`, Ocker `#d8963c`, Glut `#ff5a14`, Tee `#6f8a34`, Lein `#9a6ac0` |
| **Material** | Basaltsäulen, Ockerputz, rote Ziegel, schwarzer Sand, Dampf |
| **Bauweise** | Häuser mit dickem Basaltsockel und ockerfarbenen Giebeln, Tore aus zwei Säulen, Rinnen, die heißes Wasser leiten. |
| **Pflanzen** | Teebüsche, violetter Lein, Farne an warmen Stellen, junge Bäume auf alter Lava. |
| **Bewohner** | Teebäuerinnen, Köhler, Badewärter, Vulkanleser mit langen Stäben. |
| **Wesen** | Glutsalamander, Aschehühner, Widder, ein Lavawurm als Naturgewalt. |
| **Klang** | Tiefes Atmen des Berges, blubberndes Wasser, Holzglocken im Tee. |
| **Eigene Bewegung und Spielidee** | Abgekühlte Lava wird Boden: Wer Wasser umleitet, baut sich Wege. Heiße Luft trägt nach oben. |
| **Problem und Aufhänger** | Der Berg soll beschwichtigt werden. Die Gärtnerinnen glauben, dass er nicht wütend ist, sondern krank. |
| **Wahrzeichen** | Mutter Glut mit ihrer Rauchfahne, aus halb Kharst zu sehen. |
| **Leistung** | Terrassen sind gut zu vereinfachen, weil sich Büsche wiederholen dürfen. Lava leuchtet, darf aber nur wenige echte Lichter setzen. Dampf sparsam. |
| **Vorhandene Generatoren** | `city_gorge.py` (Terrassen), `city_nature.py` (Büsche, Felsen), `city_houses.py`, Lava-Muster aus der Eröffnung |

### 8. Schimmermoor: Sumpf der Riesenpilze

Pilze so hoch wie Häuser, Hütten auf Stelzen, ein Moor, das nachts leuchtet. Hier ist die Naht zwischen den Welten dünn, darum wächst manches, was woandershin gehört.

![Weit: Morgen im Dorf Hutzel, hinten der Alte Hut.](welten/schimmermoor_weit.jpg)
*Weit: Morgen im Dorf Hutzel, hinten der Alte Hut.*

![Nah: Nacht. Die Hüte leuchten, die Fähre wartet.](welten/schimmermoor_nah.jpg)
*Nah: Nacht. Die Hüte leuchten, die Fähre wartet.*

![Materialtafel Schimmermoor](welten/tafel_schimmermoor.jpg)
*Materialtafel, von links: Pilzstiel, Pilzhut, Leuchthut, Strohdach, Stegholz, Torf*

|  |  |
|---|---|
| **Farben** | Fliegenpilz `#b8432c`, Bernstein `#d08a3a`, Leuchten `#3fe8d0`, Moos `#5f7a36`, Torf `#4a3d2c` |
| **Material** | Pilzfleisch, Stroh, graues Holz, Torf, Seerosen |
| **Bauweise** | Runde Hütten mit schiefen Strohhüten auf Stelzen, Stege, Leitern an Pilzstämmen. |
| **Pflanzen** | Riesenpilze, Mangroven mit Bartmoos, Schilf, Seerosen. |
| **Bewohner** | Moorleute, Pilzbrauer, Fährfrauen, eine Apothekerin, die fast alles heilt. |
| **Wesen** | Riesenfrösche, Libellen zum Reiten, Irrlichter, Schlammschildkröten mit Häusern auf dem Rücken. |
| **Klang** | Frösche im Kanon, Blubbern, Mundharmonika. Nachts singt das Leuchten leise mit. |
| **Eigene Bewegung und Spielidee** | Pilzhüte federn, und ihre Sporen verwandeln kurz: klein werden, schweben, im Dunkeln sehen. Kahnfahrt. |
| **Problem und Aufhänger** | Die Pilze wachsen dort am besten, wo Menschen etwas vergessen haben. Das Dorf ist sehr freundlich und weiß nicht mehr, warum. |
| **Wahrzeichen** | Der Alte Hut, ein Pilz von 46 m Höhe mit drei Häusern am Stiel. |
| **Leistung** | Wenige große Formen, also günstig. Dunst und viele kleine Leuchtpunkte begrenzen, Spiegelung im Wasser nur auf starken Geräten. |
| **Vorhandene Generatoren** | `sdf.py` (weiche Formen der Pilze), `city_nature.py` (Bäume, Schilf), `city_props.py` (Stege) |

### 9. Ebbstadt: Ruine zwischen Ebbe und Flut

Eine Stadt, die sechs Stunden dem Land gehört und sechs Stunden dem Meer. Dieselben Straßen, einmal zu Fuß, einmal tauchend.

![Weit: Ebbe am frühen Morgen, der Weg liegt frei.](welten/ebbstadt_weit.jpg)
*Weit: Ebbe am frühen Morgen, der Weg liegt frei.*

![Nah: dieselbe Straße bei Flut.](welten/ebbstadt_nah.jpg)
*Nah: dieselbe Straße bei Flut.*

![Materialtafel Ebbstadt](welten/tafel_ebbstadt.jpg)
*Materialtafel, von links: Muschelkalk, blaues Mosaik, goldenes Mosaik, Perlmutt, Koralle, nasser Sand*

|  |  |
|---|---|
| **Farben** | Muschelkalk `#ece3d2`, Mosaik `#1f6f8c`, Koralle `#d85a4a`, Tiefe `#1fa8a0`, nasser Sand `#c0a67e` |
| **Material** | Muschelkalk, Mosaik, nasser Sand, Korallen, Perlmutt |
| **Bauweise** | Kuppeln, Bogengänge, schlanke Türme, alles angefressen vom Salz. Unter der Wasserlinie wächst es weiter. |
| **Pflanzen** | Seetang, Seegras, Korallen in drei Farben. |
| **Bewohner** | Perlentaucherinnen, Muschelsammler, Gestrandete aus anderen Welten, die nicht zurückwollen. |
| **Wesen** | Fischschwärme, Rochen, Riesenkraken, Glockenquallen. |
| **Klang** | Bei Ebbe Möwen und Tropfen, bei Flut Gluckern, ferne Wale und eine Glocke unter Wasser. |
| **Eigene Bewegung und Spielidee** | Die Gezeit wechselt alle 20 Minuten. Türen, die bei Ebbe zu hoch liegen, erreicht man bei Flut schwimmend. |
| **Problem und Aufhänger** | Die Gestrandeten sollen nach Hause geschickt werden. Sie haben hier aber längst ein Zuhause. |
| **Wahrzeichen** | Die große Mosaikkuppel, bei Flut ragt nur sie heraus. |
| **Leistung** | Zwei Zustände derselben Stadt sparen Modelle. Unter Wasser endet die Sicht bei 40 m, das hilft. Lichtspiele am Grund als bewegtes Bild. |
| **Vorhandene Generatoren** | `city_lib.py` und `city_places.py` (Bögen, Kuppeln), `city_shore.py`, Wasser und Ventilrätsel aus Kapitel 4 |

### 10. Sarhim: Marktstadt in der Wüste

Eine Stadt aus Lehm und blauen Kacheln am Rand der Wüste. Tagsüber lebt man unter bunten Tüchern, abends auf den Dächern.

![Weit: Abend auf der Dachterrasse, hinten das Tor der vierzig Winde.](welten/sarhim_weit.jpg)
*Weit: Abend auf der Dachterrasse, hinten das Tor der vierzig Winde.*

![Nah: Basar am Mittag unter Sonnensegeln.](welten/sarhim_nah.jpg)
*Nah: Basar am Mittag unter Sonnensegeln.*

![Materialtafel Sarhim](welten/tafel_sarhim.jpg)
*Materialtafel, von links: Lehm, blaue Kacheln, Teppich, Sonnensegel, Holzgitter, Ton*

|  |  |
|---|---|
| **Farben** | Lehm `#d9b483`, Kachelblau `#1f5f9c`, Teppichrot `#d8301e`, Safran `#f0b428`, blauer Schatten `#5a4a7a` |
| **Material** | Lehm, glasierte Kacheln, Tuch, Teppich, gebrannter Ton, Messing |
| **Bauweise** | Weiche Lehmkanten, Kuppeln mit Sternmuster, Windtürme, Balkenköpfe in der Wand, Dachterrassen als zweite Straße. |
| **Pflanzen** | Dattelpalmen, Granatapfel im Hof, Dornbüsche. |
| **Bewohner** | Händlerinnen, Teppichknüpfer, Sternkundige, Karawanenführer, Teeverkäufer. |
| **Wesen** | Kamele, Sandfüchse, Falken, Geister, die nur reden wollen. |
| **Klang** | Stimmengewirr, Messing, Laute und Handtrommel. Nachts der Wind im großen Tor. |
| **Eigene Bewegung und Spielidee** | Dachläufe und Sandsegler. Man kann mit Verstorbenen sprechen und in ihrem Namen etwas zu Ende bringen. |
| **Problem und Aufhänger** | Auf dem Basar wird Erinnerung verkauft. Jemand hat Junos Kindheit im Angebot. |
| **Wahrzeichen** | Das Tor der vierzig Winde, das bei Wind singt. |
| **Leistung** | Dichte Gassen begrenzen die Sicht. Viele Menschen und Tücher sind die Last: Menge der Passanten nach Gerät staffeln. |
| **Vorhandene Generatoren** | `city_quarter.py` (Häuser), `city_fill.py` und `city_life.py` (Marktleben), `cloth.py`, Kletterwege aus Meridian |

### 11. Sonnenkai: moderne Stadt von heute

Der helle Süden von Meridian: Straßenbahn, Cafés, Balkone voller Pflanzen, Segelboote, dahinter Türme und Hafenkräne. Eine Stadt, in der man Urlaub machen möchte.

![Weit: Vormittag von einer Dachterrasse.](welten/sonnenkai_weit.jpg)
*Weit: Vormittag von einer Dachterrasse.*

![Nah: Café am Kai an einem Sommerabend.](welten/sonnenkai_nah.jpg)
*Nah: Café am Kai an einem Sommerabend.*

![Materialtafel Sonnenkai](welten/tafel_sonnenkai.jpg)
*Materialtafel, von links: heller Beton, Kaimauer, Ziegelfassade, Putzfassade, Glas, Rasen*

|  |  |
|---|---|
| **Farben** | heller Putz `#efe9dd`, Koralle `#d8826a`, Hafenblau `#2f6fa8`, Platanen `#6f9a3c`, Abendlicht `#f0c060` |
| **Material** | Putz, Ziegel, Glas, Holzdeck, heller Naturstein |
| **Bauweise** | Mittelhohe Häuser mit Läden im Erdgeschoss und Dachgärten, einzelne Türme aus versetzten Glaskörpern, eine große Schrägseilbrücke. |
| **Pflanzen** | Platanen, Balkonpflanzen, Dachgärten, Rasengleis. |
| **Bewohner** | Studentinnen, Hafenarbeiter, Köche, Straßenmusiker, Familien. |
| **Wesen** | Möwen, Hunde, Tauben, Lieferdrohnen. |
| **Klang** | Straßenbahnglocke, Geschirr, Wellen am Kai, Musik aus offenen Fenstern. |
| **Eigene Bewegung und Spielidee** | Straßenbahn, Fahrrad, Boot, Rennen am Wasser. Alltagsaufträge vom Umzug bis zum Straßenfest. |
| **Problem und Aufhänger** | Hier merkt kaum jemand etwas von den anderen Welten. Bis das erste Schiff einläuft, das aus keiner bekannten See kommt. |
| **Wahrzeichen** | Die Sonnenbrücke mit ihren zwei weißen Pylonen. |
| **Leistung** | Wie Meridian. Glas ohne echte Spiegelung auf schwachen Geräten, Verkehr aus dem Bestand. |
| **Vorhandene Generatoren** | Fast alles: `city_quarter.py`, `city_towers.py`, `city_streets.py`, `city_props2.py rail`, `vehicles_traffic.py`, `people.py` |

### 12. Untermarkt: Cyberpunk in Etagen

Eine Stadt in drei Etagen. Unten Regen, Garküchen und Leuchttafeln, oben Gärten in der Sonne. Nicht düster als Selbstzweck: Unten ist es laut, bunt und es riecht nach Essen.

![Weit: Sonnenaufgang in den Dachgärten, hinten der Halm.](welten/untermarkt_weit.jpg)
*Weit: Sonnenaufgang in den Dachgärten, hinten der Halm.*

![Nah: der Markt ganz unten bei Regen.](welten/untermarkt_nah.jpg)
*Nah: der Markt ganz unten bei Regen.*

![Materialtafel Untermarkt](welten/tafel_untermarkt.jpg)
*Materialtafel, von links: nasse Straße, Rost, dunkles Blech, Plane, weißer Lack, altes Holz*

|  |  |
|---|---|
| **Farben** | Leuchtrosa `#ff3c8c`, Leuchtblau `#38e0ff`, Garküche `#ffb030`, nasser Beton `#34363e`, Dachgarten `#5f9a3a` |
| **Material** | Nasser Beton, Blech, Planen, Leuchtröhren, Gewächshausglas |
| **Bauweise** | Türme aus gestapelten Kästen mit Rohren, Galerien und Stegen. Schilder mit erfundenen Zeichen. |
| **Pflanzen** | Gemüsebeete und Obstbäume auf den Dächern, Efeu, unten Pilze unter Lampen. |
| **Bewohner** | Köchinnen, Umgeschriebene mit ausgetauschten Körperteilen, Gärtner, Kuriere. |
| **Wesen** | Straßenkatzen, Reparaturspinnen, Werbegeister, die einen beim Namen rufen. |
| **Klang** | Regen auf Blech, brutzelndes Öl, Bass aus Kellern. Oben Bienen. |
| **Eigene Bewegung und Spielidee** | Seilzüge zwischen den Etagen, Motorrad, Körperteile leihen: für zehn Minuten längere Beine. |
| **Problem und Aufhänger** | Jemand hat sich Junos Körperdaten liefern lassen. Eine zweite Kurierin ist schneller. |
| **Wahrzeichen** | Der Halm, ein Turm, der sich im Wind wiegt. |
| **Leistung** | Die teuerste Region: viele Lichter, Regen, Spiegelung. Leuchttafeln als Bild mit wenigen echten Lampen, Pfützen spiegeln nur auf starken Geräten, 300 × 300 m als Obergrenze. |
| **Vorhandene Generatoren** | `city_works.py`, `city_towers.py`, `city_props2.py`, `vehicles_flyers.py`, Regen und Schilder aus dem Spiel |

## Leistung, ehrlich eingeordnet

Die Bilder sind mit Strahlverfolgung gerechnet, etwa eine Minute je Bild. Sie zeigen Stimmung und Aufbau, nicht das, was in Echtzeit auf dem Handy läuft. In den weiten Bildern sind bis zu 60 Millionen Dreiecke sichtbar. Für das Spiel gilt weiter die Budgettabelle in [ASSET_PRODUCTION_PIPELINE.md](ASSET_PRODUCTION_PIPELINE.md). Die Hinweise zur Leistung oben sind Erfahrungswerte, für keine Region wurde etwas gemessen.

Übernehmen lassen sich Farben, Umrisse, Maße, Aufteilung und viele Bauformeln, denn auch die Bilder entstehen aus Formeln in Metern.

## Vorschlag zur Reihenfolge

1. **Harrenmark**, beginnend mit Mühle, Wiesenweg und Poststation. Sie dienen zugleich dem neuen Spielbeginn.
2. **Tiefenhall.** Größter Gegensatz zur Wiese, Sicht durch Wände begrenzt, passt zum ersten Gruppenverlies.
3. **Untermarkt** in Corrow, wenn beide Fantasy-Regionen abgenommen sind.
4. **Windkliff**, danach Ebbstadt, weil beide das Meer brauchen.

Das weicht an einer Stelle vom Plan weiter oben ab: Dort steht Untermarkt an zweiter Stelle. Mein Grund: Nach einer Stadt am Anfang sollte Fantasy erst einmal zwei starke Orte bekommen. **Das ist deine Entscheidung.**

## Was du entscheiden musst

1. Die Post als Band zwischen allen Welten gefällt mir.
2. In Fantasy-Welten ist der Anzug nur Kleidung.
3. Welche drei bis vier Regionen sollen als Nächstes vertieft werden?
4. Reihenfolge wie oben oder Untermarkt an zweiter Stelle?

<!-- Regionen: Ende -->
