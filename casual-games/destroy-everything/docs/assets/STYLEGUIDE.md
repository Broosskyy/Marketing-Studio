# Styleguide Grafik · Destroy Everything

Gilt für alle Wellen. Referenzbild des Bestands: `referenz_bestand.png` (Ausschnitte der aktuellen Grafiken und Spielszenen).

## Look in einem Satz
Detaillierter Cartoon-Stil mit **Industrie-Sci-Fi-Look**, wie der Bestand (`referenz_bestand.png`): abgenutztes lackiertes Metall, Rost, Nieten, gelb-schwarze Warnstreifen, **cyan leuchtende Lichter und Visiere**, dicke dunkle Kontur, lesbare Silhouetten auf dunklem Spielfeld. Kein Fotorealismus, kein Pixel-Art, kein Anime.

## Perspektive
- **3/4-Draufsicht, etwa 30° geneigt** für alle Spielfeldobjekte. Man sieht Dach bzw. Oberseite und die Vorderseite.
- Figuren: Spieler schaut **nach rechts**, Gegner und Bosse **nach links**. Das Spiel spiegelt bei Bedarf.
- Icons und Beute: frontal, leicht schräg.
- Effekte: reine Draufsicht, radial.

## Größenverhältnisse (Spielwelt, relativ zu Spieler MK1 = 1.0)
| Klasse | Größe | Zielauflösung |
|---|---|---|
| Kleinkram (Kiste, Fass) | 0.6–0.8 | 256 |
| Gegner | 0.8–1.2 | 384 |
| Fahrzeuge, Container | 1.2–1.8 | 384 |
| Spieler MK1 → MK6 | 1.0 → 3.0 (Code skaliert, Grafik immer 512) | 512 |
| Gebäude | 2.5–4 | 512 |
| Bosse | 3–5 | 512 |
| Icons | – | 256 |

Innerhalb eines Blattes alles im **gleichen Maßstab pro Klasse** zeichnen.

## Kontur, Licht, Schatten
- Kontur: `#0d1424`, etwa 1.5 % der Bildbreite (8 px bei 512).
- Licht von **oben links**. Schattenton etwa 25 % dunkler, Glanzpunkt oben links.
- Kontaktschatten: kleine weiche Ellipse direkt unter dem Objekt, 30 % Deckkraft. Kein langer Schlagschatten.
- Leuchtende Teile (Kerne, Augen, Energie) mit sanftem Glow innerhalb der Zelle.

## Paletten
| Familie | Hauptfarben | Einsatz |
|---|---|---|
| Spieler | je MK-Stufe eigene Lackfarbe (Blau, Rot, Gelb, Weiß-Rot, Grün, Lila-Gold); immer cyan Visier `#5ff2ff` + Warnstreifen | Mech |
| Gegner | Rot `#ff5d62` `#b3263a`, Stahl `#5b6680`, Augen `#ff9a3c` | alle Feinde |
| Boss | Rot, Lila `#9b6dff`, Dunkelmetall `#2a3146` + Weltakzent | Bosse |
| Welt | Rost `#b8643a`, Holz `#a8743f`, Beton `#8d94a3`, Metall `#6f7b94` | Props, Gebäude |
| Beute | Gold `#ffb52e`, Blau `#3d9bff`, Lila `#9b6dff` | Pickups, Truhen |
| Effekte | Kern `#fff6c8`, Orange `#ff9a3c`, Rot `#ff5d62`, Frost `#8fe3ff` | FX |
| Seltenheit | Grau `#9aa6bf` · Grün `#3fd174` · Blau `#3d9bff` · Lila `#9b6dff` · Gold `#ffb52e` | Common bis Mythic |
| UI-Grund | Slate `#2f3f60` `#1a2439` | Panels (im Code) |

Weltakzente: Schrottplatz Rost, Reaktor Cyan `#4fe3ff`, Hafen Gelb `#ffd23e`, Frost `#8fe3ff`, Magma `#ff7a1a`.

## Verboten
Schrift, Buchstaben, Zahlen, Logos, Wasserzeichen, Rahmen bzw. Gitterlinien zwischen Zellen, Objekte über Zellgrenzen, Hintergrundverläufe, Markenanspielungen.

## Technische Lieferung
- Blatt 1536 × 1024 PNG, Raster 4×2 (Zelle 384×512) oder 3×2 (512×512).
- Hintergrund transparent; ersatzweise Magenta `#FF00FF`.
- Je Objekt ≥ 10 % Rand zur Zellgrenze.
- Dateiname `wave01_sheetNN.png` nach `art/incoming/`. Den Rest erledigt `tools/asset_pipeline.py`.

## Tipps für ChatGPT
1. Prompt aus `WELLE_0X.md` 1:1 einfügen.
2. Bei Abweichung nachschieben: „Same sheet, keep everything, but fix cell N: …“.
3. Für Stiltreue: das erste gelungene Blatt (z. B. Blatt 01) als Bild an jeden weiteren Prompt anhängen, mit dem Satz „match the style of the attached image exactly“.
