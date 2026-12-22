# Geld verdienen und App-Vorbereitung · Plan

Stand 22.12.2026. Dies ist ein **Plan**, nichts davon ist live. Im Spiel gibt es weiterhin keine Käufe und keine Werbung. Alles, was Geld, Konten oder Netzwerk betrifft, wird erst nach deiner ausdrücklichen Freigabe eingebaut bzw. eingeschaltet.

## 1. Grundsätze (bleiben fest)

- Kein Pay-to-Win: Geld kauft Aussehen, Komfort oder Zeitersparnis, nie Stärke in Ranglisten.
- Keine bezahlten Zufallsbelohnungen (keine Lootboxen, keine kaufbaren Truhen).
- Keine Werbung, die einen Lauf unterbricht. Werbung nur freiwillig, gegen eine klar genannte Belohnung.
- Keine Countdown-Tricks, falschen Rabatte oder automatischen Kauf-Popups.
- Jeder Kauf wird serverseitig geprüft, bevor er etwas freischaltet. Lokale Spielstände gelten als unsicher.
- Alles Spielbare bleibt ohne Geld erreichbar.

## 2. Was ist sinnvoll? (Reihenfolge nach Aufwand und Nutzen)

| Stufe | Einnahmequelle | Warum sinnvoll | Aufwand |
|---|---|---|---|
| 1 | **Belohnungsvideos** (freiwillig): Wiederbeleben einmal pro Lauf, ×2 Münzen am Laufende | Bringt Geld auch von Spielern, die nie kaufen. Ist im Spiel schon als Stelle vorbereitet (`core/ads.gd`). | mittel |
| 2 | **Unterstützer-Paket** (einmalig, Vorschlag 3,99 €): Belohnungen der Videos ohne Video + exklusiver Mech-Skin + Name in den Credits | Einfachster Kauf, keine Abo-Logik, fair. | mittel |
| 3 | **Kosmetik** (Vorschlag 0,99–2,99 €): Mech-Skins, Explosionsfarben, Spuren, Rahmen | Reine Optik, passt zu „Zerstörung" sehr gut. | mittel, braucht Grafiken |
| 4 | **Destroyer Pass Premium** pro Saison (Vorschlag 4,99 €) | Wiederkehrende Einnahme mit Saisons. | hoch |

Nicht empfohlen: Münzpakete, Energie-/Wartesysteme, Abos zum Start, Werbebanner.

**Pass:** Die Premium-Spur enthält seit Paket 91 nur noch Aussehen (alle fünf Stufen ein Look), keine Münzen und keine Helden-EP mehr. Damit ist sie fair verkaufbar.

### Katalog im Spiel (Paket 91, `core/cosmetics.gd`)

34 Looks: Mech-Skins, Explosionen, Laser, Auren. 21 davon gibt es durchs Spielen, 13 sind für später vorgesehen. Im Shop kann man jeden Look anprobieren. Die geplanten sind klar als „Geplant … nicht zu kaufen“ beschriftet und lassen sich in dieser Version auf keinem Weg erhalten.

| Produkt (geplant) | Preisvorschlag | Inhalt |
|---|---|---|
| Unterstützer-Paket | 3,99 € | Skin Gründer, Laser Regenbogen, Aura Goldkreis |
| Skin Neon / Magma / Chrom | je 1,99 € | ein Mech-Skin |
| Explosion Neon | 1,99 € | eine Explosion |
| Destroyer Pass Premium | 4,99 € | sechs Looks: Skins und Explosionen Leere und Königlich, Laser Leere, Aura Leere |

Nur gegen erspielte Münzen, Kristalle, Ziele oder Pass-Stufen gibt es alles andere. „Shiny“ wird mit 10 Siegen im jeweiligen Skin erspielt und nie verkauft. Preise und Kennungen stehen gleichlautend in `online/services.py`; ein Test vergleicht beide.

## 3. Grobe Einnahmen-Schätzung (nur Annahmen!)

Keine Zusagen, nur Größenordnungen für die Planung. Echte Werte zeigt erst die Beta.

| Annahme | Wert |
|---|---|
| Belohnungsvideo-Erlös (DE, Android) | etwa 5–20 € pro 1000 angesehene Videos |
| Videos pro aktivem Spieler und Tag | 0,5–2 |
| Anteil Käufer | 1–3 % der aktiven Spieler |
| Google-Gebühr (EWR, seit 30.06.2026) | 10 % Service + 5 % Zahlungsabwicklung bis 1 Mio. $ Umsatz pro Jahr. Von 3,99 € bleiben nach 19 % Umsatzsteuer und Gebühr rund 2,85 €. Vor dem Start in der Play Console prüfen. |

Beispiel 1000 täglich aktive Spieler: Videos etwa 75–1200 € pro Monat, Käufe stark schwankend. Unter 1000 aktiven Spielern lohnt sich Werbung kaum. Darum zuerst Spieler gewinnen (Beta, Store-Seite, Bindung), dann einschalten.

## 4. Was ist jetzt fertig (getestet)

| Teil | Stand |
|---|---|
| **Ladescreen** (`boot.tscn`, `ui/boot_loader.gd`) | Fertig. Erscheint sofort, lädt das Spiel in 14 echten Schritten mit Fortschrittsbalken, zeigt Tipps auf Deutsch und Englisch sowie die Version und blendet weich ins Menü über. Liest die Sprache nur aus dem Spielstand und schreibt nichts. Wenn das Laden scheitert, steht dort eine klare Meldung statt eines endlosen Balkens. Startbild mit Logo, Mech, zwei Sätzen und „Made with Godot“ (`art/boot_splash.png`); der Ladebildschirm zeigt dasselbe Bild. |
| **Update-Hinweis** (`core/update_check.gd`) | Vorbereitet und **ausgeschaltet** (keine Adresse, keine Netzwerkverbindung). Wenn er eingeschaltet wird, erscheint eine neue Version als „Nächstes Ziel" im Menü (kein Popup); ein Tippen darauf öffnet die Store-Seite. |
| **APK und AAB** | Der Release-Workflow baut jetzt beides: das AAB für Google Play und eine installierbare APK mit demselben Schlüssel (siehe 6). |

## 4b. Lokal umgesetzt (Stand 20.12., nur Testserver auf deinem Rechner)

Server und Admin-Dashboard laufen lokal und sind getestet. Anleitung: `online/README.md`.
- **Konto im Spiel** (nur mit Startoption `--online=…`): registrieren, anmelden, Cloud-Speicher hoch- und herunterladen, Konto löschen. Google Play verlangt das Löschen in der App, sobald man Konten anlegen kann.
- **Server:**
  - Cloud-Speicher mit 10 Revisionen und Konfliktschutz.
  - Shop mit Testzahlungen (kein echtes Geld) und Erstattung.
  - Werbe-Belohnungen mit Tageslimit (Protokoll, ohne Anbieter).
  - Wartungsmodus, Neuigkeiten, `version.json`.
  - Sperren und DSGVO-Export.
- **Admin-Dashboard** (`http://127.0.0.1:8080/admin`): Übersicht mit Diagrammen, Spielerverwaltung, Käufe, Werbung, Gilden und Ranglisten, Einstellungen, Admin-Rollen, Protokoll.
- **Nicht echt:**
  - Kein öffentlicher Server.
  - Keine echten Zahlungen.
  - Kein Werbeanbieter.
  - Keine Google-Anmeldung.
  - Kein Passwort-Vergessen per E-Mail.
  - Release-Builds bleiben offline.

## 4c. Vercel vorbereitet (Stand 20.12., noch nicht veröffentlicht)
- Der Server läuft jetzt auch auf Postgres (Neon) und als Vercel-Funktion. Anleitung: `docs/09_VERCEL.md`.
- Veröffentlichen geht nur von Hand, nur von main, nur mit dem Bestätigungswort.
- Neu für den Betrieb im Internet:
  - Zwei-Faktor-Anmeldung für Admins (Authenticator-App);
  - Sperre nach Fehlversuchen, auch für Spieler;
  - beides gilt für alle Server-Instanzen.
- Vercel Hobby ist nur für nicht-kommerzielle Nutzung: vor echten Käufen oder Werbung wird Vercel Pro nötig (kostet, braucht Freigabe).

## 5. Login / Registrierung mit Google (Plan)

Empfehlung: **Google Play Games Services v2 (PGS)**. Das ist kostenlos. Spieler melden sich automatisch mit ihrem Google-Konto an, ein eigenes Registrierungsformular braucht es nicht.

Das bringt PGS:
- Automatische Anmeldung über das Play-Games-Profil.
- **Cloud-Spielstand** (Saved Games): Fortschritt bleibt bei Handywechsel erhalten.
- **Echte Ranglisten** und Erfolge, von Google gehostet, ohne eigenen Server.
- Eine feste Spieler-ID, an die später Käufe geknüpft werden können.

Was dafür nötig ist:
1. Von dir:
   - ein Play-Console-Konto (einmalig 25 $);
   - die App in der Play Console angelegt;
   - Play Games Services eingerichtet (Spielprojekt, OAuth-Client mit dem SHA-1 des App-Signaturschlüssels und des Upload-Schlüssels);
   - Tester eingetragen.
2. Von Claude:
   - das Godot-Plugin für PGS v2 einbauen (Kandidat: „godot-play-game-services", MIT-Lizenz; vor Einbau prüfen, ob es Godot 4.8 unterstützt);
   - Gradle-Build auch für die Test-APK;
   - Anmeldestatus im Menü;
   - Cloud-Speicherung mit Konfliktregel: niemals Fortschritt verlieren, vorher Sicherung anlegen, bei Konflikt den Stand mit mehr Fortschritt nehmen und den anderen als Sicherung behalten;
   - Tests.
3. Web-Version: kein Google-Login, denn das bräuchte einen eigenen Server. Sie bleibt beim lokalen Spielstand.

Ein eigenes Konto mit E-Mail und Passwort wird **nicht** empfohlen. Es bräuchte einen eigenen Server, Passwortverwaltung und mehr Datenschutzpflichten.

## 6. APK, AAB und Updates

**Test-APK zum direkten Installieren**
- Wird bei jeder Online-Prüfung als Artefakt „destroy-everything-android-test" erzeugt.
- Ist mit einem Wegwerf-Schlüssel signiert. Gut zum Ausprobieren, lässt sich aber nicht auf die Play-Version aktualisieren.

**Store-Build**
- Workflow „Destroy Everything Android release (AAB)" manuell starten (Actions → Run workflow).
- Das Ergebnis enthält `DestroyEverything.aab` für die Play Console und `DestroyEverything.apk` mit demselben Schlüssel für Testhandys.
- Der Workflow lädt **nichts** zu Google hoch.

**Upload-Schlüssel**
- Erzeugst du einmalig selbst auf deinem Rechner:
  ```
  keytool -genkeypair -v -keystore upload.keystore -alias upload -keyalg RSA -keysize 2048 -validity 10000
  ```
- Sicher und offline aufbewahren, nie ins Repository legen.
- Dann im Repository unter Settings → Secrets → Actions drei Secrets anlegen:
  - `DE_UPLOAD_KEYSTORE_BASE64` (Inhalt von `base64 -w0 upload.keystore`)
  - `DE_UPLOAD_KEY_ALIAS`
  - `DE_UPLOAD_KEY_PASSWORD`
- In der Play Console „Play App Signing" aktiv lassen. Google verwaltet dann den eigentlichen App-Schlüssel.

**Automatische Updates**
- Android: Google Play installiert Updates automatisch, das ist Standard. Für jede neue Version wird `core/build_info.gd` (VERSION, CODE) und `export_presets.cfg` erhöht; ein Test prüft, dass beides übereinstimmt.
- Optionaler Hinweis „neue Version verfügbar":
  - `core/update_check.gd` ist vorbereitet.
  - Zum Einschalten braucht es eine `version.json` neben der Webversion, die Adresse in `URL`, die Android-Berechtigung INTERNET und einen Satz in der Datenschutzerklärung.
  - Alternative: Googles „In-App Updates" (Play-Core-Plugin) kann das Update direkt im Spiel starten.
- Web: Neue Version nach dem Neuladen der Seite, nur nach deiner Freigabe zur Veröffentlichung.

## 7. Technik für Werbung und Käufe (wenn freigegeben)

**Werbung**
- Google AdMob, kostenlos. Belohnungsvideos über ein Godot-Plugin (Kandidat: „godot-admob-plugin", MIT; Version prüfen).
- Pflicht in der EU: Einwilligungsdialog (Google UMP) vor der ersten personalisierten Werbung. Ohne Einwilligung gibt es nicht personalisierte Werbung.
- Die Belohnung wird nur aus dem bestätigten Belohnungs-Callback vergeben (steht schon so in `core/ads.gd`).
- Höchstgrenzen pro Tag.

**Käufe**
- Google Play Billing über das offizielle Godot-Plugin (godot-sdk-integrations, Version für Godot 4.8 prüfen).
- **Serverseitige Prüfung:** Ein kleiner Server fragt bei Google (Play Developer API) nach, ob der Kauf echt ist, und speichert die Freischaltung an der Spieler-ID.
- Jede Bestätigung nur einmal verbuchen.
- Erstattungen werden berücksichtigt.
- Kostenlose Server-Möglichkeiten gibt es, aber jede Infrastruktur wird erst nach deiner Freigabe angelegt (offene Entscheidung A kostenlos / B bezahlt).

**Altersfreigabe**
- Zielgruppe 13+ oder älter wählen, nicht „Kinder".
- Sonst gelten die strengeren Familienregeln für Werbung.

## 8. Recht und Steuern (bitte mit Fachleuten klären)

Keine Rechtsberatung, nur eine Prüfliste:
- **Händlerstatus in der Play Console** (EU-Digitalgesetz): Wer Geld verdient, muss als Händler Name, Adresse und Kontaktdaten öffentlich angeben.
- **Impressum** und **Datenschutzerklärung** müssen Werbung (AdMob), Play Games und Käufe nennen. Der Entwurf in `docs/store/DATENSCHUTZ.md` wird dann ergänzt und erst auf deine Anweisung veröffentlicht.
- **Gewerbe und Steuer:** Gewerbeanmeldung, Einkommensteuer, ggf. Kleinunternehmerregelung. Bei App-Verkäufen über Google Play führt in der EU in der Regel Google die Umsatzsteuer ab, Werbeeinnahmen laufen anders. Mit Steuerberatung klären.
- **Altersfreigabe** (IARC-Fragebogen in der Play Console): Angaben zu Werbung und Käufen wahrheitsgemäß machen.

## 9. Zeitplan-Vorschlag

| Wann | Was |
|---|---|
| 24./25.12. | Geschlossene Beta: kein Geld, keine Werbung, kein Login. Ladescreen ist dabei. |
| Januar | Play Games Services: Anmeldung, Cloud-Speicher, Ranglisten (nach Einrichtung durch dich) |
| Februar | Belohnungsvideos + Einwilligungsdialog in einer Testspur, Grenzen und Erlöse messen |
| März | Unterstützer-Paket + Kosmetik mit Serverprüfung; Pass-Premium-Spur auf Kosmetik umstellen |
| danach | Saisons des Destroyer Pass, mehr Kosmetik |

## 10. Deine Entscheidungen

1. Hast du schon ein Play-Console-Konto (Privat- oder Organisationskonto)?
2. Play Games Services (Google-Anmeldung, Cloud-Speicher, Ranglisten) einbauen: ja/nein?
3. Belohnungsvideos mit AdMob: ja/nein?
4. Preise für Unterstützer-Paket, Skins und Pass bestätigen oder ändern?
5. Server für Kaufprüfung: A kostenlos (dein Konto) oder B bezahlt?
6. Update-Hinweis (`version.json`) einschalten: ja/nein? Braucht einen Satz in der Datenschutzerklärung.
