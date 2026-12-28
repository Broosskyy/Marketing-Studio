# Play Console: Schritt für Schritt bis zum geschlossenen Test

Stand 28.12.2026, für die Offline-Ausgabe 1.0.0-beta.5 (Versionscode 14). Alle Antworten passen zu diesem Build. Google ändert Namen und Reihenfolge der Menüs ab und zu; maßgeblich ist, was die Console anzeigt.

**Was hier ✅ trägt, ist fertig. Was 👤 trägt, kannst nur du tun.**

## 1. Einmalig vorbereiten
| | Schritt | Wo |
|---|---|---|
| 👤 | Entwicklerkonto anlegen (einmalig 25 $, Ausweisprüfung kann einige Tage dauern) | play.google.com/console |
| 👤 | Handy bestätigen: Neue Privatkonten müssen zeigen, dass sie ein echtes Android-Handy haben (ab Android 10, nicht gerootet). QR-Code auf der Startseite scannen, in der App „Play Console“ auf „Bestätigen“ tippen | Play Console → Startseite |
| 👤 | Händlerstatus angeben (Pflicht, für neue Konten sofort), siehe unten | Play Console |
| 👤 | Upload-Schlüssel erzeugen und als drei Geheimnisse hinterlegen: `DE_UPLOAD_KEYSTORE_BASE64`, `DE_UPLOAD_KEY_ALIAS`, `DE_UPLOAD_KEY_PASSWORD` (Befehle unten) | GitHub → Settings → Secrets and variables → Actions → **Secrets** |
| 👤 | Drei Angaben hinterlegen: `DE_CONTROLLER` (Name und ladungsfähige Anschrift), `DE_CONTACT` (E-Mail), `DE_PRIVACY_URL` (Adresse aus Schritt 2) | ebenda → **Variables** |

- Name, Anschrift und E-Mail stehen danach öffentlich in der Datenschutzerklärung. Wer seine Privatadresse nicht zeigen will, klärt das vorher (z. B. Geschäftsadresse).
- **Paketname:** `com.broosskyy.destroyeverything`. Nach dem ersten Hochladen lässt er sich nie mehr ändern.
- **Händlerstatus:** Google fragt, ob du mit deinen Apps Geld verdienst oder verdienen willst (Käufe, Werbung, Preis). Als Händler zeigt Google Play deine Anschrift und Telefonnummer öffentlich, laut Google ab 01.03.2027. Falsche Angaben verstoßen gegen den Vertrag mit Google. Die Offline-Ausgabe verkauft nichts, geplant sind Käufe aber: im Zweifel vorher beraten lassen und den Status ändern, bevor Käufe oder Werbung dazukommen.
- **Käufe:** Erst mit der Online-Ausgabe. Zahlungsprofil, Produkte, Testkäufer und Schlüssel stehen Schritt für Schritt in `docs/13_GOOGLE_KAEUFE.md`.

**Upload-Schlüssel erzeugen (Windows, PowerShell; vorher Java 17 installieren, z. B. Temurin):**
```powershell
cd $HOME
keytool -genkeypair -v -keystore upload.keystore -alias upload -keyalg RSA -keysize 2048 -validity 10000
[Convert]::ToBase64String([IO.File]::ReadAllBytes("$HOME\upload.keystore")) | Set-Clipboard
```
Danach liegt der Wert für `DE_UPLOAD_KEYSTORE_BASE64` in der Zwischenablage. `DE_UPLOAD_KEY_ALIAS` ist `upload`, `DE_UPLOAD_KEY_PASSWORD` ist das eben gewählte Passwort. Auf Mac und Linux: derselbe erste Befehl, dann `base64 < upload.keystore | tr -d '\n'`.

- Schlüssel und Passwort niemals in einen Chat, eine E-Mail oder ins Repository. Den Schlüssel zweimal sichern. Geht er verloren, kann Google den Upload-Schlüssel auf Antrag zurücksetzen; das dauert.

## 2. Datenschutzerklärung online stellen
- ✅ Der Web-Build schreibt `datenschutz.html` neben das Spiel, sobald `DE_CONTROLLER` und `DE_CONTACT` gesetzt sind. Text: `DATENSCHUTZ.md` (Entwurf, keine Rechtsberatung).
- 👤 Veröffentlichung freigeben. Danach liegt sie unter `https://broosskyy.github.io/Marketing-Studio/datenschutz.html`. Diese Adresse kommt in `DE_PRIVACY_URL` und in die Play Console.
- ✅ Google verlangt den Hinweis auch in der App: Einstellungen → „Datenschutz & Lizenzen“. Adresse und Kontakt erscheinen dort automatisch, sobald die Variablen gesetzt sind.

## 3. Store-Paket bauen
- GitHub → Actions → „Destroy Everything Android release (AAB)“ → Run workflow, Ausgabe **offline**.
- Im Ergebnis muss `SIGNING.txt` **store** nennen. Steht dort etwas anderes, fehlen die Geheimnisse und Google lehnt die Datei ab.
- ✅ Der Lauf prüft Zielversion 36, 16-KB-Speicherseiten, Berechtigungen und die Spieltests. Er lädt nichts hoch.

## 4. App anlegen
| Feld | Eintrag |
|---|---|
| Name | Destroy Everything |
| Standardsprache | Deutsch, dazu Englisch |
| App oder Spiel | Spiel |
| Kostenlos oder kostenpflichtig | Kostenlos (lässt sich später nicht auf kostenpflichtig ändern; Käufe im Spiel bleiben möglich) |

## 5. App-Inhalte (Fragebögen)
| Formular | Antwort |
|---|---|
| Datenschutzerklärung | Adresse aus Schritt 2 |
| Werbung | Nein |
| App-Zugriff | Alle Funktionen sind ohne Anmeldung zugänglich |
| Altersfreigabe (IARC) | Kategorie Spiel. Gewalt: ja, gegen Maschinen/Roboter, Comic-Stil, kein Blut. Sexuelle Inhalte, Schimpfwörter, Drogen, Glücksspiel: nein. Nutzer können miteinander kommunizieren: nein. Standort teilen: nein. Käufe: nein. |
| Zufallsinhalte gegen Geld | Nein. Truhen gibt es nur durch Spielen, nichts davon ist käuflich. |
| Zielgruppe | 13–15, 16–17, 18+ (keine Altersgruppe unter 13, sonst gelten die Regeln für Kinder-Apps) |
| Datensicherheit | Keine Daten erhoben, keine Daten geteilt |
| Nachrichten-App, Gesundheit, Finanzen, Behörde | jeweils Nein |
| Werbe-ID | Nein |

## 6. Store-Eintrag
- ✅ Texte DE/EN: `STORE_TEXTE.md`. Bilder, Icon, Vorschaubild: `screenshots/` (Reihenfolge steht in `STORE_TEXTE.md`).
- 👤 Kontakt-E-Mail eintragen. Kategorie: Action.

## 7. Geschlossener Test
- 👤 Testen → Geschlossener Test → Track anlegen → AAB hochladen → Länder wählen → Testerliste (E-Mail-Adressen der Google-Konten) → zur Prüfung senden.
- Regel für private Konten, die nach dem 13.11.2023 angelegt wurden: **mindestens 12 Tester, 14 Tage ohne Unterbrechung angemeldet.** Wer aussteigt und wiederkommt, zählt von vorn. Lade deshalb besser 15–20 Leute ein.
- Google achtet auch darauf, ob die Tester wirklich spielen. Danach beantragst du den Zugang zur Veröffentlichung; die Prüfung dauert meist bis zu sieben Tage.

**Text für die Tester (kopieren):**
> Hi! Ich teste mein Handyspiel Destroy Everything und brauche dich 14 Tage lang dabei.
> 1. Öffne den Link: [Test-Link aus der Play Console] und tippe auf „Tester werden“.
> 2. Installiere das Spiel über den Play Store und spiel ab und zu ein paar Runden.
> 3. Bitte 14 Tage lang nicht abmelden und nicht deinstallieren.
> Etwas kaputt? Im Spiel: Einstellungen → „Infos für Fehlermeldung kopieren“, in die Nachricht an mich einfügen und kurz schreiben, was passiert ist.
> Schon im Browser gespielt? Einstellungen → „Spielstand mitnehmen“.

## 8. APK direkt weitergeben
- Ohne Upload-Schlüssel bekommt jede APK einen neuen Wegwerf-Schlüssel und lässt sich nicht über die alte installieren.
- Google führt eine Prüfpflicht für Entwickler auch außerhalb des Play Store ein: seit 30.09.2026 in Brasilien, Indonesien, Singapur und Thailand, 2027 weltweit. Dafür brauchst du ein geprüftes Entwicklerkonto und einen registrierten Paketnamen; mit der Anlage im Play Store erledigst du beides an einer Stelle.

Quellen (Google; 23.12.2026, Handy-Bestätigung und Händlerstatus am 25.12.2026 über die Websuche): [Handy bestätigen](https://support.google.com/googleplay/android-developer/answer/14316361), [Händlerstatus](https://support.google.com/googleplay/android-developer/answer/17594752), [Testpflicht für neue private Konten](https://support.google.com/googleplay/android-developer/answer/14151465), [App zur Prüfung vorbereiten](https://support.google.com/googleplay/android-developer/answer/9859455), [Nutzerdaten und Datenschutzerklärung](https://support.google.com/googleplay/android-developer/answer/10144311), [Prüfpflicht für Entwickler](https://developer.android.com/developer-verification).
