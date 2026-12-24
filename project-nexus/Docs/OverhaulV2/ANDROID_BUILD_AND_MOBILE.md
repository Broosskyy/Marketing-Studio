# Android

## Stand

**Es gibt noch keine APK, und nichts davon lief bisher auf einem Handy.** Unitys Android-Modul fehlt auf dem PC. Der Installer liegt bereit, sein Start braucht eine Administrator-Bestätigung. Alles, was ohne das Modul geht, ist vorbereitet.

| Baustein | Stand | Woher ich das weiß |
|---|---|---|
| Unity 6000.3.31f1 | vorhanden | Ordner geprüft |
| **Android Build Support** | **nicht installiert**, Installer (1,56 GB) geladen | Signatur „Unity Technologies SF“ gültig |
| Android SDK, Plattform 35 und 36 | vorhanden | Werkzeuge gestartet |
| NDK r27c (27.2.12479018), von Unity verlangt | vorhanden | Ordner geprüft |
| JDK 17 | vorhanden | gestartet |
| Baumethode, Einstellungen, Rechte, Signatur, Prüfbericht | geschrieben | Prüfbericht und Schlüssel mit einer winzigen Probe-APK ausprobiert, 7 von 7. Der Unity-Teil ist **ungetestet**, solange das Modul fehlt |
| Code für Android | übersetzt fehlerfrei | Übersetzungsprüfung mit den Android-Schaltern, kein echter Android-Build |
| Touch-Bedienung | neu | auf Windows mit simulierten Fingern gespielt, siehe unten |
| Leistung auf einem Handy | **unbekannt** | geht nur mit einem Gerät |

## Was der Besitzer tun muss

Das ist alles. Den Rest macht ein einziger Befehl.

1. **Administrator-Abfrage bestätigen.** Windows fragt, ob „Unity 6000.3.31f1 Android Support Installer“ Änderungen am Gerät vornehmen darf. Als Herausgeber muss dort **Unity Technologies SF** stehen. Steht dort etwas anderes oder „Unbekannt“: Nein wählen.
2. **Falls ein Fenster mit Lizenzbedingungen erscheint:** selbst lesen und entscheiden. Das bestätigt niemand für dich. Der Zielordner bleibt `C:\Program Files\Unity\Hub\Editor\6000.3.31f1`. Belegt werden rund 7 GB, frei sind 65 GB.
3. **Internet für den ersten Bau erlauben.** Unity baut APKs mit dem Werkzeug Gradle. Es lädt beim ersten Mal wahrscheinlich Bausteine von Google und Maven nach. Auf diesem PC lag davon noch nichts. Danach geht es ohne Internet.
4. **Später auf dem Handy:** die Installation einer Datei von außerhalb des Play Store erlauben, siehe „Installation auf dem Handy“.

Danach baut dieser Befehl die APK und prüft sie:

```powershell
cd C:\Nexus\project-nexus
.\build.ps1 -Android -SkipBuild
```

Der erste Bau dauert lange, weil Unity alle Texturen und Shader für das Handy neu umwandelt. Fehlt etwas, bricht der Befehl mit einem Satz ab, der sagt, was fehlt. Eine alte APK bleibt nach einem Fehler nicht liegen.

## Lieferangaben

`Tools\android\report.ps1` schreibt sie nach jedem Bau in `Unity\Builds\Android\NexusAscension.txt`. Der Bericht endet mit einem Fehler, wenn ein Recht zu viel, eine zweite Prozessorart oder keine gültige Signatur in der Datei ist.

| Angabe | Wert |
|---|---|
| Pfad | `C:\Nexus\project-nexus\Unity\Builds\Android\NexusAscension.apk` |
| Größe, SHA-256 | offen, noch nicht gebaut |
| Version | die Version des Spiels, dazu eine Nummer aus ihr (0.2.4 wird 204) |
| Mindestanforderung | Android 8.0, 64-Bit-ARM, Vulkan oder OpenGL ES 3.2. Empfohlen 6 GB Arbeitsspeicher, **nicht gemessen** |
| Architektur | nur ARM64 |
| Form | **eine** installierbare APK, kein AAB, keine Zusatzdatei, keine Webseite in einer Hülle |
| Rechte | Internet und Netzwerkstatus (Online-Modus), Vibration. Kein Zugriff auf Dateien, Kamera, Mikrofon, Standort, Kontakte |
| Auf einem Gerät getestet | **nein** |

## Signatur

`Tools\android\key.ps1` legt beim ersten Bau einen Testschlüssel an, in `private\android`. Diesen Ordner nimmt Git nicht auf. Das Passwort ist zufällig, wird nie angezeigt und liegt verschlüsselt für dein Windows-Konto daneben. **Beide Dateien aufheben:** ohne sie lässt sich eine neue APK nicht über die alte installieren. Dann hilft nur Deinstallieren, und der Spielstand ist weg.

Für eine Veröffentlichung im Play Store ist dieser Schlüssel nicht gedacht. Den legst du später selbst an.

## Installation auf dem Handy

Für Menschen ohne Vorwissen. Es braucht ein Handy ab Android 8.0 und etwa doppelt so viel freien Speicher, wie die Datei groß ist.

1. Handy mit dem USB-Kabel an den PC stecken. Auf dem Handy die Meldung „USB“ antippen und **Dateiübertragung** wählen.
2. Am PC im Explorer das Handy öffnen und `NexusAscension.apk` in den Ordner **Download** kopieren.
3. Auf dem Handy die App **Dateien** (manchmal „Eigene Dateien“) öffnen, **Download** wählen und die Datei antippen.
4. Android fragt, ob diese App Programme installieren darf. **Einstellungen** antippen, den Schalter einschalten, zurückgehen.
5. **Installieren** antippen. Meldet Play Protect eine unbekannte App, ist das bei einer selbst gebauten Datei normal. „Trotzdem installieren“ steht oft unter „Weitere Details“.
6. Den Schalter aus Schritt 4 wieder ausschalten.
7. Spiel starten und das Handy quer halten. Der erste Start dauert länger.

Hilfreich als Rückmeldung: Modell, Android-Version, ruckelt es, wird es nach zehn Minuten heiß, welche Texte sind zu klein, welche Knöpfe liegen schlecht.

Wer sich auskennt, nimmt `Tools\android\install.ps1`. Es prüft das angeschlossene Handy, installiert und startet. Mit `-Test touch` spielt der Testbot auf dem Handy und holt Bericht und Bilder zurück.

## Bedienung

- **Linker Daumen:** ein Steuerkreis, der dort beginnt, wo der Daumen aufsetzt. Über den Rand hinaus geschoben wird gesprintet, im Flug beschleunigt.
- **Rechter Daumen:** Wischen dreht den Blick. Der große Knopf schießt, und beim Halten zielt derselbe Daumen weiter. Darum herum liegen Springen, Ausweichen, Klinge, Zielen.
- **Kräfte, Verwandlungen, Ausrüstung:** je ein Knopf, der beim Drücken aufgeht. Hinrutschen und loslassen, oder zweimal tippen.
- **Knöpfe nach Lage:** zu Fuß, Flug, Auto, Panzer, Läufer, Brett, Bauen, Spielautomat, Online. Was gerade nichts bewirkt, ist nicht zu sehen.
- **Knopf für Dinge in Reichweite:** erscheint mit Text, zum Beispiel „Öffnen“.
- **Doppeltippen** erfasst einen Gegner. In Gesprächen geht Tippen weiter.
- **Einstellungen, Seite „Touch“:** Blicktempo getrennt fürs Zielen, Größe, Sichtbarkeit, Linkshänder, vier Kräfte nebeneinander, fester Steuerkreis, Vibration. „Knöpfe verschieben“ öffnet einen Editor für jede Lage. Alles wird gespeichert.
- **Menüs** sind dieselben wie am PC. Auf dem Handy wächst jede Schaltfläche auf mindestens 48 dp (rund 8 mm), und was nicht passt, lässt sich ziehen.
- **Controller:** Sobald einer benutzt wird, verschwinden die Knöpfe. Eine Berührung holt sie zurück.
- **Zurück-Taste** öffnet die Pause und geht in Menüs eine Seite zurück. Im Titelbild legt sie das Spiel in den Hintergrund.
- **Anruf oder App-Wechsel:** Das Spiel pausiert, lässt alle Knöpfe los und speichert.

### Geprüft mit simulierten Fingern

@@TOUCH@@

## Bildqualität und Schonung des Geräts

Das Handy wählt beim ersten Start selbst, nach Arbeitsspeicher und Prozessor. Höher als *High* geht es dort nicht. Am PC ändert sich dadurch nichts.

| Profil | Gedacht für | Bildpunkte vor dem Hochrechnen | Schatten bis | Lampen | Partikel |
|---|---|---:|---:|---:|---:|
| Very low | unter 4 GB Speicher | 0,62 Mio. | 28 m, 512 | 2 | 25 % |
| Low | 4 bis 6 GB | 0,95 Mio. | 45 m, 1024 | 3 | 40 % |
| Medium | ab 6 GB, schneller Prozessor | 1,35 Mio. | 75 m, 1024 | 6 | 60 % |
| High | nur auf Wunsch | 2,1 Mio. | 110 m, 2048 | 9 | 80 % |

- **Bildrate:** 30 oder 60, auf schnellen Displays auch 40, 45, 90 oder 120. Vorgabe 60, auf schwachen Geräten 30. Mehr kostet Akku und Wärme und bleibt deine Wahl.
- **Wärme:** Das Spiel fragt Android alle fünf Sekunden. Wird es warm, sinken erst Bildrate und Bildpunkte, dann Partikel und Profil. Kühlt es ab, kommt alles zurück. Sensorwerte gibt es ab Android 10.
- **Speicher:** Warnt Android, speichert das Spiel, halbiert die Texturen und räumt auf, bevor das System es beendet.
- **Texturen:** ASTC. Orte und Gesichter bis 1024, Kleidung 512, Symbole in höchster Güte.
- **Laden:** in Schritten von höchstens 0,03 Sekunden mit Fortschrittsbalken. Entferntes wird nachgeladen.

### Aufwand der Profile, gemessen auf Windows

@@PROFILES@@

## Technische Entscheidungen

| Thema | Entscheidung | Grund |
|---|---|---|
| Skripte | IL2CPP, nur ARM64 | jedes Handy ab etwa 2017, schneller als Mono |
| Android-Version | ab 8.0 (API 26), gebaut für 15 (API 35) | Vibration in Stufen, Symbole in zwei Ebenen |
| Grafik | Vulkan, sonst OpenGL ES 3.2 | ältere Treiber lehnt Unity ab |
| Code kürzen | niedrige Stufe, eigene Liste | Spielstände, Dialoge und die Verschlüsselung des Online-Modus werden über Namen gefunden |
| Zurück-Geste | Rand am Steuerkreis ausgenommen | sonst schließt der Daumen das Spiel |
| Kameraloch | Bild läuft darunter durch, Bedienung bleibt daneben | |

### Shader und Einstellungen

@@CHECK@@

## Grenzen

- **Online:** Auf einem Handy lässt sich ein Raum eröffnen, er endet aber, sobald das Spiel in den Hintergrund geht. Für längere Runden hostet besser ein PC. Handy gegen PC wurde nie ausprobiert.
- **Größe:** Geschätzt 400 bis 600 MB, sicher erst nach dem Bau. Grundlage: 137 MB Texturen in ASTC, Modelle gepackt rund 220 MB, dazu Klang, Code und Shader. Der Windows-Build hat 1,1 GB. Der Play Store nimmt so große Dateien nur geteilt an, für die direkte Installation gilt das nicht.
- **Emulator:** prüft höchstens Start und Bedienung. Leistung und Wärme zeigt er nicht, und er läuft mit einer anderen Prozessorart.
- **Handhabung:** Ob sich die Knöpfe gut anfühlen, kann nur eine Hand auf Glas beurteilen.

## Nächste Schritte

| Schritt | Inhalt | Braucht |
|---|---|---|
| H1 | Modul installieren, APK bauen, Bericht hier eintragen | Administrator-Bestätigung |
| H2 | erster Start auf einem echten Handy, Protokoll lesen, Fehler beheben | ein Handy |
| H3 | Profile messen: schwaches und starkes Gerät, je 15 Minuten | zwei Handys |
| H4 | Zahlen der Profile nachstellen, danach fester Teil jeder Phase | Ergebnisse aus H3 |
