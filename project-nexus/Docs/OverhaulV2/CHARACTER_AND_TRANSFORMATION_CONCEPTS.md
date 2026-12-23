# Charaktere und Verwandlungen

Stand: Konzeptkatalog zur Auswahl. **Keine dieser Figuren ist gebaut.** Produktion erst nach deiner visuellen Freigabe. Alle vorhandenen Figuren und Formen bleiben erhalten.

## Warum die heutigen Formen gleich wirken

Aus Code und Aufnahmen des echten Builds:

| Beobachtung | Beleg |
|---|---|
| Alle Menschen, Anzüge und menschlichen Gegner teilen **ein Skelett mit 28 Gelenken** und dieselben 112 Bewegungen | `Kit/Rig.cs`, `Resources/Anims/heroes.bytes` |
| Der schwere BASALT läuft wie der leichte HALCYON: gleiches Tempo (6,60 m/s), gleiche Fußhöhe (23,8 cm) | Messung `gait` |
| Es gibt zwei Anzüge. Overdrive und Ascended sind Leuchtzustände derselben Körper | `Player/Suit.cs` |
| Jede Verwandlung läuft gleich ab: Platten fliegen aus dem Rückenpack, Ring, Lichtkugel | `Suit.Wear` |
| Unterschiede entstehen vor allem durch Farbe, Muster und Aura | 6 Lacke, 8 Shiny-Familien, 4 Auren |

Mehr Modelle allein würden das nicht lösen. Verschiedenheit braucht **eigene Körper, eigenen Gang und eigene Art der Verwandlung.**

## Sechs Prüffragen für jedes Konzept

1. Erkennt man die Figur als **schwarzen Umriss** neben allen anderen?
2. Erkennt man sie **am Gang**, wenn alles grau ist?
3. Spielt sie sich anders, nicht nur stärker?
4. Hat ihre Verwandlung einen **eigenen Vorgang**?
5. Hat sie ein **Hauptmaterial**, das sonst keine andere hat?
6. Verzichtet sie auf Zacken, Flügel und Leuchtlinien, oder gibt es dafür einen Grund?

Mindestens fünf Ja, sonst geht das Konzept zurück.

## Skelettfamilien

| Kürzel | Familie | Körper | Stand |
|---|---|---|---|
| **M** | Mensch | 28 Gelenke, Finger, Gesicht | vorhanden |
| **S** | Schwer | kurze Beine, lange Arme, eigene Schwerpunkte | neu |
| **K** | Klein | großer Kopf, schnelle Schritte, Klettern | neu |
| **V** | Vierbeiner | Wirbelsäule, Schweif, vier Gangarten | neu (heutige Tiere bewegen sich per Formel) |
| **G** | Gleitend | kein Bodenkontakt, Stoff oder Flüssigkeit | neu |
| **R** | Riese | Mensch oder Schwer ab 4 m, Schritte mit Wirkung | neu, für Bosse und ultimative Formen |
| **X** | Sonderform | Schwarm, viele Beine, Faltkörper | je Figur eigene Lösung |

## Verwandlungssystem

| Ebene | Was sie ist | Ändert Werte? |
|---|---|---|
| Grundfigur | Körper, Gesicht, Herkunft | nein |
| Klasse | Rolle im Kampf | ja |
| Ausrüstung | sichtbare Teile je Platz | ja |
| Skin, Lack, Shiny, Aura | nur Aussehen | **nein** |
| **Form** | vollständige Verwandlung mit eigenem Körper und eigenen Fähigkeiten | ja, gegen Porto |
| Kraftschub | kurze Steigerung, zum Beispiel Overdrive | ja, Sekunden |
| Ultimative Form | seltene Steigerung **einer** Form | ja, einmal je Kampf |
| Reiseform | nur Bewegung, zum Beispiel Fuchs oder Kranich | nur außerhalb des Kampfes |

**Regel gegen „eine Figur kann alles“:** eine Klasse, **eine aktive und eine vorbereitete Form**. Wechsel nur mit Abklingzeit. Jede Form hat mindestens eine Tätigkeit, die sie *nicht* kann. Der Golem springt nicht, die Flutgestalt trägt nichts, der Papierfalter fürchtet Feuer und Wasser.

**Fortschritt:** Siegel durch eine Geschichte erhalten, dann drei Stufen durch Benutzen: *vertraut* (zweite Fähigkeit), *vereint* (eigene Bewegung), *vollendet* (ultimative Form). Keine Zufallsziehung.

**Ausrüstungsprofile:** *voll* (alle Plätze sichtbar, Menschen), *angepasst* (Umhang, Gürtel, Schmuck und Waffe bleiben, Rest gehört zur Form), *verborgen* (Werte zählen, sichtbar ist nur ein Zeichen wie ein Anhänger).

**Zehn Vorgänge der Verwandlung**, Dauer im Kampf höchstens 1,2 s, sonst bis 4 s und immer abbrechbar:

| Vorgang | Beispiel | Klang |
|---|---|---|
| Zusammenbau | HALCYON (vorhanden) | Metall, Servos |
| Eid | Rüstungsteile erscheinen am Körper, während die Worte gesprochen werden | Glocke, Leder |
| Schichtung | Steine rollen heran und stapeln sich | Mahlen |
| Auflösung | Körper wird zu Wasser und erhebt sich neu | Wasser, Stille |
| Wachstum | Rinde, Fell, Geweih wachsen | Knarren, Atem |
| Faltung | Figur klappt sich aus einem Blatt auf | Papier |
| Maskierung | Tuch vors Gesicht, dahinter ist jemand anderes | Stoff, Holz |
| Umriss | Schatten steht vom Boden auf | tiefes Summen |
| Überblendung | zwei Bilder derselben Person verschieben sich | Bandrauschen |
| Einstieg | man steigt wirklich in die Maschine | Druckluft |

## Katalog: 56 Konzepte

Spalte F ist die Skelettfamilie. ★ = Vorschlag für die Pilotgruppe.

### A. Klassische Fantasy

| Nr. | Name | F | Umriss und Material | Gang | Spielidee | Verwandlung |
|---|---|---|---|---|---|---|
| A1 ★ | Eidritterin | M | breite Plattenrüstung, halblanger Mantel, Turmschild, matter Stahl mit Emaille | schwer über die Ferse, Schild führt | Gibt vor dem Kampf ein Versprechen und wird stärker, solange sie es hält | Eid |
| A2 | Glockenträger | S | Hüne mit Bronzeglocke auf dem Rücken, Kettenhemd | wiegend | Jeder Hammerschlag läutet und heilt in Wellen | Eid |
| A3 ★ | Runenschreiber | M | hager, Tintenrobe, Papierrollen am Gürtel | leise, Hände immer in Bewegung | Schreibt Zeichen in die Luft, Reihenfolge ergibt den Zauber | Überblendung |
| A4 | Waldläuferin | M | kurzer Umhang, Langbogen, Leder und Leinen | tief, federnd | Legt Fährten und schießt um Ecken | Wachstum |
| A5 | Nebelklinge | K | klein, Kapuze, zwei kurze Dolche | trippelnd, erstarrt oft | Lebt von Position, stirbt an offenen Flächen | Umriss |
| A6 | Fellträger | M | nackte Arme, Wolfspelz, zwei Handäxte | vornübergebeugt | Je weniger Leben, desto schneller, muss rechtzeitig aufhören | Wachstum |
| A7 | Hainwächterin | M/V | Rindenmantel und Geweihstab, als Bärin massig | aufrecht, dann vierbeinig | Heilt als Mensch, schützt als Bärin | Wachstum |
| A8 | Laternenruferin | M | viele kleine Laternen am Stab | schleppend | Jede Laterne ist ein Helfer. Wird sie gelöscht, fehlt er | Überblendung |
| A9 | Totengräber | M | alter Mann, Spaten, Lehm an den Stiefeln | müde, unaufhaltsam | Freundlicher Nekromant: bittet Tote um Hilfe und begräbt sie danach | Umriss |
| A10 | Stiller Schritt | M | barfuß, Leinen, langer Stab | gleitend, kein Laut | Lenkt Angriffe um, statt zu blocken | keine, reine Haltung |

### B. Elemente

| Nr. | Name | F | Umriss und Material | Gang | Spielidee | Verwandlung |
|---|---|---|---|---|---|---|
| B1 ★ | Glutkern | S | Schlackenkruste über flüssigem Kern, tropfend | stampfend, hinterlässt Glut | Kühlt beim Stehen aus und wird hart, heizt sich beim Angriff auf und wird verletzlich | Schichtung |
| B2 | Reifgestalt | M | milchiges Eis, Kanten brechen und wachsen nach | gleitet auf eigener Eisbahn | Baut Wege, die schmelzen | Wachstum |
| B3 | Blitzläufer | X | nur ein Umriss aus Lichtbögen | springt von Leiter zu Leiter | Bewegt sich nur zwischen Metall oder Wasser | Auflösung |
| B4 | Scholle | S | Erdbrocken mit Wiese auf den Schultern | auf Fäusten | Trägt Gelände mit sich, auf ihm kann man stehen | Schichtung |
| B5 ★ | Flutgestalt | G | klares Wasser, innen treiben Blätter | fließt, passt unter Türen durch | Nimmt Gegner mit, kann nichts tragen | Auflösung |
| B6 | Segelwind | G | leere Tücher in Menschenform | tanzt | Verschiebt Geschosse und Freunde | Auflösung |
| B7 | Dornmutter | X | Rankengeflecht mit einem Gesicht aus Blüten | wandert auf Wurzeln | Beherrscht einen Ort, ist fern davon schwach | Wachstum |
| B8 | Prisma | M | aufrechte Glasscheiben, die Licht brechen | ruhig, fast steif | Teilt Strahlen auf, heilt mit Weiß, trennt mit Farben | Überblendung |
| B9 | Tintenschatten | X | flach am Boden, erhebt sich zum Schlag | als Schatten an Wänden | Unverwundbar im Dunkeln, hilflos im Licht | Umriss |

### C. Übermenschliche

| Nr. | Name | F | Umriss und Material | Gang | Spielidee | Verwandlung |
|---|---|---|---|---|---|---|
| C1 | Vorsprung | M | Sportkleidung, Schal, sonst nichts | sprintet, bremst über zehn Meter | Je länger geradeaus, desto stärker, Kurven kosten | Überblendung |
| C2 | Lastenheber | S | Hafenarbeiter, gewaltige Schultern, Overall | schwer, freundlich | Wirft, was herumsteht, auch Autos | Wachstum |
| C3 ★ | Ruhige Hand | G | ältere Frau, sitzt in der Luft, Mantel, Teetasse | schwebt sitzend | Hält bis zu fünf Gegenstände und Gegner in der Schwebe | keine, nimmt Platz |
| C4 | Nachhall | M | Lederjacke voller Lautsprecherstoff | im Takt | Trifft im Rhythmus doppelt, auch taub spielbar durch Licht | Überblendung |
| C5 | Niemand | M | glatte graue Figur ohne Gesicht | kopiert den Gang anderer | Übernimmt den Umriss des letzten Besiegten | Maskierung |
| C6 | Randnotiz | X | halb gezeichnet, steht neben sich | fehlt jedes dritte Bild | Lässt eine Kopie zurück und tauscht mit ihr | Überblendung |
| C7 | Tagstern | G | aufrechte Gestalt mit Strahlenkranz wie ein Kleid, keine Flügel | steht in der Luft | Je höher die Sonne, desto stärker, nachts sparsam | Umriss |

### D. Cyberpunk und Technik

| Nr. | Name | F | Umriss und Material | Gang | Spielidee | Verwandlung |
|---|---|---|---|---|---|---|
| D1 | Straßenchirurg | M | Kittel, vier dünne Zusatzarme | ruhig, Arme arbeiten weiter | Tauscht mitten im Kampf Teile an sich und Gegnern | Einstieg |
| D2 | Mannequin | M | Porzellanhaut, sichtbare Kugelgelenke | zu perfekt, stoppt exakt | Jede Haltung ist eine Fähigkeit | Zusammenbau |
| D3 | Ladekran | S | gelber Kasten, Knie nach hinten, ein Haken | hydraulisch | Zieht Gegner und Kisten, keine Schusswaffe | Einstieg |
| D4 | Rauschen | M | Regenmantel aus schlechtem Fernsehbild | unauffällig | Übernimmt Kameras, Türen und Drohnen | Überblendung |
| D5 | Drohnenhirtin | M | Filzmantel, Hirtenstab mit Antenne, sechs kleine Drohnen | schlendert | Kommandiert, statt selbst zu schießen | keine |
| D6 ★ | Taucherglocke | S | runder Messinghelm, Schläuche, Bleischuhe | unter Wasser geschickt, an Land langsam | Eigene Luftblase: Druck, Sog, Schutz für andere | Einstieg |
| D7 | Achtbein | X | Postkiste auf acht Beinen | krabbelt an Wänden | Transportiert Freunde und Lasten | Zusammenbau |

### E. Mystisch und nichtmenschlich

| Nr. | Name | F | Umriss und Material | Gang | Spielidee | Verwandlung |
|---|---|---|---|---|---|---|
| E1 ★ | Torwächter | S | Golem aus Mauersteinen, im Bauch ein kleines Tor | Last von Seite zu Seite | Stellt sich als Mauer hin, Freunde gehen durch sein Tor | Schichtung |
| E2 | Unzustellbar | G | Gespenst aus alten Umschlägen | flattert | Trägt Botschaften durch Wände | Faltung |
| E3 | Wurzelkind | K | Knolle mit Blattschopf | hüpft, gräbt sich ein | Pflanzt Fallen und Heilbeeren | Wachstum |
| E4 | Jungdrache | V | gedrungen, warme Schuppen, zu große Pfoten | tapsig, später majestätisch | Wächst über die Kampagne mit | Wachstum |
| E5 | Zinseintreiber | M | überlanger Herr im Anzug, höfliche Hörner | geschäftsmäßig | Verleiht Kraft und verlangt sie zurück | Maskierung |
| E6 | Sternkarte | G | leerer Umriss, innen ein Nachthimmel | driftet | Verbindet Gegner zu Sternbildern, alle leiden gemeinsam | Umriss |
| E7 ★ | Fuchsgeist | V | rauchiges Fell, mehrere Schweife, Papierlaterne im Maul | schnürt, springt weit | Reise- und Täuschungsform, jeder Schweif ist ein Trick | Maskierung |
| E8 | Wandernder Leuchtturm | R | Steinturm auf Beinen, ein Lichtauge | jeder Schritt bebt | Weltboss oder Form für eine ganze Gruppe | Schichtung |
| E9 | Fingerhut | K | 40 cm, Näherin mit Nadel, reitet auf dem Begleiter | auf fremden Schultern | Kämpft an Bossen statt gegen sie | Überblendung |
| E10 | Pilzvolk | K | drei Kappen, ein Wille | im Gänsemarsch | Eine Figur aus drei Körpern | Wachstum |

### F. Modern und taktisch

| Nr. | Name | F | Umriss und Material | Gang | Spielidee | Verwandlung |
|---|---|---|---|---|---|---|
| F1 | Grenzschützer | M | Schutzweste, Funkgerät | diszipliniert | Deckung, Rauch, Gruppenbefehle | keine |
| F2 ★ | Seilschaft | M | Abenteurerin mit Seilen, Haken, vollem Rucksack | sicher auf jedem Untergrund | Klettert, sichert andere, kämpft mit Umgebung | keine |
| F3 | Kautionsjäger | M | langer Mantel, Fangnetz | breitbeinig | Bekommt mehr, wenn Gegner überleben | keine |
| F4 | Strandgut | M | Tarnnetz aus Müll und Algen | kriecht | Scharfschützin, gewinnt durch Geduld | Umriss |
| F5 | Ersthelfer | M | Signalfarben, Rucksack, Trage | rennt immer | Rettet mitten im Kampf, trägt keine Waffe | keine |
| F6 | Schrauberin | M | Overall, Werkzeuggurt | zielstrebig | Baut Geschütze aus dem Schrott der Gegner | keine |

### G. Eigene Ideen

| Nr. | Name | F | Umriss und Material | Gang | Spielidee | Verwandlung |
|---|---|---|---|---|---|---|
| G1 ★ | Papierfalter | X | ein einziges Blatt: Person, Kranich, Boot, Klinge | klappt statt zu gehen | Vier Faltungen, jede eine Bewegungsart, brennbar | Faltung |
| G2 | Spieluhr | M | mechanische Tänzerin mit Schlüssel im Rücken | dreht, wird langsamer | Muss aufgezogen werden, am besten von Freunden | Einstieg |
| G3 | Marionette | X | Holzfigur an Fäden, die nach oben verschwinden | zu leicht | Kann die Fäden benutzen, um oben zu sein | Maskierung |
| G4 | Schwarm | X | zweihundert Tauben in Menschenform | zerstiebt | Schaden nimmt Vögel weg, Brot bringt sie zurück | Auflösung |
| G5 | Teppichreiter | G | gemusterter Teppich mit eigenem Willen | wogt | Reittier, Schild und Schlagwaffe in einem | keine |
| G6 | Tonband | M | Figur mit zwei Spulen auf der Brust | spult zurück | Nimmt fünf Sekunden auf und spielt sie als Helfer ab | Überblendung |
| G7 | Kostümkiste | M | Schauspieler, alles sichtbar genäht | jede Rolle anders | Spielt schlecht einen Ritter, bis das Publikum ihm glaubt | Maskierung |

## Pilotgruppe: zehn Figuren

| Pilot | Warum diese | Neue Technik, die danach allen nützt |
|---|---|---|
| **1. A1 Eidritterin** | beweist klassische Fantasy ohne Technik | sichtbare Ausrüstung je Platz, Stoffumhang, Schild |
| **2. E1 Torwächter** | größter Gegensatz zu allen heutigen Körpern | Skelett S, Kamera für große Körper |
| **3. G1 Papierfalter** | unverwechselbar, passt zum Postthema | Faltkörper, Reiseform |
| 4. E7 Fuchsgeist | erster Vierbeiner | Skelett V, danach Reittiere und Tiere |
| 5. B5 Flutgestalt | kein fester Körper | Flüssigkeit, Skelett G |
| 6. A3 Runenschreiber | klassischer Magier mit eigener Bedienung | Zauber als Zeichenfolge |
| 7. C3 Ruhige Hand | Superkraft ohne Anzug und Flügel, ältere Heldin | Gegenstände greifen und werfen |
| 8. D6 Taucherglocke | Technik, die nicht wie HALCYON aussieht | Schwimmen und Tauchen |
| 9. B1 Glutkern | Element als Materie statt als Farbe | Material mit Temperatur |
| 10. F2 Seilschaft | Mensch ohne Kräfte | Klettern überall |

Alle sieben Richtungen A bis G sind vertreten, ebenso die Skelettfamilien M, S, V, G und X.

### Ablauf je Pilot, mit Halt nach jedem Schritt

1. **Umriss:** drei graue Varianten im Atelier, neben Juno zum Größenvergleich. *Du wählst eine.*
2. **Gang:** graue Figur mit Stehen, Gehen, Laufen und Angriff, als Video. *Du gibst frei oder änderst.*
3. **Modell:** Material, Gesicht, Waffe, Verwandlung. *Du gibst frei.*
4. **Spiel:** Fähigkeiten in einem Prüfkampf, Messwerte, Ausrüstung, beide Sprachen.

Ich empfehle, mit **drei** Piloten anzufangen: Eidritterin, Torwächter, Papierfalter. Sie sind am weitesten voneinander entfernt und decken drei verschiedene Bauweisen auf.

## Ausrüstung und Editor

| Platz | Heute | Ziel |
|---|---|---|
| Haupt- und Nebenwaffe, Nahkampf | vorhanden, 3 + 1 | bleibt, zusätzlich Schild |
| Anzug, Kern, Lack, Shiny, Aura, Spur, Einschlag, Begleiter | vorhanden | bleibt als Profil „Anzug“ |
| Kopf, Oberkörper, Schultern, Arme, Handschuhe, Beine, Schuhe, Gürtel, Rücken | nicht vorhanden | neu, sichtbar, zuerst für Skelett M |
| Schmuck, Accessoires | nicht vorhanden | neu, klein sichtbar |

Der Editor hat vier Grundkörper mit Gesicht, Frisur und Kleidung. Er wird um Körperformen und Alter erweitert und bekommt eine Vorschau mit Gang und Waffe. Einzelheiten zur Technik stehen in [ASSET_PRODUCTION_PIPELINE.md](ASSET_PRODUCTION_PIPELINE.md).
