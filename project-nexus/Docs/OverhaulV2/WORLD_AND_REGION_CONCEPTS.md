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

# Das Multiversum: Urteil, zwölf Universen, gemeinsame Szenen

Stand: Vorschlag zur Entscheidung. Namen sind Arbeitstitel. **Nichts davon ist gebaut.** Bilder zum Durchblättern und Ankreuzen: [welten/uebersicht.html](welten/uebersicht.html). Alle Bilder sind Entwürfe: Konzeptbilder aus eigenem Code (`Tools/vista`), mit dem Wort „Entwurf“ im Bild unten rechts. Schnell vergleichen: [alle Welten auf einem Bogen](welten/bogen_universen.jpg), [die Bildsprachen nebeneinander](welten/bogen_bildsprachen.jpg).

## Urteil über die zwölf Regionen

Die zwölf Regionen sind als Landschaften stark, aber als Multiversum zu eng. Zehn davon sind Fantasy oder grenzen daran, zwei sind Städte. Sie unterscheiden sich in Wetter, Baustoff und Kultur. Sie unterscheiden sich kaum darin, **was dort überhaupt gilt**: Überall fällt man nach unten, überall ist ein Stein ein Stein, fast überall leben Menschen in Häusern.

| Region | Einordnung | Was dort grundsätzlich anders ist | Folgerung |
|---|---|---|---|
| Harrenmark | Fantasy | Eide wirken. Sonst vertraute Welt | bleibt: bester ruhiger Anfang |
| Flüsterforst | Fantasy | Größe der Bäume | bleibt: Gegenstück zur Wiese |
| Tiefenhall | Fantasy mit Dampf | Stein erinnert sich an seine Last | bleibt: erstes Gruppenverlies |
| Hohenklang | Fantasy | Klang trägt, leicht veränderte Schwere | bleibt: Brücke zu Hallgrund |
| Windkliff | Seefahrt, fantasynah | Gezeiten nach Uhr | bleibt: Schiffe für Reisen |
| Skarheim | Fantasy | Kälte, sonst vertraut | später: am leichtesten entbehrlich |
| Aschgärten | Fantasy | fließendes Gestein | bleibt: stärkstes Bild für Zerstörung und Wachstum |
| Schimmermoor | Grenzland | zwei Welten zugleich, die Naht ist sichtbar | wird wichtiger: Muster für jede Begegnung von Welten |
| Ebbstadt | Seefahrt, versunken | Meer kommt und geht | bleibt: Tor nach Thalm |
| Sarhim | Wüste, Orient | Glas speichert Stimmen | bleibt, mit Vorsicht vor Klischees |
| Sonnenkai | Stadt von heute | nichts, bewusst normal | bleibt: Heimat und Vergleichsmaß |
| Untermarkt | Stadt der Zukunft | Körper sind umschreibbar | bleibt: Gegenstück zum Sonnenkai |

**Was fehlt:**

- **Welten aus einer anderen Form:** nichts ist geometrisch, gesetzt oder abstrakt.
- **Welten, die selbst leben oder arbeiten:** nichts organisches Inneres, nichts Mechanisches als Ganzes.
- **Andere Naturgesetze:** Schwere, Zeit, Stoff und Größe sind überall gleich. Genau das macht ein Multiversum aber spürbar.
- **Bewohner, die keine Menschen sind:** Fast alle Regionen gehören Menschen, Elfen oder Zwergen.
- **Weltraum und kleine Himmelskörper:** Halde Neun steht nur in der Tabelle.
- **Orte, an denen die Welten aufeinandertreffen.** Bisher gab es das nur im Schimmermoor. Dafür sind die gemeinsamen Szenen weiter unten.

**Eine Regel aus meinem ersten Entwurf passt nicht mehr und ist geändert.** Dort stand, dass Technik in Fantasy-Welten nicht funktioniert und der Anzug dort nur Kleidung ist. Das würde Figuren auf ihr Herkunftsgenre festlegen. Neu gilt: **Jede Fähigkeit und jede Ausrüstung funktioniert überall. Das Gesetz einer Welt verändert, wie sie wirkt und was sie kostet, aber es verbietet sie nicht.**

## Gesetze

**Wie Gesetze reisen.** Jedes Wesen bringt seine Eigenart mit, jeder Ort sein Gesetz. Treffen beide aufeinander, gewinnt niemand, sondern es entsteht etwas Drittes. Ein Kuller auf Harrenmarks Wiese rollt weiter als alle anderen, wird aber vom Gras gebremst. Ein Ritter in Schwungland kann seinen Schild nicht mehr halten, dafür wirft der Schild jeden Schlag zurück.

| Begegnung | Was entsteht |
|---|---|
| Tangra trifft Hallgrund | Töne bekommen Kanten. Ein Akkord wird zu einem Körper, den man aufheben kann. |
| Setzland trifft Ahm | Blöcke wachsen zu. Wer baut, muss schneller sein als die Heilung. |
| Quer trifft Thalm | Ein Meer, das an der Decke liegt. Boote fahren kopfüber über die Stadt. |
| Leihland trifft Gangwerk | Man leiht einem Rad die Leichtigkeit einer Feder, und ein ganzer Berg beginnt sich zu drehen. |
| Jahrland trifft Aschgärten | Links glüht der Berg, rechts steht auf demselben Hang ein Wald. |
| Sternsaat trifft Meridian | Über dem Hafen geht ein Stern auf, der nur der Stadt gehört. Nachts ist es hell, und die Schatten zeigen in die falsche Richtung. |

## Zwölf weitere Universen

Sie unterscheiden sich in der Art, nicht im Wetter. Jedes hat ein Gesetz, das man in einem Satz sagen kann.

Drei dieser Universen sind Vorschläge, die mir so aus keinem Spiel bekannt sind: **Jahrland**, **Leihland** und **Hallgrund**. Das ist eine Selbsteinschätzung, keine Recherche. Einzelne Zutaten gibt es natürlich, zum Beispiel Rätsel mit zwei Zeiten oder Spiele mit Klang. Neu ist, dass die Zutat der Boden ist, auf dem man steht.

Die Vision verlangt, dass eine neue große Welt auf mindestens drei von fünf Achsen von jeder fertigen abweicht. Ich habe die zwölf daran gemessen. **Vier schaffen es nicht:** Tangra, Setzland und Jahrland weichen auf zwei Achsen ab, Quer nur auf einer. Bei Quer ist das Absicht, denn dort soll man die eine fremde Sache sofort begreifen. Diese vier taugen deshalb eher als kleine Orte, als Prüfungen oder als Nachbar einer vertrauten Welt. Setzland empfehle ich trotzdem früh, weil Bauen dort schon mit vorhandener Technik beginnt.

| Universum | Boden | Maß | Stoff | Zeit | Bewohner | Achsen |
|---|---|---|---|---|---|---|
| Tangra | wie vertraut | wie vertraut | Körper, die sich gegenseitig halten | wie vertraut | ohne Vorderseite | 2 |
| Setzland | wie vertraut | wie vertraut | gelegt, nichts verschwindet | wie vertraut | zusammengesetzt | 2 |
| Schwungland | gibt keinen Halt | wie vertraut | Lack und Filz | wie vertraut | rollende Kugeln | 3 |
| Ahm | gewölbt, bewegt sich | wie vertraut | Perlmutt und Haut | im Puls | weich, ohne Gesicht | 4 |
| Thalm | keiner nötig, man schwimmt | wie vertraut | Wasser, Luft als Insel | wie vertraut | durchsichtig | 3 |
| Gangwerk | wie vertraut | Räder wie Berge | wie vertraut | läuft nur, wenn aufgezogen | Uhrwerke | 3 |
| Sternsaat | rund, mehrere | Sterne von 20 m, Wesen von 40 m | wie vertraut | wie vertraut | Säer | 3 |
| Quer | Wand und Decke | wie vertraut | wie vertraut | wie vertraut | wie vertraut | 1 |
| Satzung | wechselt je Bezirk | wechselt je Bezirk | wechselt je Bezirk | wie vertraut | wie vertraut | 3 |
| Jahrland | wie vertraut | wie vertraut | wie vertraut | ist ein Ort | ein Mensch in jedem Alter zugleich | 2 |
| Leihland | wie vertraut | Federn wie Türme | Eigenschaften getauscht | wie vertraut | ohne Farbe | 3 |
| Hallgrund | vergeht mit dem Ton | wie vertraut | Klang | solange es klingt | Ringe | 4 |

| Nr. | Universum | Art | Gesetz | Sorte des Gesetzes | Aufwand |
|---|---|---|---|---|---|
| 1 | Tangra | geometrisch | Was zusammenpasst, gehört zusammen. | matter | M |
| 2 | Setzland | aus Blöcken gebaut | Nichts verschwindet, alles wird umgesetzt. | matter | L |
| 3 | Schwungland | abstrakt und verspielt | Schwung geht nie verloren. | fehlt: Bewegung (Reibung, Schwung) | M |
| 4 | Ahm | organisch, im Inneren eines Lebewesens | Alles folgt dem Puls. | time, matter | L |
| 5 | Thalm | unter Wasser | Nur Lebendes gibt Licht. | gravity, fehlt: Umgebung (Wasser, Luft, Licht) | XL |
| 6 | Gangwerk | mechanisch | Jede Bewegung bewegt etwas anderes. | time | L |
| 7 | Sternsaat | kosmisch | Jeder Körper zieht an. | gravity, scale | L |
| 8 | Quer | andere Schwerkraft | Schwere fließt. | gravity | XL |
| 9 | Satzung | veränderliche Naturgesetze | Gesetze sind geschrieben, also kann man sie ändern. | alle, umschaltbar | L |
| 10 | Jahrland | Zeit ist ein Ort | Ein Schritt nach Osten ist ein Jahr. | time, abhängig vom Ort | L |
| 11 | Leihland | Eigenschaften sind Waren | Was ein Ding kann, lässt sich ausleihen. | matter, je Ding statt je Welt | XL |
| 12 | Hallgrund | Stoff ist Klang | Was klingt, ist fest. Was verstummt, vergeht. | matter, time | L |

**Für die Technik:** Der Bereich Welten-Architektur kennt fünf Sorten von Gesetzen (gravity, time, matter, magic, scale). Für diese zwölf fehlen zwei: **Bewegung** (Reibung und Schwung) und **Umgebung** (Wasser, Luft, wer Licht geben darf). Zwei Universen brauchen außerdem Gesetze, die nicht für die ganze Welt gelten, sondern je Ort (Jahrland) oder je Ding (Leihland).

### 1. Tangra: geometrisch

Ein Tal aus großen Körpern: Prismen als Türme, ein halb versunkener Zwölfflächner als Berg. Farbige Glasflächen werfen farbige Schatten.

![Abend im Tal der Körper. Vorne ein Wanderer von 1,8 m, rechts neben ihm drei Kanter.](welten/u_tangra.jpg)
*Abend im Tal der Körper. Vorne ein Wanderer von 1,8 m, rechts neben ihm drei Kanter.*

|  |  |
|---|---|
| **Gesetz** | Was zusammenpasst, gehört zusammen. Berühren sich zwei gleiche Flächen, halten sie fest. Ungleiche stoßen sich ab. Deshalb schweben hier Körper, ohne dass etwas sie trägt. |
| **Farben** | Aprikose `#ed7350`, Petrol `#245c6b`, Kreide `#f5e6c7`, Ocker `#edb352`, Messing `#e0b050` |
| **Stoffe** | Kreide, matter Putz, eingelegtes Messing, farbiges Glas. Jede Kante ist gebrochen und abgenutzt. |
| **Warum es zu Nexus gehört** | Die Körper sind aus greifbarem Stoff, nicht aus Licht. Man könnte sie anfassen, und sie stauben ein wie alles andere. |
| **Bewohner** | **Kanter:** mehrere Körper, die sich gegenseitig in der Luft halten. Ohne Gesicht, nur ein Teil leuchtet. Sie altern, indem Kanten rund werden. |
| **Bauen** | Körper mit gleicher Fläche ansetzen, sie halten sofort. Brücken und Türme ohne Mörtel. |
| **Zerstören** | Man trennt, indem man eine Fläche verdreht. Nichts geht kaputt, es fällt auseinander. |
| **Spielen** | Kippen, Einpassen, mit farbigem Schatten Türen öffnen. |
| **Berührung mit anderen Welten** | In anderen Welten schnappen plötzlich Dinge aneinander, die gleiche Flächen haben: Bücher, Ziegel, Kisten. |
| **Technisches Risiko** | Gering. Klare Formen, wenig Dreiecke. Schwer ist nur, gleiche Flächen zuverlässig zu erkennen. |
| **Aufwand für ein erstes Stück** | M |

### 2. Setzland: aus Blöcken gebaut

Ein ganzes Land, das jemand hingesetzt hat: Hölzer mit Maserung, glasierte Platten als Wiese, Glasblöcke als Fluss. Am Horizont wächst ein Turm, von dem niemand weiß, wie hoch er werden soll.

![Vormittag am Glasfluss. Die Setzlinge bauen eine Brücke, der Wanderer sagt, wo.](welten/u_setzland.jpg)
*Vormittag am Glasfluss. Die Setzlinge bauen eine Brücke, der Wanderer sagt, wo.*

|  |  |
|---|---|
| **Gesetz** | Nichts verschwindet, alles wird umgesetzt. Wer einen Block nimmt, hat ihn. Wer eine Wand einreißt, bekommt jeden Stein zurück. Die Summe der Welt bleibt gleich. |
| **Farben** | Eiche `#c08a50`, Nussbaum `#6b4730`, Ahorn `#e6cda0`, grüne Glasur `#75903d`, blaue Glasur `#2e6b75` |
| **Stoffe** | Eiche, Nussbaum, Ahorn, glasierte Keramik, Glas, Messingdübel. Fugen überall, weil alles wieder abnehmbar ist. |
| **Warum es zu Nexus gehört** | Es sieht aus wie Tischlerarbeit, nicht wie Bildpunkte. Holz altert, Glasur bekommt Sprünge. |
| **Bewohner** | **Setzlinge:** zusammengesetzt, nicht gewachsen. Sie tauschen Teile untereinander und nennen das Freundschaft. |
| **Bauen** | Alles, in Größen von 25 cm bis 2 m. Der Kern des gemeinsamen Bauens. |
| **Zerstören** | Jeder Block lässt sich lösen. Zerstörung heißt: Unordnung, die man aufräumen kann. |
| **Spielen** | Brücken unter Zeitdruck, Wände gegen Angriffe, Bauwerke anderer lesen und ändern. |
| **Berührung mit anderen Welten** | Berührt Setzland eine andere Welt, wird deren Rand in Blöcke zerlegt und lässt sich abtragen und mitnehmen. |
| **Technisches Risiko** | Mittel. Viele Teile gleichzeitig. Die Grundlage für Blöcke (`Core/Voxels.cs`) ist da, Aussehen und Speichern im großen Stil nicht. |
| **Aufwand für ein erstes Stück** | L |

### 3. Schwungland: abstrakt und verspielt

Hügel mit breiten Farbstreifen, lackierte Rinnen, die sich durch die Landschaft winden, Kugeln so groß wie Häuser und Bäume aus Filz.

![Mittag an der großen Rinne. Kuller rollen, der Wanderer rennt mit.](welten/u_schwungland.jpg)
*Mittag an der großen Rinne. Kuller rollen, der Wanderer rennt mit.*

|  |  |
|---|---|
| **Gesetz** | Schwung geht nie verloren. Was rollt, rollt weiter. Was fällt, kommt genauso hoch zurück. Bremsen heißt, den Schwung jemand anderem zu geben. |
| **Farben** | Koralle `#f06652`, Rahm `#faeed6`, Tinte `#1f4075`, Minze `#73c7ad`, Senf `#f7bf4d` |
| **Stoffe** | Lack, Filz, poliertes Messing. |
| **Warum es zu Nexus gehört** | Bunt, aber aus Stoffen, die man kennt. Lack spiegelt den echten Himmel, Filz schluckt Licht. |
| **Bewohner** | **Kuller:** drei Kugeln, die einander nie loslassen. Gegner sind die **Dämpfer**, weiche Klumpen, die Schwung verschlucken und damit wachsen. |
| **Bauen** | Bahnen, Rampen, Schaukeln. Eine gebaute Strecke kann jeder sofort fahren. |
| **Zerstören** | Bahnen lassen sich umlenken. Einen Dämpfer besiegt man, indem man ihm zu viel Schwung gibt. |
| **Spielen** | Rennen, Kettenstöße, Klangbahnen: Jede Kugel klingt beim Aufprall. |
| **Berührung mit anderen Welten** | Eine Straße, an die Schwungland stößt, wird zur Rutschbahn. Autos rollen ohne Motor, Steine springen. |
| **Technisches Risiko** | Mittel. Ohne Reibung fühlt sich Steuerung schnell schlecht an. Zuerst mit einem Körper erproben. |
| **Aufwand für ein erstes Stück** | M |

### 4. Ahm: organisch, im Inneren eines Lebewesens

Eine Halle wie das Innere eines Tieres, das seit tausend Jahren schläft. Perlmutt, dünne Häute und Bernstein, warm und weich, ohne Blut und ohne Ekel.

![Kurz nach dem Herzschlag. Im Hintergrund das Herz, vorne eine Magierin und drei Zehrer.](welten/u_ahm.jpg)
*Kurz nach dem Herzschlag. Im Hintergrund das Herz, vorne eine Magierin und drei Zehrer.*

|  |  |
|---|---|
| **Gesetz** | Alles folgt dem Puls. Alle vierzig Sekunden schlägt das Herz. Dann läuft Licht durch die Rippen, Wände bewegen sich, Durchgänge gehen auf und zu. Wunden heilen von selbst. |
| **Farben** | Perlmutt `#ecd9cf`, warme Haut `#f0a878`, Bernstein `#e09030`, Atemlicht `#90ffc8`, Schatten `#a86a72` |
| **Stoffe** | Perlmutt, durchscheinende Haut, Bernstein, Atemnebel. |
| **Warum es zu Nexus gehört** | Dasselbe Licht, das bei uns durch Blätter fällt, fällt hier durch Häute. |
| **Bewohner** | **Zehrer:** weich, langsam, leben von dem, was der Schläfer abstößt. Sie halten ihn gesund und fürchten nur, dass er aufwacht. |
| **Bauen** | Man pflanzt statt zu bauen: Ein Keim wächst in drei Pulsen zu Wand, Brücke oder Haus. |
| **Zerstören** | Alles wächst wieder zu. Ein Loch bleibt nur so lange offen, wie man es offen hält. |
| **Spielen** | Wege im Takt nehmen, im Blutstrom reisen, dem Schläfer einen Traum geben. |
| **Berührung mit anderen Welten** | Wo Ahm hineinreicht, fangen tote Dinge an zu atmen. Häuser bekommen einen Puls. |
| **Technisches Risiko** | Mittel bis hoch. Durchscheinendes Licht und bewegte Wände sind auf dem Handy teuer. Manche Menschen fühlen sich im Inneren eines Körpers unwohl, deshalb nie Pflicht. |
| **Aufwand für ein erstes Stück** | L |

### 5. Thalm: unter Wasser

Eine Stadt aus Muschelhäusern zwischen Tangwäldern, sechzig Meter tief. Ein Wal, so lang wie eine Straßenbahn, zieht jede Nacht vorbei. Nach ihm stellen alle ihre Uhren.

![Der Tangwald am Rand der Stadt. Vorne ein Taucher, vor den Häusern zwei Glocken und hinter dem Tang ein Wal.](welten/u_thalm.jpg)
*Der Tangwald am Rand der Stadt. Vorne ein Taucher, vor den Häusern zwei Glocken und hinter dem Tang ein Wal.*

|  |  |
|---|---|
| **Gesetz** | Nur Lebendes gibt Licht. Feuer und Lampen gehen aus, es sei denn, jemand trägt sie. Luft ist hier wie bei uns Wasser: Sie sammelt sich in Seen, aber an der Unterseite der Felsen. |
| **Farben** | Tiefe `#1f6f7d`, Tang `#8a8a2c`, Muschel `#ecd9cf`, Lebendlicht `#ffae58`, Koralle `#e87a5a` |
| **Stoffe** | Muschelkalk, Tang, Messing, Koralle. |
| **Warum es zu Nexus gehört** | Echtes Sonnenlicht von oben, dasselbe Messing an Häusern, Lampen und Taucheranzug. |
| **Bewohner** | **Glocken:** klare Wesen, die ihre Lampe im Leib tragen. Wer ihnen ein Licht schenkt, gehört zur Familie. |
| **Bauen** | Riffe züchten, Luftseen umleiten, Seile spannen. |
| **Zerstören** | Druck zerdrückt, was hohl ist. Eine Luftblase ist Werkzeug und Waffe. |
| **Spielen** | Schwimmen in alle Richtungen, sich von Strömungen tragen lassen, Luft als knappes Gut für alle, die sie brauchen. |
| **Berührung mit anderen Welten** | Das Meer stellt sich als Wand in eine Straße und fließt nicht. Man kann hineingehen. |
| **Technisches Risiko** | Hoch. Schwimmen in alle Richtungen betrifft Kamera, Steuerung und jeden Kampf. Das Bild ist dagegen günstig, weil die Sicht kurz ist. |
| **Aufwand für ein erstes Stück** | XL |

### 6. Gangwerk: mechanisch

Ein grünes Tal, durch das Räder ragen, groß wie Berge und älter als das Gras darauf. Bäume öffnen ihr Kupferlaub, wenn die Sonnenlampe vorbeifährt.

![Später Nachmittag. Über dem Tal hängt die Sonnenlampe an ihrer Schiene.](welten/u_gangwerk.jpg)
*Später Nachmittag. Über dem Tal hängt die Sonnenlampe an ihrer Schiene.*

|  |  |
|---|---|
| **Gesetz** | Jede Bewegung bewegt etwas anderes. Wer hier ein Rad dreht, dreht irgendwo ein zweites. Nichts bewegt sich von allein, auch die Sonne nicht: Sie ist eine Lampe auf einer Schiene, und jemand muss sie aufziehen. |
| **Farben** | alte Bronze `#9a7448`, Grünspan `#4f8070`, Kupfer `#c27a4a`, Wiese `#6f7a3c`, Lampenlicht `#ffd08a` |
| **Stoffe** | Bronze mit Grünspan, Kupfer, Porzellan, Moos. |
| **Warum es zu Nexus gehört** | Es rostet, es ist überwachsen, es steht im Regen. Keine glänzende Maschine, sondern eine Landschaft. |
| **Bewohner** | **Aufzieher:** hohe Gestalten mit einem Schlüssel im Rücken, den sie selbst nicht erreichen. Sie leben davon, dass jemand sie aufzieht. |
| **Bauen** | Räder, Wellen, Seile verbinden. Was man baut, treibt etwas an. |
| **Zerstören** | Ein blockiertes Rad hält ein halbes Tal an. Das ist oft der bessere Kampf. |
| **Spielen** | Zeit anhalten, indem man das Werk anhält. Den Tag verlängern. |
| **Berührung mit anderen Welten** | In anderen Welten koppeln sich Dinge: Eine Tür in Meridian öffnet sich nur, wenn in Harrenmark die Mühle läuft. |
| **Technisches Risiko** | Mittel. Gekoppelte Bewegung ist gut berechenbar, muss im Netz aber für alle gleich laufen. |
| **Aufwand für ein erstes Stück** | L |

### 7. Sternsaat: kosmisch

Kleine Sterne mit Wäldern und einzelnen Häusern, beleuchtet von einer jungen Sonne. Eine Gestalt, vierzig Meter groß, sät neue.

![Nacht im Garten der Sterne. Rechts die Säerin, in der Mitte ein Stern, der erst seit gestern brennt.](welten/u_sternsaat.jpg)
*Nacht im Garten der Sterne. Rechts die Säerin, in der Mitte ein Stern, der erst seit gestern brennt.*

|  |  |
|---|---|
| **Gesetz** | Jeder Körper zieht an. Alles, was größer ist als ein Haus, hat eine eigene Schwere. Man steht rundherum auf kleinen Sternen, und wer weit genug springt, landet auf dem nächsten. |
| **Farben** | Nacht `#0a1030`, junger Stern `#ffc27a`, Moos `#6f8a3c`, rote Erde `#b06a50`, Kometeneis `#9fe0ff` |
| **Stoffe** | Moos, Erde, dunkles Glas, Sternenstaub. |
| **Warum es zu Nexus gehört** | Das Kosmische ist hier Gartenarbeit. Erde, Bäume, eine Bank. |
| **Bewohner** | **Säer:** wenige, sehr groß, sehr geduldig. Auf den kleinen Sternen leben Leute, die ihre Ruhe wollen. |
| **Bauen** | Einen Stern anlegen: Kern, Boden, Wasser, Leben. Das ist die eigene Welt eines Spielers. |
| **Zerstören** | Ein Stern kann verglühen, zusammenstoßen oder verschenkt werden. Nur mit Erlaubnis des Besitzers und immer mit einem Weg zurück. |
| **Spielen** | Von Stern zu Stern springen, Kometen reiten, Bahnen verändern. |
| **Berührung mit anderen Welten** | Fällt ein Samen in eine andere Welt, bekommt ein Hügel dort eigene Schwere. Man kann um ihn herumlaufen. |
| **Technisches Risiko** | Mittel bis hoch. Laufen auf Kugeln betrifft Kamera, Wegsuche und Kampf. Klein und gut zu laden. |
| **Aufwand für ein erstes Stück** | L |

### 8. Quer: andere Schwerkraft

Eine Schlucht, deren Wände Wiesen sind. Häuser stehen links und rechts quer in der Luft, ein Fluss springt in der Mitte von einer Seite zur anderen, und niemand findet das seltsam.

![Vormittag in der Schlucht. Unten zwei Besucher auf gewöhnlichem Boden, an beiden Wänden die Nachbarn.](welten/u_quer.jpg)
*Vormittag in der Schlucht. Unten zwei Besucher auf gewöhnlichem Boden, an beiden Wänden die Nachbarn.*

|  |  |
|---|---|
| **Gesetz** | Schwere fließt. Sie hat ein Bett, Ufer und Strömung wie ein Fluss. Wo sie an der Wand entlangfließt, ist die Wand der Boden. Wer den Strom verlässt, fällt gewöhnlich. |
| **Farben** | Sandstein `#b89a78`, Wandwiese `#6f8a3a`, Querfluss `#bfe4e8`, Ziegel `#9c5338`, Himmelsstreif `#7fa6c8` |
| **Stoffe** | Sandstein, Holz, Ziegel, Wasser: absichtlich ganz gewöhnlich, damit nur die Richtung fremd ist. |
| **Warum es zu Nexus gehört** | Vertraute Häuser, vertrautes Licht. Eine einzige Sache ist anders, deshalb versteht man sie sofort. |
| **Bewohner** | **Querläufer:** Menschen und andere, die Schwere lesen wie Seeleute den Wind. |
| **Bauen** | Wehre und Rinnen für Schwere. Man leitet sie in eine Höhle und kann dort an der Decke wohnen. |
| **Zerstören** | Ein gebrochenes Wehr lässt einen ganzen Hang kippen. |
| **Spielen** | Seitwärts fallen, auf der Strömung segeln, Gegner aus dem Strom drängen. |
| **Berührung mit anderen Welten** | Läuft Schwere über, wird in einer fremden Straße die Hauswand zum Gehweg. |
| **Technisches Risiko** | Hoch. Wechselnde Richtung nach unten betrifft Bewegung, Kamera und Übelkeit. Zuerst in einem kleinen Raum erproben. |
| **Aufwand für ein erstes Stück** | XL |

### 9. Satzung: veränderliche Naturgesetze

Ein rundes Land wie ein aufgeschnittener Kuchen, mit goldenen Grenzen, Gesetzessteinen und einer achtzig Meter breiten Waage.

![Blick vom Hügel auf vier der sechs Bezirke. Rechts steigt der Schnee, links schweben die Steine.](welten/u_satzung.jpg)
*Blick vom Hügel auf vier der sechs Bezirke. Rechts steigt der Schnee, links schweben die Steine.*

|  |  |
|---|---|
| **Gesetz** | Gesetze sind geschrieben, also kann man sie ändern. Sechs Bezirke, in jedem gilt etwas anderes: Schnee fällt nach oben, Steine schweben, Farbe fehlt, Pilze werden haushoch. In der Mitte steht eine Waage. Wer ein Gewicht verschiebt, ändert, was gilt. |
| **Farben** | Bezirk Wachsen `#7a9440`, Bezirk Steigen `#f1f5fb`, Bezirk Schweben `#c87a4a`, Bezirk Farblos `#a0a0a0`, Grenzgold `#e0b050` |
| **Stoffe** | Stein, Gold, und je Bezirk ein eigener Boden. |
| **Warum es zu Nexus gehört** | Hier sieht man die Regel des ganzen Multiversums an einem Ort: ein Licht, viele Gesetze. |
| **Bewohner** | **Wägleute** streiten über jedes Gewicht. In den Dörfern auf der Grenze wohnt man mit der Küche im Winter und mit dem Bett im Sommer. |
| **Bauen** | Ein eigenes Gesetz vorschlagen. Wird es angenommen, gilt es für eine Woche. |
| **Zerstören** | Gesetze lassen sich aufheben, aber nur höchstens zwei zugleich, sonst kippt die Waage. |
| **Spielen** | Abstimmung aller Spieler, Rätsel mit zwei Gesetzen, Kämpfe auf der Grenze. |
| **Berührung mit anderen Welten** | Hier werden Zusammenstöße von Welten verhandelt. Der beste Ort für große gemeinsame Ereignisse. |
| **Technisches Risiko** | Mittel. Regeln je Bezirk sind genau das, was für Realm und Law gebaut wird. Schwer ist das Zusammenspiel: Jede Regel muss mit jeder auskommen. |
| **Aufwand für ein erstes Stück** | L |

### 10. Jahrland: Zeit ist ein Ort

Ein Tal, in dem alles in jedem Alter gleichzeitig steht. Man kann seinem eigenen Großvater begegnen, wenn er noch ein Junge ist, und muss dafür nur achtzig Schritte gehen.

![Von links nach rechts dasselbe Haus und derselbe Baum in jedem Alter. Auf dem Weg dieselbe Frau in jedem Alter.](welten/u_jahrland.jpg)
*Von links nach rechts dasselbe Haus und derselbe Baum in jedem Alter. Auf dem Weg dieselbe Frau in jedem Alter.*

|  |  |
|---|---|
| **Gesetz** | Ein Schritt nach Osten ist ein Jahr. Wer nach rechts geht, geht in die Zukunft, wer nach links geht, zurück. Dasselbe Haus steht hier neunmal nebeneinander: als Pfahl im Gras, als Gerüst, als Heim, als Ruine, als Hügel. Man selbst altert nicht, nur der Ort. |
| **Farben** | junges Grün `#b8c84a`, frisches Holz `#d9a45a`, Dach `#9c5338`, Moos `#6f7a50`, Abend `#e8a070` |
| **Stoffe** | Holz, Lehm, Ziegel, Moos, jeweils neu, gebraucht und verfallen. |
| **Warum es zu Nexus gehört** | Alterung gehört in jede Nexus-Welt. Hier ist sie der Raum selbst. |
| **Bewohner** | **Die Anwohner** sind alle Alter einer Familie zugleich und grüßen sich über den Zaun. |
| **Bauen** | Links einen Baum pflanzen, rechts darunter im Schatten sitzen. |
| **Zerstören** | Reißt man links eine Wand ein, fehlt sie rechts überall. Rechts zerstören bleibt folgenlos. |
| **Spielen** | Rätsel über Ursache und Folge. Ein Gegner ist rechts alt und schwach und links noch ein Kind. Was tut man? |
| **Berührung mit anderen Welten** | Ein Streifen Jahrland quer durch eine Stadt: Auf der einen Seite steht die Baustelle, auf der anderen die Ruine desselben Turms. |
| **Technisches Risiko** | Hoch, aber anders: Jedes Ding braucht mehrere Alter. Klein halten, ein Tal und nicht eine Welt. |
| **Aufwand für ein erstes Stück** | L |

### 11. Leihland: Eigenschaften sind Waren

Eine goldene Steppe, in der alles die falsche Eigenschaft hat, weil jemand sie verkauft hat. Am Weg steht ein Makler mit einem Schrank voller Gläser. Seine eigene Farbe hat er vor langer Zeit weggegeben.

![Die Feder, die einen Turm zerdrückt hat. Vorne der Stand des Maklers.](welten/u_leihland.jpg)
*Die Feder, die einen Turm zerdrückt hat. Vorne der Stand des Maklers.*

|  |  |
|---|---|
| **Gesetz** | Was ein Ding kann, lässt sich ausleihen. Gewicht, Härte, Farbe, Wärme und Alter sind hier Waren in Gläsern. Eine Feder hat das Gewicht eines Berges gekauft. Die Berge schweben seitdem an Seilen. Wasser hat sich Festigkeit geliehen und steht. |
| **Farben** | Steppe `#b8a060`, Feder `#f4f0e8`, Glas Wärme `#f0506a`, Glas Schwere `#3f7fe0`, Glas Leben `#50c8a0` |
| **Stoffe** | Gras, Fels, Feder, Glas, Messing. |
| **Warum es zu Nexus gehört** | Gras, Fels und Feder sehen aus wie überall. Nur ihr Verhalten stimmt nicht, und das versteht man auf den ersten Blick. |
| **Bewohner** | **Makler** ohne Farbe, **Schuldner**, die ihren Schatten suchen, **Eintreiber**, die ihn haben. |
| **Bauen** | Einem Seidentuch die Härte von Stahl geben und es als Dach nehmen. |
| **Zerstören** | Einer Mauer das Gewicht nehmen und sie wegtragen. |
| **Spielen** | Eigenschaften nehmen, tragen, weitergeben. Einem Riesen die Schwere stehlen und sie der eigenen Klinge leihen. |
| **Berührung mit anderen Welten** | Man kann Eigenschaften mitnehmen und in jeder Welt einsetzen. Alles Geliehene muss irgendwann zurück. |
| **Technisches Risiko** | Hoch im Entwurf, mittel in der Technik. Sechs Eigenschaften auf hundert Dinge sind sechshundert Fälle. Mit zwei Eigenschaften beginnen. |
| **Aufwand für ein erstes Stück** | XL |

### 12. Hallgrund: Stoff ist Klang

Weiße Terrassen in Ringen wie auf einem Teich, in den Steine gefallen sind. Dazwischen schwarzes, völlig ruhiges Wasser.

![Kurz nach dem Schlag der Glocke. Vorne eine Besucherin und drei Hallwesen, die ihr zuhören.](welten/u_hallgrund.jpg)
*Kurz nach dem Schlag der Glocke. Vorne eine Besucherin und drei Hallwesen, die ihr zuhören.*

|  |  |
|---|---|
| **Gesetz** | Was klingt, ist fest. Was verstummt, vergeht. Der Boden besteht aus stehengebliebenen Tönen. Eine Glocke hat das Land angeschlagen, und solange sie nachklingt, gibt es Hügel. Stille ist hier ein Abgrund. |
| **Farben** | Porzellan `#f4efe6`, Tiefton `#33457f`, Nachklang `#dba043`, Stille `#0a0e1c`, Abendlicht `#f0a878` |
| **Stoffe** | Porzellan in dünnen Lagen, Gold, stilles Wasser. |
| **Warum es zu Nexus gehört** | Die eine Melodie, die jede Nexus-Welt anders spielt, hat hier Berge gebaut. |
| **Bewohner** | **Hallwesen:** Ringe aus dünnem Porzellan, weit, wo sie laut sind. Sie neigen sich dem zu, der spricht. |
| **Bauen** | Mit Tönen: hoch wird schmal, tief wird breit, lang wird weit. Jede Klasse klingt anders. |
| **Zerstören** | Ein Gegenton löscht eine Wand. Schweigen lässt eine Brücke vergehen, während man darauf steht. |
| **Spielen** | Zusammen eine Brücke singen. Mit Farben und Vibration auch ohne Ton spielbar. |
| **Berührung mit anderen Welten** | In anderen Welten hinterlässt jedes laute Geräusch für Sekunden eine feste Welle, hinter der man in Deckung gehen kann. |
| **Technisches Risiko** | Mittel. Gelände aus Wellen lässt sich gut berechnen. Muss für Gehörlose gleichwertig sein. |
| **Aufwand für ein erstes Stück** | L |

## Gemeinsame Szenen

In diesen fünf Bildern stehen Wesen, Gegner und Weltstücke zusammen, die nichts miteinander zu tun haben: an einem Ort, unter einem Licht. Daran lässt sich beurteilen, ob Nexus als ein Spiel zusammenhält. Golem, Ritterin und Papierfalter kommen aus der Figurenwerkstatt, die Heldin im Anzug stammt aus dem Spiel, alle anderen sind Entwürfe von hier.

**Zwei Bilder deuten die empfohlene Hintergrundgeschichte an**, nach der Welten große gewordene Wesen sind: „Der Halbwüchsige“ und „Der Hügel gegenüber“. Beide funktionieren auch, wenn du eine andere Fassung wählst. Dann ist der eine ein Ungeheuer und der andere ein Hügel.

### Der Halbwüchsige: gemeinsamer Kampf gegen einen Riesen

![Der Halbwüchsige](welten/s_riese.jpg)

Dreißig Meter hoch und aus allem gewachsen, was er je berührt hat: Fels, ein Blockhaus, Porzellanringe, ein Kran, ein Riff. In seinen Fugen sitzt warmes Licht. Auf dem Kopf steht ein krummer Baum, daneben eine Hütte, und in der Hütte ist jemand zu Hause.

|  |  |
|---|---|
| **Ort** | ein Tal in Harrenmark |
| **Licht** | tiefe Abendsonne unter Gewitterwolken |
| **Wer** | Ritterin, Magier, Setzling, Kanter, Kuller, Glocke, Aufzieher, Torgolem, Papierfalter und die Heldin im Anzug, die es im Spiel schon gibt. |
| **Was man dort spielt** | Jeder Körperteil gehorcht dem Gesetz seiner Herkunft: Den Blockarm kann man abbauen, das Porzellan mit einem Gegenton zerspringen lassen, die Wurzeln durchtrennen. Man kann ihn stürzen, umlenken oder beruhigen. |
| **Was gelungen ist und was nicht** | Das stärkste der fünf Bilder. Der Riese besteht aus Stücken vieler Welten und ist trotzdem ein einziges Wesen. Klotzwesen, Qualle, Ritterin und die Heldin im Anzug kämpfen davor, ohne dass eines davon eingeklebt wirkt. Schwächer: Zwischen den fliegenden Trümmern sucht das Auge kurz nach der Heldin. Im Spiel braucht sie dort ein klares Erkennungszeichen. |

### Der Umschlagplatz: Markt, auf dem alle handeln

![Der Umschlagplatz](welten/s_markt.jpg)

Neun Tore, ein Platz. In der Mitte dreht sich ein Himmelsgerät aus Messing und zeigt, welche Welt gerade nahe ist. Eine Ritterin kauft bei einem Körperwesen ein, und eine Glocke steht in ihrem Wasserglas und wartet.

|  |  |
|---|---|
| **Ort** | ein Platz, an dem viele Welten einander nahe sind |
| **Licht** | Nachmittagssonne durch ein offenes Eisendach |
| **Wer** | Über zwanzig Wesen aus zehn Welten, von 70 cm bis 3,7 m, darunter vier neue aus der Figurenwerkstatt: Stabwerk, Nesseldieb, Perlenschnur und Sprechblase. |
| **Was man dort spielt** | Treffpunkt für Spieler, Handel, Gruppen finden, Reisen. Jeder Stand verkauft etwas, das in einer anderen Welt etwas anderes bewirkt. |
| **Was gelungen ist und was nicht** | Das beste Bild, um die Mischung zu prüfen: Sprechblase, Ritterin, Körperwesen, Stabwerk und Perlenkette stehen auf einem Platz und gehören zusammen, weil dieselbe Sonne sie trifft und jeder Stoff vertraut ist. Schwächer: Es ist sehr viel auf einmal. Im Spiel muss man auf den ersten Blick sehen, wer handelt, wer Gegner war und wer nur herumsteht. Hinter den Toren ist der Platz noch leer. |

### Das Meer in der Straße: zwei Wirklichkeiten laufen ineinander

![Das Meer in der Straße](welten/s_flut.jpg)

Das Meer von Thalm steht in der untersten Straße der Zukunftsstadt. Es fließt nicht, es lehnt sich an die Luft. Zwischen den Häusern zieht ein Wal vorbei, und die ersten Fische schwimmen durch den Regen.

|  |  |
|---|---|
| **Ort** | Untermarkt in Corrow, dahinter Thalm |
| **Licht** | Leuchtschilder von vorn, Tiefenlicht von hinten |
| **Wer** | Passanten, Juno mit Motte, ein Setzling, ein Kuller, Glocken aus Thalm. |
| **Was man dort spielt** | Ein Weltereignis: hineingehen, Leute herausholen, Waren bergen oder die Berührung lösen. Wer nichts tut, hat morgen ein Riff vor der Tür. Danach geht es zurück, wenn sich jemand darum kümmert. |
| **Was gelungen ist und was nicht** | Die Straße läuft unter Wasser einfach weiter, mit Fischen, Tang und Quallen zwischen denselben Häusern. So sieht man zwei Wirklichkeiten an einem Ort und nicht nur ein Tor in eine andere Welt. Schwächer: Das Meer ist in der Mitte zu hell, der Wal ist nur ein Schatten, und die Leute bemerken das Wasser zu wenig. In diesem Bild fehlt noch der Schreck. |

### Die Brücke: gemeinsam bauen

![Die Brücke](welten/s_bruecke.jpg)

Von links wächst ein Steinbogen, von rechts wachsen Blöcke. In der Mitte fehlt der Schlussstein. Jeder bringt, was er kann: Ein Golem trägt, ein Räderkran hebt, Körperwesen halten den Stein ohne Hände.

|  |  |
|---|---|
| **Ort** | Schlucht zwischen Harrenmark und Setzland |
| **Licht** | heller Morgen |
| **Wer** | Schmied, Dorfleute, Setzlinge, Kanter, Aufzieher, Kuller, Glocke, Torgolem, Papierfalter, Pferd. |
| **Was man dort spielt** | Ein Bauprojekt für viele Spieler über Tage. Danach bleibt die Brücke stehen, und beide Welten sind verbunden. |
| **Was gelungen ist und was nicht** | Man versteht ohne ein Wort, was hier geschieht: links Mauerwerk, rechts Blöcke, dazwischen fehlt ein Stück. Der Unterschied der Welten ist die Aufgabe und stört deshalb nicht. Schwächer: Die rechte Felswand ist zu glatt, und die Bauleute auf der Brücke sind so klein, dass man ihre Arbeit kaum sieht. |

### Der Hügel gegenüber: ein ruhiger Moment

![Der Hügel gegenüber](welten/s_vorlesen.jpg)

Jemand liest einen Brief vor. Jeder versteht etwas anderes, und niemanden stört das. Der Höhenzug gegenüber sieht aus wie jemand, der auf der Seite schläft. Auf seinem Arm liegt ein Dorf, und die Lichterkette ist der Weg hinauf. Manche sagen, es sei nur ein Hügel.

|  |  |
|---|---|
| **Ort** | Feuer auf einer Kuppe, gegenüber ein bewohnter Höhenzug |
| **Licht** | ein kleines Feuer, dahinter violette Dämmerung |
| **Wer** | Vorleserin, Ritterin, Setzling, Kanter, zwei Kuller, Zehrer, Hallwesen, Aufzieher, Glocke, Torgolem, Papierfalter. |
| **Was man dort spielt** | Rasten heilt und verbindet. Wer zusammen am Feuer sitzt, darf einander etwas beibringen. |
| **Was gelungen ist und was nicht** | Das Feuer hält alle zusammen, und jede Gestalt ist schon am Umriss zu erkennen. Das ist der wichtigste Beleg für die gemeinsame Bildsprache: Es braucht kaum Licht und keine Erklärung. Schwächer: Den schlafenden Riesen sieht nicht jeder sofort. Das ist zum Teil gewollt, aber im Spiel sollte man es spätestens beim zweiten Blick merken. |

### Drei Wege, die Stile zusammenzuhalten

Drei Szenen, jede in mindestens zwei Bildsprachen aus dem [Leitfaden](NEXUS_ART_DIRECTION.md). **Kamera, Figuren und Licht sind jeweils gleich, nur die Behandlung ändert sich.** Hier brauche ich deine Entscheidung am dringendsten, denn sie bestimmt jede Figur und jede Welt danach.

**Der Halbwüchsige, Abendsonne, draußen.** In A sieht man, woraus der Riese besteht: Fachwerk, Porzellan, Ziegel, Holz. Das braucht man hier, denn jedes Teil gehorcht seinem eigenen Gesetz. In B wirkt das Bild ruhiger und geschlossener, die Trümmer stören weniger, und die Heldin in der Luft findet man schneller. Dafür verschwimmen Seil, Rahmen und Fachwerk.

| A Werkstück | B Gemalt |
|---|---|
| ![Der Halbwüchsige, Bildsprache A](welten/s_riese.jpg) | ![Der Halbwüchsige, Bildsprache B](welten/s_riese_b.jpg) |

**Der Hügel gegenüber, Nacht, ein Feuer.** Bei wenig Licht liegen beide am nächsten beieinander, weil ohnehin nur Umriss und Farbe bleiben. B macht aus dem Riesen am Horizont eine klare Form. A zeigt mehr Unterschied zwischen Stahl, Porzellan und Stein.

| A Werkstück | B Gemalt |
|---|---|
| ![Der Hügel gegenüber, Bildsprache A](welten/s_vorlesen.jpg) | ![Der Hügel gegenüber, Bildsprache B](welten/s_vorlesen_b.jpg) |

**Der Umschlagplatz, Nachmittag, in allen drei Bildsprachen:**

![Richtung A](welten/s_markt.jpg)

**A. Werkstück.** Gebaute Dinge aus echtem Material, leicht vereinfacht. Jedes Wesen behält Form und Farbe seiner Welt, aber alles hat gebrochene Kanten und Gebrauchsspuren und steht im selben Licht. Alles behält seinen Stoff und steht doch auf demselben Platz.

![Richtung B](welten/s_markt_b.jpg)

**B. Gemalt.** Dieselbe Szene mit den Werten aus dem Leitfaden: halbe Detaildichte, alle Rauheiten zwischen 0,6 und 0,9, farbigere Schatten. Danach fasst ein eigener Filter Flächen zu Pinselstrichen zusammen. Verbindet am leichtesten, verliert dabei aber die Stoffe.

![Richtung C](welten/s_markt_c.jpg)

**C. Fotografisch.** Dieselbe Szene mit natürlichen Farben, mehr Abnutzung und Relief, dazu Unschärfe und Filmkorn. Neue Figuren mit Haut und Stofffasern, die diese Richtung bräuchte, gibt es noch nicht. Trennt am stärksten. Je echter der Stein, desto mehr wirkt der Kuller wie ein Spielzeug davor.

**Meine Empfehlung: A, mit zwei Anleihen bei B.** Die drei Bilder zeigen denselben Platz mit denselben Figuren. Der [Leitfaden](NEXUS_ART_DIRECTION.md) beschreibt alle drei Richtungen und empfiehlt ebenfalls A.

**A behält, was jede Welt ausmacht.** Man sieht, dass der Kuller lackiert ist, der Kanter aus Kreide besteht und die Ritterin Stahl trägt. Trotzdem stehen sie auf demselben Platz, weil sie dieselbe Sonne trifft.

**B verbindet am leichtesten.** Umrisslinie und ruhige Flächen machen Körperwesen und Ritterin sofort zu Nachbarn. Dafür verschwinden die Stoffe: Porzellan, Kreide und Lack sehen gleich aus, und die Waren an den Ständen verschwimmen. Übernehmen würde ich die farbigen Schatten und die ruhigeren Flächen in der Ferne.

**C trennt am stärksten.** Je echter der Stein, desto mehr sehen Kuller und Kanter aus wie Spielzeug vor einer Filmkulisse. Unschärfe und Filmkorn überdecken das, beheben es aber nicht.

**Der Vergleich ist nicht ganz gerecht.** Alle Figuren wurden für A gebaut. B und C entstehen aus veränderten Stoffwerten und einem Filter. Eine richtige Umsetzung von B oder C sähe besser aus und würde deutlich mehr kosten.

### Was die Szenen lehren

1. **Gemeinsames Licht zählt mehr als gemeinsame Form.** In den ersten Entwürfen störte nie der Klotz neben der Ritterin. Es störte, was selbst leuchtete oder keinen Schatten warf, zum Beispiel leere weiße Tore.
2. **Jedes Wesen braucht einen Stoff, den man kennt.** Lack, Kreide, Porzellan, Messing: Dann darf die Form beliebig fremd sein.
3. **Wiederholung verrät den Baukasten.** Zehn gleiche Fachwerkhäuser um den Markt sahen billiger aus als neun Stücke aus neun Welten.
4. **Bunte Wesen brauchen einen ruhigen Boden.** Der Weg aus Steinen aller Welten war zuerst so farbig, dass er die Figuren überstrahlte. Jetzt ist er abgetreten und halb grau.
5. **Ein Riese braucht Kopf, Haltung und eine Lichtfarbe.** Ohne diese drei Dinge bleibt er ein Haufen.
6. **Fremde Elemente brauchen Licht von innen.** Die Wasserwand sah von vorn beleuchtet aus wie ein schiefer Spiegel. Erst mit Licht aus der Tiefe wird sie Meer.
7. **In jedes Bild gehört ein Mensch als Maßstab.** Sonst liest man weder 70 Zentimeter noch dreißig Meter.
8. **Offen bleibt das Spiel selbst.** Diese Bilder berechnen das Licht vollständig und brauchen dafür Sekunden bis Minuten. Das Spiel hat dafür wenige Millisekunden. Wie viel vom Zusammenhalt dann bleibt, muss ein Pilot zeigen.

## Vorschlag, womit man beginnt

Als Paar, so wie die Vision es vorschlägt: eine vertraute und eine fremde Welt.

**Erstes Paar: Harrenmark und Setzland, verbunden durch die Brücke.** Harrenmark ist für den Spielbeginn ohnehin vorgesehen. Setzland kann auf den formbaren Blöcken aufbauen, die es im Spiel schon gibt. Und die Brücke ist zugleich die erste Aufgabe, bei der man zusammen baut.

**Danach der Umschlagplatz.** Er ist klein und zeigt neun Welten durch seine Tore, ohne dass eine davon fertig sein muss.

**Zweites Paar: Tiefenhall und Hallgrund.** Beide leben vom Klang. Hallgrund ist mit vier abweichenden Achsen die fremdeste der günstigen Welten.

**Nicht am Anfang:** Thalm, Quer und Leihland. Sie sind reizvoll, verlangen aber Umbauten an Bewegung, Kamera oder Regeln, die jeden anderen Teil des Spiels berühren.

# Ausarbeitung: die Welt als Ganzes und zwölf Regionen

Stand: Vorschlag zur Entscheidung. **Es wird nichts davon gebaut, bevor du zugestimmt hast.** Bilder zum Durchblättern und Ankreuzen: [welten/uebersicht.html](welten/uebersicht.html). Alle Bilder in diesem Teil sind Entwürfe (Konzeptbilder aus eigenem Code), keine Spielbilder.

## Der Zusammenhang

Die Welten haben auf den ersten Blick nichts gemeinsam, und das ist gewollt. **Warum** sie einander berühren, erklärt die Hintergrundgeschichte. Fünf Fassungen stehen in [MULTIVERSE_LORE_AND_COSMOLOGY.md](MULTIVERSE_LORE_AND_COSMOLOGY.md) zur Wahl, empfohlen ist dort „Großwerden“. Die Orte und Bilder hier funktionieren mit jeder davon.

**Woran** man merkt, dass alles ein Spiel ist, hängt nicht von dieser Wahl ab. Es ist das Licht, der greifbare Stoff, das gemeinsame Maß und die gleichen Warnzeichen.

Mein erster Entwurf hatte überall gelbe Postkästen als Band zwischen den Welten. Das gehört zu Fassung 1 („Zustellung“). In den Bildern der Universen und der Fantasy-Regionen stehen deshalb keine mehr. Sie bleiben in Meridian und in den Einstiegen, die von einem Brief erzählen.

### Woran man die Welt überall wiedererkennt

| Zeichen | Bedeutung |
|---|---|
| Ein Licht | Jedes Wesen steht im Licht des Ortes, wirft dort Schatten und leuchtet nicht aus sich heraus. |
| Greifbarer Stoff | Auch Klötze und Kugeln bestehen aus Holz, Lack, Kreide oder Stein mit gebrochenen Kanten. |
| Ein Maß | Ein Meter ist überall ein Meter. Man sieht sofort, wie groß etwas ist. |
| Warnzeichen im Kampf | Farbe, Klang und Zeitpunkt der Ankündigung sind in allen Welten gleich. |
| Nahttor | alter Steinbogen, dessen Rand golden leuchtet. Man sieht und hört die andere Seite. |
| Eine Melodie | wird überall anders gespielt: Laute, Männerchor, Akkordeon, Bass. |
| Ein sicherer Ort | in jeder größeren Siedlung, immer mit Licht im Fenster und einer Glocke. Dort speichert man und trifft Freunde. Wie er aussieht, bestimmt die Welt. |

### Was wo gilt

Nichts wird verboten. Jede Welt verändert, wie etwas wirkt und was es kostet. Von zwölf Regionen haben acht keine Technik als Teil ihrer Welt.

|  | Fantasy-Regionen | dazwischen (Tiefenhall, Windkliff) | Städte (Meridian, Corrow) |
|---|---|---|---|
| Zu Fuß, klettern, springen | überall | überall | überall |
| Reittier, Boot, Schlitten | zu Hause, am schnellsten | gut | möglich, aber Aufsehen und wenig Platz |
| Klinge, Bogen, Stab | zu Hause | gut | wirkt gegen Rüstung schwächer, gegen Schilde stärker |
| Zauber und Eide | stark und billig | halb so stark | teuer, dafür unerwartet: Nichts dort schützt davor |
| Junos Anzug | fliegt, lädt aber nur bei Gewitter oder an Eidsteinen | fliegt, Dampf lädt ihn | voll, überall Ladestellen |
| Schusswaffen, Fahrzeuge | funktionieren, sind laut und locken Gegner aus dem ganzen Tal an | funktionieren, Munition ist selten | zu Hause |

### Reisen

**Innerhalb einer Welt** reist man ohne Ladebild: zu Fuß, mit Reittier, Boot, Lore, Schlitten oder Seilzug. Jede Region hat eine Art der Fortbewegung, die es sonst nirgends gibt.

**Zwischen den Welten** führen Nahttore. Man muss sie einmal selbst gefunden und geöffnet haben, danach kann man von jedem sicheren Ort aus reisen. Der erste Durchgang ist immer ein Erlebnis zu Fuß, kein Menü.

**Grenzländer** wie das Schimmermoor liegen dort, wo die Naht dünn ist. Dort mischen sich zwei Welten sichtbar. Sie sind das Muster für die gemeinsamen Szenen. Im Inneren behält jede Welt ihr eigenes Gesicht.

### Klima und Sitten

In jeder Welt bedeutet ein Brief etwas anderes. Das zeigt eine Kultur, ohne sie zu erklären, und es passt zu jeder der fünf Hintergrundgeschichten.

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

![Nah: der stille See unter den Hallen, am Steg wartet das Boot.](welten/tiefenhall_nah.jpg)
*Nah: der stille See unter den Hallen, am Steg wartet das Boot.*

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

![Weit: Sternennacht am Fjord. Das Nordlicht fehlt in diesem Bild noch.](welten/eisfjord_weit.jpg)
*Weit: Sternennacht am Fjord. Das Nordlicht fehlt in diesem Bild noch.*

![Nah: früher Morgen am Eisbogen, der Schlitten ist bereit.](welten/eisfjord_nah.jpg)
*Nah: früher Morgen am Eisbogen, der Schlitten ist bereit.*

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

Eine Stadt in drei Etagen. Unten Regen, Garküchen und Leuchttafeln, oben Gärten in der Sonne. Nicht düster als Selbstzweck: Unten ist es laut, bunt und es riecht nach Essen. Die Schilder leuchten grün, blau und orange, denn Rosa mit Türkis gehört im Spiel dem Raster.

![Weit: Sonnenaufgang in den Dachgärten, hinten der Halm.](welten/untermarkt_weit.jpg)
*Weit: Sonnenaufgang in den Dachgärten, hinten der Halm.*

![Nah: der Markt ganz unten bei Regen.](welten/untermarkt_nah.jpg)
*Nah: der Markt ganz unten bei Regen.*

![Materialtafel Untermarkt](welten/tafel_untermarkt.jpg)
*Materialtafel, von links: nasse Straße, Rost, dunkles Blech, Plane, weißer Lack, altes Holz*

|  |  |
|---|---|
| **Farben** | Leuchtgrün `#b4ff4a`, Leuchtblau `#3f78ff`, Garküche `#ffb030`, nasser Beton `#34363e`, Dachgarten `#5f9a3a` |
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

1. Gelbe Postkästen nur in Meridian und in Briefgeschichten, nicht in jeder Welt.
2. Jede Fähigkeit funktioniert in jeder Welt, nur anders. Verboten wird nichts.
3. Welche drei bis vier Regionen sollen als Nächstes vertieft werden?
4. Reihenfolge wie oben oder Untermarkt an zweiter Stelle?

<!-- Regionen: Ende -->
