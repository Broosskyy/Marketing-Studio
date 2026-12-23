# Android

## Stand

**Es gibt noch keine APK.** Unitys Android-Modul fehlt auf dem PC. Der offizielle Installer ist geladen und geprüft, sein Start braucht aber eine Administrator-Bestätigung, und die Abfrage wurde abgebrochen oder ist abgelaufen. Ich habe das nicht umgangen und nicht wiederholt.

| Baustein | Stand |
|---|---|
| Unity 6000.3.31f1 | vorhanden |
| **Android Build Support** | **geladen, Signatur von Unity Technologies gültig, MD5 stimmt, nicht installiert** |
| Android SDK, Plattform 35 und 36 | vorhanden, Lizenz schon früher angenommen |
| NDK r27c (27.2.12479018), von Unity verlangt | geladen, SHA-1 geprüft, entpackt |
| JDK 17 | vorhanden |
| Projekteinstellungen | ARM64, IL2CPP, ab Android 8.0 (API 26), Querformat in beide Richtungen, Texturen in ASTC, Kennung `works.meridian.nexusascension`, Versionsnummer 204 |
| `build.ps1 -Android` | findet SDK, NDK und JDK jetzt selbst. **Ungetestet**, solange das Modul fehlt |
| Berührungssteuerung | im Code vorhanden, nie auf einem Gerät benutzt |

## Weiter geht es so

1. Du bestätigst einmal die Administrator-Abfrage von „Unity Technologies“. Belegt werden rund 7 GB unter `C:\Program Files\Unity\Hub\Editor\6000.3.31f1`.
2. Ich baue die APK nach `Unity\Builds\Android\NexusAscension.apk` und ergänze hier Größe, SHA-256 und Prüfungen des Pakets.
3. Erst danach folgt ein Test auf einem **echten** Gerät. Ein Emulator auf dem PC prüft höchstens Start und Bedienung, nicht Leistung und Wärme. Außerdem läuft er mit einer anderen Prozessorart als ARM64.

## Lieferangaben

| Angabe | Wert |
|---|---|
| Pfad | `C:\Nexus\project-nexus\Unity\Builds\Android\NexusAscension.apk` |
| Größe, SHA-256 | offen, noch nicht gebaut |
| Version | 0.2.4 (204) |
| Mindestanforderung | Android 8.0, 64 Bit ARM, Vulkan oder OpenGL ES 3.1. Empfohlen 6 GB Arbeitsspeicher, **nicht gemessen** |
| Architektur | nur ARM64 |
| Getestet auf einem Gerät | **nein** |

## Signatur

Die Test-APK bekommt den üblichen Debug-Schlüssel, den die Android-Werkzeuge lokal erzeugen. Sie lässt sich damit installieren, aber nicht veröffentlichen. Ein eigener Schlüssel für spätere Veröffentlichung wird außerhalb des Projektordners angelegt, das Passwort vergibst du. **Schlüssel und Passwort kommen nie ins Repository.**

## Installation auf dem Handy (sobald es die APK gibt)

1. Datei per USB oder Cloud auf das Handy kopieren.
2. In der Dateiverwaltung öffnen. Android fragt, ob diese App Programme installieren darf. Nur für diesen Vorgang erlauben.
3. Installieren und starten. Der erste Start dauert länger.
4. Rückmeldung: Modell, Android-Fassung, Bildrate laut Anzeige, Wärme nach zehn Minuten, unlesbare Texte.

## Bedienung

Heute liegen mehr als 20 runde Tasten gleichzeitig auf dem Schirm. Das ist zu viel. Zielbild:

- **Links:** Joystick, nach vorn gezogen hält er den Sprint.
- **Rechts:** Kamera durch Wischen, eine große Angriffstaste, darum Springen, Ausweichen, Zielen.
- **Eine** Taste „Kraft“, die beim Halten vier Fähigkeiten auffächert.
- Fliegen: Sprung doppelt, danach Höhe über Neigung der Kamera, Boost durch Halten.
- Kontexttaste für Benutzen, Greifhaken, Einsteigen.
- Tasten verschiebbar, Größe einstellbar, Profile für Fuß, Flug und Fahrzeug.
- Sichere Ränder (Kameraloch, runde Ecken), 16:9 bis 21:9, Controller blendet Tasten aus.

## Erwartete Hürden

| Hürde | Weg |
|---|---|
| Paketgröße: rund 500 MB Rohinhalte, alles in `Resources` | erst messen. Danach Regionspakete aus Phase 4. Kein Inhalt wird für das Handy gelöscht |
| Eigene Shader mit vielen Varianten | Varianten zählen, für das Handy eigene Stufe |
| Häuser mit 12 bis 31 Materialien | Materialatlas, gilt auch für Windows |
| Viele Lampen gleichzeitig | Lichtsonden aus Phase 1 |
| Viele Passanten und Fahrzeuge | Dichte je Profil, vorhanden |
| Wärme | Grenze von 30 Bildern, automatische Auflösung, vorhanden und ungetestet |

## Reihenfolge

| Schritt | Inhalt | Umfang |
|---|---|---|
| H1 | APK bauen, Paket prüfen (Signatur, Architektur, kein WebView) | S |
| H2 | Start auf einem echten Gerät, Protokoll lesen, Abstürze beheben | M |
| H3 | Bedienung nach dem Zielbild | M, nach Phase 1 |
| H4 | Messung auf schwachem und starkem Gerät | S |
| H5 | Budgets je Profil festschreiben, ab dann Teil jeder Phase | S |

Der Windows-Build wird dadurch nicht verändert. Für das Handy ist das Profil auf höchstens *High* begrenzt.
