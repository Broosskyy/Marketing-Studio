# Übergabe (Stand 02.01.2027, abends)

3D-Spiel „Affenkäfig: Mendig“, Godot 4.8. Branch: `claude/youthful-keller-x58mkh`, Ordner `casual-games/affenkaefig/`.
Technik, Bau und Quellen stehen in `README.md`. Hier steht, wo die Arbeit gerade ist.

## Was gewünscht ist

- Offene Welt Mendig nach echten Geodaten, Festival am Flugplatz 11./12. Juni 2027, Story, Battle Royale, Online.
- Neues Ziel: Grafik Richtung GTA 5/6, bis 4K/8K und 120 bis 240 Bilder je Sekunde, vor allem online: mindestens 10.000 Spieler und 100.000 Einwohner mit vielen Aktionen auf einer Karte,
  **auch im Browser**. Grafik nie herunterschrauben, sondern hoch. Dem Nutzer ist gesagt: alles zusammen (GTA 6, 8K, 240 Bilder, Browser) schafft heute kein Rechner, 10.000 Spieler und 100.000 Einwohner gehen.
- Dass jeder nur seine Umgebung geschickt bekommt, hat der Nutzer bestätigt.

## Stand

- **Online:** eine Welt für alle, dazu Räume mit Code. Aufbau, Messwerte und Grenzen in `README.md`, Abschnitt Online.
- **Einwohner:** 100.000, 36 Tätigkeiten, `godot/einwohner.gd`. Ort und Tun folgen aus Nummer und Serverzeit, deshalb bei allen gleich.
- **Menschen:** zwölf realistische Figuren aus `tools/leute/` (MakeHuman-Grundnetz CC0, Stoff simuliert, Haarsträhnen, eigene Bemalung). Vier Stufen: rund 26.000, 9.000, 1.500 und 320 Dreiecke.
  Für die zwei groben Stufen verschmilzt `guss` alle Hüllen zu einer geschlossenen Haut, sonst reißen beim Vereinfachen Löcher. Ein Bau dauert rund eine Minute je Figur, höchstens drei zugleich (Speicher).
  Braucht `bpy`, `xatlas`, `scikit-image` und die MakeHuman-Daten aus dem PyPI-Paket `anny` (Ordner `data/mpfb2`, Umgebungsvariable `MH`). Nur diesen Ordner nehmen, andere Teile des Pakets sind nicht CC0.
- **Gorilla:** neue Spielfigur aus derselben Werkstatt wie die Menschen (`tier.py`, `putz.py`), elf Kostüme, auch als Riese hinter der Hauptbühne (`koloss.gd`). Die feinste Stufe lädt der Browser mit `foto.pck` nach.
- **Publikum:** feine Netze bekommen nur Leute in der Nähe (`_naehe` in `festival.gd` und `einwohner.gd`), Schatten werfen die groben. Vor der Hauptbühne sank die Last von 94 auf rund 40 Millionen Dreiecke je Bild.
- **Geprüfte Wege zu GTA-6-Grafik:** Godot bleibt. Raytracing-Abzweig von NVIDIA (MIT, Versuchsstadium, nur RTX-PC), DLSS 5 (nur RTX 50, über Streamline), Unreal mit Pixel Streaming (je Spieler und Stunde Serverkosten), WebGPU (in Godot noch nicht fertig),
  Drohnenaufnahmen als Gaussian Splats (GDGS, MIT, PC; braucht Aufnahmen vom Gelände).
- **Straßenmöbel:** Bänke, Tonnen, Stromkästen, Pflanzkübel, Cafétische, Felsen aus Poly Haven. `tools/modell/hol.py` holt, `tools/modell/moebel.py` packt nach `godot/data/moebel/`, `moebel.gd` setzt sie.
  Schon gepackt, aber noch nirgends aufgestellt: abgedecktes Auto (`plane`), Betonwand, Kiste, Klimagerät.
- **Grafikmenü:** Sparsam bis Ultra, Auflösung bis 8K, Begrenzung 30 bis 240 oder offen, Bildrate einblendbar.
- **Browser:** wieder auf dem Stand der Apps. Pflanzen, Autos, Möbel und Menschen kommen als eigene Pakete (`welt.pck`, `leute.pck`) vor dem Start. Nur die feinste Stufe der Menschen fehlt dort.

## Grafik: offen

1. Trecker, Kart, Motorrad und Monstertruck-Fahrwerk sind noch die alten Formen.
2. Ferne Bäume (`baumbild.bin`) sind noch die alten. Dächer wirken aus der Ferne flach, Haustüren sind nicht plastisch.
3. Weste, Rucksack und Cyber-Arm der alten Affen sind am neuen Gorilla noch nicht nachgebaut.
4. Verkehr und Aufträge sieht online noch jeder nur bei sich.

## Geprüft und nicht geprüft

- Alle Spieltests bestanden, nach dem Einbau der neuen Menschen und Möbel gelaufen: 1 (45), 2 (51), 3 (31), 4 (17, 11, 7), 5 (71), 6 (31, 10), 7 (25), 10 (70), 11 (50), 12 (49), 13 (26), 14 (21),
  gegen lokale Server 8 (36), 9 (26) und 15 (9, mit 1000 nachgestellten Spielern im Gedränge). Server: `online.mjs` 22, `online-royale.mjs` 23. Browserfassung startet in Chromium, Touch-Test ohne Fehler.
- Rechenzeit der Einwohner je Bild: 0,14 ms am Marktplatz, 0,35 ms am Festival (Handystufe).
- 10.000 Spieler nur mit nachgestellten Spielern auf einem Rechner gemessen (Zahlen in `README.md`), nie über das Internet.
- Nie geprüft: echtes Handy, echter PC mit Grafikkarte (also keine Bildrate, auch nicht für 4K, 8K oder 240), Gamepad, Ton nach Gehör. Windows- und Android-App sind gebaut, aber nicht auf Geräten gestartet (nur der Spielinhalt der Windows-Datei lief hier ohne Bild fehlerfrei).
- Ultra (Vulkan) ohne Grafikkarte klein gerendert: Das Streulicht braucht rund 45 Bilder, bis es eingeschwungen ist. Vorher sind Schatten fast schwarz, das ist kein Fehler.
- Artifact: https://claude.ai/artifact/57dBYoGnZwta8dcCo4TARb (letzte eigene Version `1798898186-a18c`). Dateien mit der Endung `.pck` bekommt dort nur, wer angemeldet und eingeladen ist.
  Für Besucher mit öffentlichem Link braucht das Spiel einen eigenen Webspeicher.

## Wartet auf den Nutzer

- Soll der Branch nach `main`? Gefragt, keine Antwort. Es gibt keinen Pull Request.
- Das Repo ist öffentlich. Wie man es privat stellt, wurde erklärt.
- Server und Webadresse für Online, offizielle Logos und Okay der Partner (die Schriftzüge sind eigene Entwürfe), fester Android-Schlüssel, für iPhone ein Mac mit Apple-Konto.

## Arbeitsumgebung

- Weg mit dem alten Container: Godot 4.8 samt Exportvorlagen, Android-SDK, Blender-Umgebung, Poly-Haven-Downloads und der Test-Signaturschlüssel.
  Eine neu signierte Android-App lässt sich deshalb nicht über die alte installieren, die alte muss vorher runter.
- Blender kommt als Python-Modul von PyPI (`bpy` 5.3.1). Poly Haven war erreichbar, `ambientcg.com` und `download.blender.org` waren gesperrt.
- Tests: `GODOT=... tools/spieltests.sh "1 2 3 5"`. Bilder: `GODOT=... tools/ansicht.sh neu 1,4,6`, Handy-Ansicht mit `M=gl_compatibility Q=1`. Ohne Grafikkarte dauern PC-Bilder 2 bis 3 Minuten, Handy-Bilder unter einer.

## Fallen

- Handy-Renderer: MultiMesh mit `use_custom_data` ohne `use_colors` liefert zufällige Farben (Bäume wurden schwarz). Farbe ausdrücklich weiß setzen. Änderungen an Pflanzen und Licht in beiden Renderern ansehen.
- `tools/leute` und das Spiel nicht zugleich laufen lassen, der Speicher (16 GB) reicht dafür nicht.
- Rückseiten: Godot dreht bei `cull_disabled` die Normale um, Blattkarten müssen das zurückdrehen, sonst werden sie schwarz.
- GDScript: Einzeiler `for/if/while: a; b` nehmen den Rest der Zeile mit, danach darf nichts eingerückt folgen. `var x := <ohne Typ>` ist ein Fehler.
- Godot-Skripte mit `-s` brauchen am Ende `quit()`, sonst hängen sie.
