# Produktion von Inhalten

Stand und Bedienung der heutigen Werkzeuge: [PRODUCTION_PIPELINE.md](../PRODUCTION_PIPELINE.md). Hier steht, was sich ändern soll.

## Bestand

434 Modelle, 66 Python-Generatoren mit rund 18.000 Zeilen, 236 Klangdateien, 112 Bewegungen. Beim vollständigen Neubau waren 98,9 % der 1.262 geprüften Dateien gleich oder gleichwertig. Das ist eine echte Stärke und bleibt die Grundlage.

## Schwächen

| Schwäche | Folge |
|---|---|
| Ein Skelett für alles | neue Körper nicht möglich |
| Teile werden zusammengesteckt | Rüstungen wirken ähnlich, weil dieselben Bausteine wiederkehren |
| Waffen kennen nur vier Punkte | siehe [WEAPON_GRIP_AUDIT.md](WEAPON_GRIP_AUDIT.md) |
| Bewegung wird als Zahlenreihe beschrieben | gut für Posen, schwach bei Gewicht und Rhythmus |
| Kaum natürliche Formen | wenige Pflanzen, kaum Gelände, kein Fell, wenig Stoff |
| Größe der Dateien | `Resources` wächst in jeden Build |

## Welches Verfahren wofür

| Inhalt | Verfahren |
|---|---|
| Gebäude, Möbel, Technik | parametrische Bausteine, wie heute |
| Körper, Kreaturen, Golems | gemischte Abstandsfelder (SDF) für die Grundform, daraus sauberes Netz, Details als Normalenkarte |
| Gesichter | bestehende MakeHuman-Grundlage, mit Herkunftsnachweis |
| Rüstung und Kleidung | Schnittmuster auf den Körper gelegt, Dicke, Kanten, Nähte |
| Bäume, Felsen, Gelände | Wuchs- und Erosionsregeln, 5 bis 8 geprüfte Formen statt hunderter Varianten |
| Einzigartige Figuren | von Hand gestaltetes Blender-Skript je Figur. Der Generator hilft, entscheidet aber nicht |
| Bewegungen | Schlüsselposen mit Fußkontakten, danach Gewicht und Nachschwingen. Aufnahmen nur mit freigegebener Lizenz |

## Weg eines Inhalts

1. **Auftrag:** ein Satz, wozu er gut ist, Region, Größe, Budget.
2. **Umriss** in Grau, neben Vergleichsfiguren. *Freigabe durch dich bei Figuren, Formen und Bossen.*
3. **Bau** durch Skript, Parameter in einer Datei.
4. **Automatische Prüfung:** Maße, Dreiecke, Materialien, Skelett, Griffpunkte, Detailstufen, Herkunft.
5. **Vergleichsbild** gegen den letzten Stand.
6. **Atelier:** erscheint von selbst mit allen Daten.
7. **Im Spiel:** ein Bild und eine Messung am Einsatzort.
8. **Freigabe** mit Datum im Katalog.

Sperre gegen Masse: Wer in einem Umrissvergleich zu mehr als 85 % einem vorhandenen Modell gleicht, wird als *Variante* geführt und nicht als neuer Inhalt gezählt. Die Schwelle wird an vorhandenen Modellen geeicht.

## Ein Eintrag je Inhalt

```
id, art, region, stand (entwurf | geprüft | freigegeben)
quelle: Skript, Parameter, Prüfsumme, Werkzeugfassung
herkunft: eigen | MakeHuman | Schrift, Lizenz
technik: Dreiecke je Stufe, Materialien, Texturen, Speicher
rig, griffe, halterungen
bild: Vorschau, freigabe: wer, wann
```

Diese Datei speist Atelier, Budgetprüfung und Herkunftsbericht. Heute stehen die Angaben an mehreren Stellen.

## Budgets

| Art | Windows Dreiecke, Stufe 0 | Handy, höchste geladene Stufe | Materialien |
|---|---:|---:|---:|
| Hauptfigur, Form | 60.000 | 20.000 | 4 |
| Gegner | 30.000 | 10.000 | 3 |
| Boss | 100.000 | 35.000 | 6 |
| Waffe | 15.000 | 5.000 | 2 |
| Bewohner | 15.000 | 5.000 | 2 |
| Gebäude | 40.000 | 12.000 | 6 |

Das sind Planwerte. Mehrere vorhandene Modelle liegen darüber (Mawgrid 112.000, Colossus 108.000, Kestrel Rally 92.000, Gebäude mit bis zu 31 Materialien) und werden nur dort gekürzt, wo eine Messung es verlangt.

## Atelier

Vorhanden: sieben Reiter, Drehteller, Licht, Bewegungen, Effekte, Klänge, Vergleich nebeneinander, Drahtgitter, Detailstufen, Dreieckszahl.

| Paket | Inhalt | Umfang |
|---|---|---|
| A1 | Waffen in der Hand, je Körper und Haltung, Griffpunkte und Skelett sichtbar | M, **zusammen mit M4** |
| A2 | Einzelbild, Zeitlupe, feste Ansichten vorn, Seite, hinten, Aufnahme als Bildreihe | S |
| A3 | Laden ohne Ruckler, Vorausladen des Nachbarn | S |
| A4 | Lichtstimmungen aller Regionen | S, mit L2 |
| A5 | Katalog und Herkunft, automatische Aufnahme neuer Inhalte | M |
| A6 | Vorher und nachher mit Schieber, Freigabeknopf mit Notiz | M |
| A7 | Hörprobe mit Bewertung | S |
| A8 | Formen, Verwandlung, Ausrüstung kombinieren | M, Phase 3 |

## Regeln

- Keine Dienste oder Pakete, die Geld kosten, ohne deine Freigabe. Keine Inhalte aus Loot Launch, Destroy All oder Abyssal.
- Alte Fassungen bleiben über Parameterstände abrufbar.
- Fertige Dateien werden nie von Hand geändert.
- Jede Änderung an der Werkzeugumgebung steht mit Fassung in der Dokumentation.
