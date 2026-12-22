# Masterplan: Nexus Ascension

**Dieses Dokument beschreibt Absichten, keinen Stand.** Was umgesetzt und geprüft ist, steht nur in der [README](../README.md). Aufwände sind bewusst nicht beziffert, weil es noch keinen Lauf in Unity und keine Messwerte gibt.

## Leitidee

Meridian ist eine Hafenstadt, in die seit neunzehn Jahren eine andere Wirklichkeit hineinfällt. Diese Wirklichkeit gehorcht Spielregeln: Raster, Reihen, Leben, Punktzahlen. Wer ihre Regeln versteht, kann sie benutzen. Daraus folgt der Kern, der das Spiel von anderen unterscheidet:

1. **Anomalien verändern die Regeln eines echten Ortes**, statt den Spieler in ein Minispiel zu setzen. Die Altstadt wird zum Raster, der Hafen zum Labyrinth, der Himmel zur Formation.
2. **Fliegen ist Fortbewegung und Kampf zugleich.** Orte werden von oben, von der Straße und von innen gebaut.
3. **Aussehen und Stärke sind getrennt.** Seltene Oberflächen ändern nie Werte.

## Kampagne in zehn Akten

| Akt | Titel | Region | Neue Regel aus der Anomalie | Kern |
|---|---|---|---|---|
| 1 | Return to Sender | Meridian | fallende Blöcke, volle Reihen verschwinden | Wer schickt die Pakete? |
| 2 | High Score | Vergnügungspier Lantern Quay | Punktzahlen werden Währung | Eine Bande sammelt die Punkte fremder Leute |
| 3 | Low Tide | Watteninseln, Unterwasserkabel | Ebbe und Flut in Spielrunden | Tauchgang, Rettung, erste Zusammenarbeit mit Rook |
| 4 | Continue? | Krankenhaus und Bunker | drei Leben für einen ganzen Stadtteil | Wer verloren geht, kommt verändert zurück |
| 5 | Second Player | Nachbarstadt Corrow | jede Handlung hat einen Schatten | Ein zweiter Kurier mit demselben Anzug |
| 6 | The Quiet Level | Hochland, Funkstille | Geräusche sind Gegner | Schleichen ohne Anzug |
| 7 | Boss Rush | Industriegürtel | besiegte Gegner werden neu zusammengesetzt | Die Faltmaschinen laufen wieder |
| 8 | Glitch Season | ganz Meridian | Regeln mischen sich | Die Stadt entscheidet, wem sie glaubt |
| 9 | Author | die andere Seite | der Spieler setzt selbst Regeln | Woher Junos Handschrift stammt |
| 10 | Ascension | Himmel über Meridian | keine Regel gilt länger als eine Minute | drei Enden, abhängig von früheren Entscheidungen |

Zwischen den Akten bleibt die Welt offen. Entscheidungen wirken auf Beziehungen, verfügbare Aufträge und den Ton der Stadt, nicht auf dauerhaft verpasste Ausrüstung.

## Kraftwege

| Weg | Herkunft | Spielgefühl | Langfristig |
|---|---|---|---|
| Technik | Werkstatt, Anzüge | planbar, modular, Geräte und Drohnen | eigene Module aus Bauteilen, Drohnenstaffel |
| Innere Energie | Junos Verbindung zur Faltung | Risiko, Nahkampf, Verwandlung | drei Energieformen mit eigenen Schwächen |
| Mystik | Zeichen der anderen Seite | Orte, Zeit und Regeln verbiegen | selbst geschriebene Zeichenfolgen |

Mischen ist erlaubt und wird durch Kombinationen belohnt. Jeder Weg braucht eine Antwort im Spieler-gegen-Spieler-Regelwerk.

## Anzüge

Jede Anzugfamilie hat eine Rolle, ein Bewegungsmerkmal, ein Verwandlungsmerkmal und eine sichtbare Schwachstelle.

| Familie | Rolle | Bewegung | Verwandlung |
|---|---|---|---|
| HALCYON | Jäger der Lüfte | Segel und Schub | Platten wandern aus dem Rückenpack |
| BASALT | Bollwerk | Bodenwelle | Schichten verriegeln von unten nach oben |
| Geplant: PELAGIC | Tauchen und Halten | Rückstoß im Wasser | flüssige Haut erstarrt |
| Geplant: THRUM | Klang und Unterstützung | Sprung im Takt | Saitenfächer |
| Geplant: PAPERWING | leicht, schnell, zerbrechlich | Gleitfaltung | faltet sich aus einem Umschlag |

## Welt

Reihenfolge: Meridian verdichten, dann Lantern Quay, die Watteninseln, das Hochland, Corrow. Eine Region gilt erst als fertig, wenn sie mindestens drei begehbare Gebäude, zwei Aktivitäten, ein Nahverkehrsmittel, einen eigenen Klang und eine eigene Anomalie hat. Regionen werden nachgeladen; jede hat ein festes Speicherbudget.

## Fahrzeuge

Vorhanden sind Straße, Schwebe, Kette, Mech und Brett. Geplant, jedes mit eigenem Fahrmodell statt anderer Zahlen: Motorrad (Neigung, Gewicht des Fahrers), Boot (Wellen, Gleiten), Unterseeboot, Gleiter, Schienenrad, begehbares Luftschiff als mobile Basis.

## Online

### Schritte
1. **Eigener Server, kleine Runden.** Autoritative Simulation, Vorhersage beim Client, Spielregeln als Module.
2. **Konten und dauerhafte Wirtschaft.** Datenbank mit doppelter Buchführung, Rückerstattung, Prüfprotokoll.
3. **Koop-Kampagne.** Zuerst einzelne Kapitel für zwei bis vier Personen. Entscheidungen trifft die Mehrheit, der Fortschritt gehört jedem selbst.
4. **Gemeinsame Stadt.** Bereiche mit begrenzter Personenzahl, Übergabe zwischen Servern.
5. **Große Ereignisse.** Mehrere Bereiche teilen einen Boss über seine Teile.

### Bedingungen vor jeder Öffnung nach außen
Lasttest mit echten Verbindungen, Schutz gegen Überlastung, Moderation und Meldewege, Datenschutz mit Löschung, Sicherung und Wiederherstellung einmal wirklich geübt, laufende Kosten von der Projektleitung freigegeben.

### Weitere Spielarten
Eskorte, Lieferkette (mehrere Pakete, eine Flotte), Kopfgeld, Rennen mit Kräften, Versteckspiel in Anomalien, Blockade (Bauen gegen Erobern), Ligabetrieb. Jede neue Spielart muss mit dem vorhandenen Modul für Runde, Regeln und Belohnung auskommen.

## Wirtschaft und Sammeln

- Offline- und Onlinefortschritt bleiben für immer getrennt.
- Kein Echtgeldhandel, keine Auszahlung, keine käufliche Stärke. Falls es je Käufe gibt, dann nur Aussehen, mit sichtbarem Inhalt und ohne Zufall.
- Handel zwischen Personen erst nach Schritt 2, mit Treuhand, Limits und Protokoll.
- Senken vor Quellen: Reparatur, Umbau, Wohnraum, Tickets für Ereignisse. Die Geldmenge pro Spielstunde wird gemessen, bevor neue Quellen dazukommen.

## Bauen und Wohnen

Voxelgebiete bleiben der freie Baukasten. Dazu kommen eine Wohnung mit fester Hülle, ein Dachgarten, eine Garage und später die eigene Anomalie: ein kleiner Ort, dessen Regeln man selbst setzt und mit anderen teilt. Geteilte Inhalte brauchen vorher Prüfung und Meldewege.

## Figuren

Aus den vier Grundkörpern werden acht, mit Kindern nur als Stadtbewohner ohne Kampf. Danach: mehr Alters- und Körperformen, Narben, Tattoos, Hörgeräte, Prothesen, Rollstuhl mit eigener Fortbewegung, Bärte als Geometrie, Kleidung in Schichten. Lippenbewegung folgt später der Tonspur statt der Textlänge.

## Ton

Eigene Aufnahmen und eigene Synthese. Sprachausgabe erst mit eingewilligten und bezahlten Sprecherinnen und Sprechern, nicht mit nachgeahmten Stimmen.

## Grafik und Plattformen

| Stufe | Ziel | Bedingung |
|---|---|---|
| Sehr niedrig, Niedrig | Handy, Browser, alte Laptops | Bildrate auf einem echten Gerät gemessen |
| Mittel, Hoch | übliche PCs | dito |
| Ultra, Extrem, Kino | starke PCs, Aufnahmen | 4K gemessen, nicht geschätzt |

Konsolen erst nach einem stabilen PC-Build; sie brauchen Entwicklerverträge, die nur die Projektleitung schließen kann. Gemeinsames Spielen über Plattformen hinweg setzt gleiche Regelversion und getrennte Warteschlangen für Zeigegeräte und Touch voraus.

## Reihenfolge

1. Projekt in Unity öffnen, automatischen Testlauf ausführen, Fehler beheben, Bilder und Bildraten aufnehmen.
2. Akt 1 mit echten Menschen testen und danach kürzen.
3. Onlinegrundlage mit echten Geräten in einem Heimnetz prüfen.
4. Akt 2 mit Lantern Quay, Motorrad und Boot.
5. Koop für Kapitel 3 und 5.
6. Konten, Datenbank, Betrieb, erst nach Freigabe der Kosten.

## Risiken

| Risiko | Umgang |
|---|---|
| Umfang wächst schneller als Qualität | Jede Region und jede Spielart hat eine Fertig-Definition, sonst kommt sie nicht hinein |
| Bisher keine Messung in Unity | Schritt 1 vor allem anderen |
| Nähe zu bekannten Marken | eigene Namen und Formen, Prüfung jedes neuen Entwurfs gegen bekannte Vorbilder |
| Onlinebetrieb kostet dauerhaft Geld und Zeit | kleine Runden auf eigenen Servern, Öffnung nur mit Freigabe |
