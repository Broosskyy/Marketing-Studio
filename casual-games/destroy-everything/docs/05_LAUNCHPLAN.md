# Launchplan · Ziel: Start der geschlossenen Beta am 24./25.12.2026

Stand 16.12.2026. Danach 14 Tage geschlossener Test mit mindestens 12 Testern (Google-Vorgabe für neue Privatkonten, bitte bei Kontoanlage gegenprüfen), dann öffentliche Veröffentlichung.

## Arbeitsteilung

| Wer | Was |
|---|---|
| Claude | Code, Systeme, Balance, Tests, Einbau der Grafiken, Release-Konfiguration, Store-Texte, Datenschutzerklärung (Entwurf) |
| Du | Grafikwelle 2 erzeugen (`docs/assets/WELLE_02.md`), Konten bei Google/Apple, Upload-Schlüssel erzeugen (nie ins Repo), Tester einladen, Freigaben (Server-Anbieter, Veröffentlichung) |

## Tagesplan

| Tag | Spiel (Claude) | Grafik / du |
|---|---|---|
| Mi 16.12. | ✅ Grafikwelle 2 spezifiziert, Launchplan | Welle 2 starten: Priorität A zuerst (Blätter 1, 2, 5, 6, 7, 8, 9) |
| Do 17.12. | Bossmaterialien + Zerlegen; Kits werden Helden (Level, Sterne) | Welle 2 weiter |
| Fr 18.12. | Heldenfähigkeiten; Fortschrittskurve über alle Modi (Belohnungen, Freischaltungen, Pass) | Welle 2 Priorität B, Einzelbilder (Böden, App-Icon, Store-Grafik) |
| Sa 19.12. | Balance-Simulation aller Modi inkl. Kette/Blitz/Hardcore; Erklärhinweise für neue Modi | – |
| So 20.12. | Welle 2 einbauen (Pipeline), Abenteuerkarte grafisch, Modusbilder, HUD-Knöpfe | Nachlieferungen, falls Blätter unbrauchbar |
| Mo 21.12. | Android-Release: Paketname, Versionscode, Icon, signierter AAB-Build (Schlüssel per Umgebungsvariable), Release-Build ohne Kauf-/Werbe-Platzhalter | Upload-Schlüssel erzeugen |
| Di 22.12. | Server/Cloud-Speicher nach deiner Anbieter-Freigabe; sonst offline-Start | Anbieter entscheiden |
| Mi 23.12. | Gesamttest, Performance auf schwachen Geräten, Store-Screenshots, Store-Texte DE/EN, Datenschutzerklärung | Texte freigeben |
| Do 24.12. / Fr 25.12. | Letzte Fixes, Build hochladen | Konto anlegen, App anlegen, geschlossenen Test starten |

## Feste Regeln bis zum Start

- Kein Merge nach `main` und keine Veröffentlichung ohne deine ausdrückliche Anweisung.
- Keine Käufe/Werbung live zum Beta-Start (Masterplan: serverseitige Kaufprüfung nötig). Platzhalter werden im Release-Build ausgeblendet.
- Kein Pay-to-Win, keine bezahlten Zufallsbelohnungen; Truhen nur erspielt (mit Garantie-Zählung).
- Spielstände dürfen nie beschädigt werden: jede Datenänderung mit Migration bzw. Standardwert und Test.

## Zwei Ausgaben
Zuerst erscheint die Offline-Ausgabe (Einzelspieler, ohne Internet), kurz danach die Online-Ausgabe als Update derselben App: `docs/10_ZWEI_AUSGABEN.md`.

## Offene Entscheidungen

1. iOS gleichzeitig oder später? (braucht Mac oder Mac-Build-Dienst)
2. Server-Anbieter für Cloud-Speicher/Ranglisten (kostenlos vs. bezahlt)
3. Endgültiger App-Name und Paketname (Vorschlag: „Destroy Everything", `com.<dein-name>.destroyeverything`)

## Stand Abend 16.12.
- Werbe-/Kauf-Platzhalter geprüft: ohne Werbeanbieter wird „x2 Münzen" nicht angezeigt; Wiederbeleben heißt ehrlich „einmal pro Lauf" (gratis); Premium-Vorschau ist als „Käufe deaktiviert" beschriftet; ONLINE ist ausgeblendet.
- Belohnungen bei Niederlage fair gedeckelt (Pakete 33), Oberflächengröße + Handy-Layout auf 320–360 dp geprüft (Paket 34, `tools/layout_check.gd`).
- Tests: 1016 Prüfungen grün, UI-Soak 0 Probleme, CI grün.
- Unverändert offen: Grafikwelle 2 (App-Icon, Feature-Grafik final), Entscheidungen 1–3 oben, Kontaktdaten für Datenschutz/Store.

## Stand 20.12. – App-Vorbereitung
- Ladescreen beim Start, Release-Workflow liefert AAB + APK (gleicher Schlüssel).
- Plan für Geld verdienen, Google-Anmeldung (Play Games Services), Updates und Recht: `docs/08_MONETARISIERUNG_UND_APP.md`, mit 6 offenen Entscheidungen. Zum Beta-Start bleibt alles ohne Käufe, Werbung und Login.

## Stand 20.12. – Grafik für den Store
- Startbild neu (Logo, Mech, brennende Stadt, „Made with Godot“). App-Icon (Play + Android adaptiv) und Store-Vorschaubild 1024×500 sind fertig: `docs/store/screenshots/`.
- Noch offen für den Store-Eintrag: Kontakt-E-Mail, Datenschutz-Adresse, Konto bei Google Play, Upload-Schlüssel.

## Stand 21.12.
- Store-Texte DE/EN passen zum aktuellen Spiel. Jede Angabe ist im Code geprüft.
- Erster Start ohne Spielstand geprüft: Startbild, Ladebalken, dann direkt World Eater Stufe 1 mit Kurzanleitung.
- Leistung: Auf Handyauflösung braucht der Grafikchip rund 45 % weniger Zeit pro Bild (Paket 86). Ein Test auf einem echten, schwächeren Handy steht noch aus.
- Datenschutzerklärung stimmt mit dem Build überein: nur Vibration, kein Internet, keine Update-Prüfung. Eine Prüfung im Spieltest wacht darüber.

## Stand 22.12.
- Version 1.0.0-beta.3 (Versionscode 12) mit Skins, Auren, Shiny, Skills und Kampfkraft (Paket 91).
- Version 1.0.0-beta.4 (Versionscode 13): halb so großer erster Aufruf im Browser, Abbrüche beim Laden werden aufgefangen (Paket 103).
- Store-Texte, Datenschutz-Stand und alle Handy-Screenshots (6 je Sprache) passen zu dieser Version.
- Der Shop nennt geplante Preise, verkauft aber nichts. Für den Store-Eintrag gilt weiter: Käufe **Nein**, Werbung **Nein**.
- Fehlt noch von dir, bevor der geschlossene Test starten kann:
  1. Google-Play-Konto (25 $ einmalig) mit angelegter App;
  2. Upload-Schlüssel als Repo-Geheimnisse (sonst kann Google Play die AAB nicht annehmen und Test-APKs lassen sich nicht aktualisieren);
  3. Kontakt-E-Mail und eine Internetadresse für die Datenschutzerklärung;
  4. mindestens 12 Tester für 14 Tage am Stück.
- Noch offen: Test auf einem echten Handy.

## Stand 23.12.
- Die echte App läuft in Emulatoren mit Android 7, 11 und 16. Dabei gefundene Fehler (Frontkamera, Zurück-Taste, fehlende Sicherung) sind behoben: Paket 93 in `docs/04_UMSETZUNG.md`.
- Store-Bilder und Store-Texte sind auf dem Stand vom 23.12. (8 Bilder je Sprache, empfohlene Reihenfolge in `docs/store/STORE_TEXTE.md`).
- Von dir fehlen weiterhin die vier Punkte aus „Stand 22.12.“.
- Auf einem echten Handy noch zu prüfen: flüssiges Spielen, Klang, Vibration, Akku.
- Für den Weg zum geschlossenen Test gibt es eine Schritt-für-Schritt-Anleitung mit allen Antworten: `docs/store/PLAY_CONSOLE.md` (Paket 94).
- Neu im Spiel: Spielstand als Code mitnehmen, Infos für Fehlermeldungen kopieren, Seite „Datenschutz & Lizenzen“ (von Google und der Godot-Lizenz verlangt).
- Zusätzlich von dir gebraucht: Name und Anschrift für die Datenschutzseite. Sie kommen als Repo-Variablen hinein, nicht ins Repo.

## Stand 28.12. – zwei Spiele, beide zur Veröffentlichung vorbereitet

| | Destroy Everything | Block City |
|---|---|---|
| Ordner | `casual-games/destroy-everything` | `casual-games/block-city` |
| Version | 1.0.0-beta.5 (Code 14) | 1.0.0-beta.1 (Code 1) |
| Paketname | `com.broosskyy.destroyeverything` | `com.broosskyy.blockcity` (vorläufig) |
| Format | Hochformat | Querformat |
| Alter (Schätzung) | USK 6 / PEGI 7 | USK 12 / PEGI 12 |
| Online-Ausgabe | vorbereitet, folgt als Update | nein |

**Fertig vorbereitet:** Store-Texte, Bilder, Versionshinweise, Fragebogen-Antworten und Datenschutz für beide. Pakete für Google Play bauen beide per Knopfdruck. Ohne Upload-Schlüssel sind sie mit einem Wegwerf-Schlüssel unterschrieben, Google nimmt sie dann nicht an.

**Reihenfolge**
1. Freigabe: Stand nach `main`, danach die Webseite (GitHub Pages) von Hand veröffentlichen. Block City liegt dort unter `/block-city/`.
2. Endgültigen Namen und Paketnamen von Block City festlegen, Markenrechte beider Namen prüfen.
3. Upload-Schlüssel, Name und Anschrift, Kontakt-E-Mail hinterlegen (`docs/store/PLAY_CONSOLE.md`, Schritt 1), Webseite noch einmal veröffentlichen: jetzt mit Datenschutzseiten.
4. Google-Konto, zwei Apps anlegen, Fragebögen, Store-Einträge, geschlossene Tests.
5. Render einrichten (`docs/12_RENDER.md`), Online-Ausgabe von Destroy Everything als Update nachschieben.

**Weiter offen:** Test beider Spiele auf einem echten Handy, vor allem Tempo und Wärme in Block City.
