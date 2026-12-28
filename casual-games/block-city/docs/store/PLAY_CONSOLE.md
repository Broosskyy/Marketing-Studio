# Play Console für Block City

Stand 28.12.2026, Build 1.0.0-beta.1. Entwicklerkonto, Handy-Bestätigung, Händlerstatus und Upload-Schlüssel sind dieselben wie bei Destroy Everything und stehen Schritt für Schritt in `../../../destroy-everything/docs/store/PLAY_CONSOLE.md`. Hier steht nur, was bei diesem Spiel anders ist.

**✅ fertig, 👤 kannst nur du tun.**

1. 👤 **Name und Paketname festlegen.** Vorläufig: „Block City“ und `com.broosskyy.blockcity`. Nach dem ersten Hochladen lässt sich der Paketname nie mehr ändern. Vorher Markenrechte am Namen prüfen.
2. 👤 Variable `BC_PRIVACY_URL` anlegen: die Adresse der Datenschutzerklärung dieses Spiels, nach der Veröffentlichung der Webseite `https://broosskyy.github.io/Marketing-Studio/block-city/datenschutz.html`. `DE_CONTROLLER` und `DE_CONTACT` gelten für beide Spiele.
3. 👤 GitHub → Actions → „Block City Android release (AAB)“ starten. `SIGNING.txt` muss **store** nennen. ✅ Der Lauf prüft Zielversion 36, 16-KB-Speicherseiten, Berechtigungen und die Spieltests und lädt nichts hoch.
4. 👤 Zweite App in der Play Console anlegen: Spiel, kostenlos, Standardsprache Deutsch, dazu Englisch.
5. 👤 Fragebögen ausfüllen:

| Formular | Antwort |
|---|---|
| Datenschutzerklärung | Adresse aus Schritt 2 |
| Werbung | Nein |
| App-Zugriff | Alle Funktionen sind ohne Anmeldung zugänglich |
| Altersfreigabe (IARC) | Kategorie Spiel. Gewalt: **ja**, gegen menschenähnliche Figuren (Roboter), mit Schusswaffen, Explosionen und Fäusten. Kein Blut, keine Verletzungen, die Figuren fallen um. Der Schaden trifft auch Häuser und Autos. Sexuelle Inhalte, Schimpfwörter, Drogen, Glücksspiel: nein. Nutzer können miteinander kommunizieren: nein. Standort teilen: nein. Käufe: nein. Nichts herunterspielen: Falsche Angaben können zur Entfernung der App führen. |
| Zielgruppe | 13–15, 16–17, 18+ (keine Altersgruppe unter 13) |
| Datensicherheit | Keine Daten erhoben, keine Daten geteilt |
| Nachrichten-App, Gesundheit, Finanzen, Behörde, Werbe-ID | jeweils Nein |

6. ✅ Texte und Bilder: `STORE_TEXTE.md`, `screenshots/`.
7. 👤 Geschlossener Test: Bei einem neuen privaten Konto braucht **jede App** ihre eigenen 12 Tester an 14 Tagen ohne Unterbrechung. Dieselben Leute dürfen beide Spiele testen.

Für Fehlermeldungen gibt es in diesem Spiel noch keinen Kopierknopf: Tester sollen Handy-Modell und Android-Version dazuschreiben.
