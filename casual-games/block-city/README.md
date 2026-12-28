# Block City (Block-Stadt)

Eigenständiges 3D-Spiel im Querformat: eine Stadt aus Blöcken, 14 Computer-Kämpfer, vier Modi. Offline, ohne Käufe, ohne Werbung. Godot 4.8.

- **Eigenständig:** eigene App (`com.broosskyy.blockcity`), eigener Spielstand (`user://block_city.json`), eigener Store-Eintrag. Kein Bezug zu Destroy Everything oder Loot Launch.
- **Name und Paketname sind vorläufig.** Beides muss vor dem ersten Hochladen bei Google Play feststehen, der Paketname lässt sich danach nie mehr ändern.

| Ordner | Inhalt |
|---|---|
| `main.gd` | Start, Schriften, Ton, Speichern |
| `core/` | Regeln (`city_fight.gd`), Welt (`block_world.gd`), Spielstand (`progress.gd`), Ton |
| `ui/` | Bildschirm (`city_view.gd`), 3D-Bild (`city_3d.gd`, `city_blocks.gd`, `city_models.gd`), Figur, Datenschutz |
| `tests/` | `checks.gd` (Regeln, Spielstand, Ablauf), `pages.gd` (alle Seiten in sieben Bildschirmformen) |
| `tools/brand/` | Icon, Startbild und Vorschaubild, aus dem Spiel gezeichnet |
| `docs/store/` | Store-Texte, Datenschutz, Play-Console-Antworten, Bilder |

```
godot --headless --path . --import
godot --headless --path . --script res://tests/checks.gd
xvfb-run -a -s "-screen 0 1400x1000x24" godot --path . --rendering-driver opengl3 --script res://tests/pages.gd
```

GitHub Actions (alle von Hand gestartet, nichts davon veröffentlicht etwas): `Block City builds` (Tests, Browser, Windows, Test-APK), `Block City on Android devices` (Emulatoren), `Block City Android release (AAB)` (Store-Paket). Die Browser-Version geht nur zusammen mit der Webseite online (`Casual Games web preview`, Unterordner `/block-city/`).

Regeln: kein Pay-to-win, keine bezahlten Zufallsinhalte, keine erzwungene Werbung. Farben ändern nur das Aussehen. Computer-Kämpfer heißen auch so. Die Sicht dreht sich nie von selbst.
