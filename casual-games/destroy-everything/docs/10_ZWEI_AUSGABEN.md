# Zwei Ausgaben: zuerst offline, danach online

Stand 22.12.2026. Beide Ausgaben sind **dieselbe App**: gleicher Paketname, gleicher Spielstand, gleiche Versionsnummern. Die Online-Ausgabe kommt später als normales Update über die Offline-Ausgabe. Niemand muss neu installieren, niemand verliert etwas.

| | Offline-Ausgabe (zuerst) | Online-Ausgabe (kurz danach) |
|---|---|---|
| Inhalt | alle Einzelspieler-Modi, Skins zum Erspielen, Pass, Duell an einem Gerät | alles aus der Offline-Ausgabe, dazu Konto, Cloud-Speicher, Freunde, Gilden, Duelle, Live-Arena, Ranglisten, Weltboss, Online-Shop, Gutscheine, Postfach, Support |
| Internet-Berechtigung (Android) | nein | ja |
| Server | nicht nötig | nötig (Hosting, Kosten vorher freigeben) |
| Konto nötig | nein | nein, das Spiel läuft auch ohne Anmeldung |
| Käufe | keine | Oberfläche und Serverprüfung sind fertig, echte Käufe noch nicht (siehe unten) |
| Datenschutz | `docs/store/DATENSCHUTZ.md` | Entwurf: `docs/store/DATENSCHUTZ_ONLINE.md` |

## So wird gebaut

Im Repository liegt immer die Offline-Ausgabe. `tools/make_online_edition.py https://server` macht aus einer Kopie auf der Baumaschine die Online-Ausgabe. Das Ergebnis wird nie eingecheckt.

| Was | Workflow (von Hand starten) | Auswahl |
|---|---|---|
| App für Google Play (AAB + APK) | „Destroy Everything Android release (AAB)“ | `edition`: offline oder online |
| Webseite auf GitHub Pages | „Casual games web“ | `edition`: offline oder online |
| Webseite und Server auf Vercel | „Destroy Everything Vercel publish“ | `edition`, `target`, Bestätigungswort |

- Die Online-Ausgabe braucht die Repository-Variable `DE_ONLINE_URL` (https-Adresse des Servers). Ohne sie bricht der Bau ab.
- Der Release-Workflow prüft die fertige Datei: offline ohne, online mit Internet-Berechtigung.
- Keiner dieser Workflows startet von selbst, keiner lädt etwas zu Google hoch.

## Automatische Updates

| Wo | Wie | Stand |
|---|---|---|
| Google Play | Play installiert neue Versionen selbst. Nötig ist nur ein höherer Versionscode. | fertig |
| Webseite | Das Spiel lädt eine neue Fassung im Hintergrund vollständig herunter und startet sie beim nächsten Öffnen. Wer gerade spielt, sieht „UPDATE“ im Menü und kann sofort wechseln. | fertig, mit zwei echten Fassungen im Browser getestet (`tools/web_update_check.js`) |
| Online-Ausgabe | fragt zusätzlich `version.json` auf dem Server ab und zeigt „UPDATE“. Gepflegt wird das im Admin-Dashboard. | fertig, gegen den Testserver geprüft |
| APK von Hand installiert | kann sich nicht selbst aktualisieren; Android und Google Play erlauben das nicht. Eine neue APK mit demselben Schlüssel lässt sich darüber installieren. | so vorgesehen |

Eine Webfassung wird immer ganz oder gar nicht gespeichert. Dateien zweier Fassungen können sich nicht mischen (`deploy/web_worker.js`).

## iPhone

- Die Webversion lässt sich installieren: in Safari öffnen, **Teilen → Zum Home-Bildschirm**. Sie startet dann im Vollbild und ohne Internet. Auf einem echten iPhone ist das noch nicht geprüft.
- Eine App im App Store braucht einen Mac und ein bezahltes Apple-Entwicklerkonto. Das ist nicht gebaut.

## Reihenfolge

1. **Offline-Ausgabe, geschlossener Test (24./25.12.):** braucht Play-Konto, Upload-Schlüssel, Kontakt-E-Mail, Adresse für die Datenschutzerklärung und 12 Tester für 14 Tage.
2. **Offline-Ausgabe öffentlich** nach dem Test.
3. **Server aufsetzen** (nach deiner Freigabe der Kosten): Server und Adresse mieten, dann nach `docs/12_RENDER.md`. Verschlüsselung, Sicherungen, Updates und Zwei-Faktor-Anmeldung sind im Paket enthalten. Die Startliste im Dashboard zeigt, was noch fehlt.
4. **Rechtliches für online:** Datenschutzerklärung (Entwurf: `docs/store/DATENSCHUTZ_ONLINE.md`), Impressum, Nutzungsbedingungen, Formular „Datensicherheit“ bei Google.
5. **Online-Ausgabe** erst in der Testspur, dann als Update für alle.
6. **Echte Käufe** zuletzt: Google-Billing-Baustein in die App, Produkte in der Play Console, Dienstkonto für die Serverprüfung.

## Was für die Online-Ausgabe noch fehlt

- Ein öffentlicher Server. Bisher läuft er nur lokal und in Tests. Live-Arenen brauchen einen dauerhaft laufenden Server, Vercel reicht dafür nicht. Das fertige Paket dafür liegt bereit (`docs/11_SERVER.md`).
- Ein Test der Live-Arena mit echten Menschen, echten Handys und Mobilfunk. Bisher: Bots, Desktop, Browser und eine künstlich verzögerte Leitung.
- Der Google-Billing-Baustein in der App. Bis dahin gibt es nur Testzahlungen, und die sind auf einem öffentlichen Server aus.
- Google-Anmeldung und Kaufprüfung sind gegen nachgebaute Google-Antworten getestet, nicht gegen Google selbst.
- E-Mail-Versand. Ein vergessenes Passwort lässt sich mit dem Wiederherstellungscode oder über den Support zurücksetzen.
- Punkte und Boss-Schaden meldet das Spiel selbst. Der Server begrenzt sie auf mögliche Werte, kann aber nicht jeden Betrug erkennen.
