# Übergabe (Stand 02.01.2027)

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
- **Straßenmöbel:** Bänke, Tonnen, Stromkästen, Pflanzkübel, Cafétische, Felsen aus Poly Haven. `tools/modell/hol.py` holt, `tools/modell/moebel.py` packt nach `godot/data/moebel/`, `moebel.gd` setzt sie.
  Schon gepackt, aber noch nirgends aufgestellt: abgedecktes Auto (`plane`), Betonwand, Kiste, Klimagerät.
- **Grafikmenü:** Sparsam bis Ultra, Auflösung bis 8K, Begrenzung 30 bis 240 oder offen, Bildrate einblendbar.
- **Browser:** wieder auf dem Stand der Apps. Pflanzen, Autos, Möbel und Menschen kommen als eigene Pakete (`welt.pck`, `leute.pck`) vor dem Start. Nur die feinste Stufe der Menschen fehlt dort.

## Grafik: offen

1. Trecker, Kart, Motorrad und Monstertruck-Fahrwerk sind noch die alten Formen. Die Affen sind noch die alten Modelle.
2. Kurzes Gras zeigt von oben noch kantige Büschel. Ferne Bäume (`baumbild.bin`) sind noch die alten.
3. Feinere Oberflächen (2k) für den PC, plastische Dachkanten und Haustüren.
4. Verkehr und Aufträge sieht online noch jeder nur bei sich.

## Geprüft und nicht geprüft

PRUEFSTAND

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
