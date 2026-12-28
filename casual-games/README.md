# Casual Games

Eigenständige Spiele mit Godot 4.8 (Compatibility-Renderer). Nichts hier gehört zu Loot Launch oder den Kinderspielen: eigene Programme, eigene Spielstände, eigene Einträge in den Stores.

| Spiel | Ordner | Stand |
| --- | --- | --- |
| **Destroy Everything** | [`destroy-everything`](destroy-everything) | Mech-Arena im Hochformat: World Eater, Tower Defense, Minispiele. Browserfassung veröffentlicht. |
| **Block City** | [`block-city`](block-city) | 3D-Stadt aus Blöcken im Querformat: Letzter gewinnt, Team, Duell, Freies Bauen. Gegen Computer-Kämpfer, ohne Internet. Noch nicht veröffentlicht; Arbeitstitel. |

Was vor einer Veröffentlichung zu tun ist, steht in [`destroy-everything/docs/05_LAUNCHPLAN.md`](destroy-everything/docs/05_LAUNCHPLAN.md) (für beide Spiele) und in den Ordnern `docs/store` der Spiele.

## Regeln

- Beide Spiele bleiben getrennt: kein gemeinsamer Code, kein gemeinsamer Spielstand. Gemeinsam ist nur die Browserseite (Block City liegt dort im Unterordner `block-city/`).
- Kein Kaufen von Vorteilen, keine bezahlten Zufallsgewinne, keine erzwungene Werbung. Computer-Gegner heißen auch so.
- Veröffentlicht wird nur von Hand und nur nach ausdrücklicher Freigabe. Ein Push baut nur.
- Keine Zugangsdaten, Schlüssel oder persönlichen Daten im Repository. Videos und Aufnahmen ebenfalls nicht.

## Prüfen und bauen

| Ablauf auf GitHub | Zweck |
| --- | --- |
| `casual-games-web.yml` | Tests und Browserfassung beider Spiele; veröffentlicht nur von Hand auf `main` |
| `destroy-everything-native.yml`, `block-city-builds.yml` | Windows- und Android-Testfassungen |
| `destroy-everything-release.yml`, `block-city-release.yml` | Pakete für Google Play (lädt nie selbst etwas hoch) |
| `destroy-everything-device.yml`, `block-city-device.yml` | die echte App in Android-Emulatoren |
| `destroy-everything-online.yml` | Server und Website von Destroy Everything |

Lokal: `godot --headless --path <Spiel> --import`, danach die Tests in `<Spiel>/tests`.
