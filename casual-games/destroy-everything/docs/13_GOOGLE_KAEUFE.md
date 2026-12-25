# Echte Käufe über Google Play (Anleitung)

Stand 25.12.2026. **Der Einbau ist fertig, verkauft wird nichts.** Es fehlen dein Play-Konto, die Produkte in der Play Console und ein öffentlicher Server.

## Die Pakete

Alle ändern nur das Aussehen. Preise sind Vorschläge und lassen sich ändern.

| Produkt-ID in der Play Console | Name | Preis | Inhalt |
|---|---|---|---|
| `pass_premium_s1` | Destroyer Pass Premium, Saison 1 | 4,99 € | acht Looks auf der Premium-Spur, der erste sofort |
| `supporter_pack` | Unterstützer-Paket | 3,99 € | Gründer-Mech, Regenbogen-Laser, Goldkreis-Aura, Abzeichen |
| `set_solar` | Solar-Set | 4,99 € | Mech, Explosion, Laser, Aura (nur als Set) |
| `set_neon`, `set_magma`, `set_chrome` | Neon-, Magma-, Chrom-Set | je 3,99 € | Mech, Explosion, Laser, Aura |
| `collector_pack` | Sammler-Paket | 8,99 € | die drei Sets Neon, Magma und Chrom |
| `skin_neon`, `skin_magma`, `skin_chrome` | Mech-Skins einzeln | je 1,99 € | ein Mech-Skin |
| `fx_neon`, `fx_magma`, `fx_chrome` | Explosionen einzeln | je 1,99 € | eine Explosion |
| `glow_neon`, `glow_magma`, `glow_chrome` | Laser und Aura | je 1,99 € | ein Laser, eine Aura |
| `event_winter`, `event_blossom`, `event_summer`, `event_halloween` | Event-Sets | je 3,99 € | Mech, Explosion, Aura, nur während des Events |

Dazu gibt es zu jedem Event ein **Geschenk** (`gift_…`): der passende Laser, gratis, einmal pro Spieler. Geschenke brauchen kein Produkt bei Google.

### Aktionen und Events

- **Aktion:** Dashboard → Shop → „Aktion" neben dem Paket. Preis und Zeitraum eintragen, höchstens 31 Tage. Danach gilt der normale Preis von selbst wieder.
- **Trag denselben Aktionspreis für denselben Zeitraum auch in der Play Console ein.** Abgebucht wird immer der Preis von Google. Solange er dort nicht gesenkt ist, zeigt das Spiel keine „AKTION" an.
- **Der alte Preis steht nur durchgestrichen daneben, wenn er in den 30 Tagen vorher wirklich galt.** Das prüft der Server. So wird kein Rabatt vorgetäuscht.
- **„Einzeln gekauft: 5,97 €"** rechnet das Spiel aus den Preisen, die gerade gelten, und zeigt es nur, wenn das Set wirklich billiger ist.
- **Event:** Dashboard → Live-Events → „Vorlage Winter-Event" (oder Frühling, Sommer, Halloween). Speichern genügt: Geschenk und Set erscheinen mit dem Event und verschwinden mit ihm. Gekauftes bleibt.
- **Hinweis im Hauptmenü:** eine Zeile für Geschenk, Event, Aktion oder Neues. Nie ein Fenster. Sie geht weg, sobald der Spieler den Shop gesehen hat, und lässt sich unter Einstellungen abschalten.

Neue Pakete legst du im Dashboard unter „Shop" an. Kostet eines echtes Geld, muss es mit derselben Produkt-ID auch in der Play Console stehen. Fehlt es dort, zeigt das Spiel „GERADE NICHT VERFÜGBAR". Jede Produkt-ID gehört zu genau einem Paket.

**Der Preis kommt von Google.** Auf dem Knopf steht der Preis aus der Play Console, und genau der wird abgebucht. Der Preis im Dashboard ist für deine Übersicht. Änderst du einen, ändere beide.

## So läuft ein Kauf

1. Knopf „KAUFEN • 1,99 €". Google öffnet sein eigenes Kauffenster. Zahlungsdaten bekommen wir nie zu sehen.
2. Das Spiel gibt die Quittung an unseren Server. Der fragt bei Google nach, ob sie echt und bezahlt ist und zu diesem Spielkonto gehört.
3. Erst dann schaltet der Server den Look frei und bestätigt den Kauf bei Google.

| Was schiefgehen kann | Was passiert |
|---|---|
| Abgebrochen | Es wird nichts abgebucht, das Spiel sagt es. |
| Zahlung kommt später (zum Beispiel bar bezahlt) | „ZAHLUNG AUSSTEHEND". Der Look kommt von selbst, sobald bezahlt ist. |
| Unser Server ist gerade weg, die App stürzt ab | Die Quittung wird erneut eingereicht, auch beim nächsten Start. Gelingt das drei Tage lang nicht, gibt Google das Geld zurück. |
| Neues Handy | Anmelden genügt. Der Kauf hängt am Spielkonto. Dazu gibt es „KÄUFE WIEDERHERSTELLEN". |
| Geld bei Google zurückgeholt | Der Server fragt jede Stunde nach und nimmt den Look wieder weg. |
| Dieselbe Quittung in einem anderen Spielkonto | Wird abgelehnt. |

Im Browser und am PC steht „NUR IN DER ANDROID-APP". Dort sieht man die Looks aus der App nach dem Anmelden trotzdem.

## Was du dafür tun musst

Der Reihe nach. Vorher müssen der Server laufen (`docs/12_RENDER.md`) und das Play-Konto geprüft sein.

1. **Zahlungsprofil** in der Play Console anlegen (Händlerkonto). Dort trägst du Gewerbe, Bankkonto und Steuerangaben ein.
2. **Online-Ausgabe hochladen:** auf GitHub unter Actions „Destroy Everything Android release (AAB)" mit `edition: online` starten und das AAB in die Testspur laden. Erst danach lässt Google Produkte zu.
3. **Produkte anlegen:** Play Console → Mit Google Play monetarisieren → Produkte → Einmalkaufprodukte. IDs genau wie in der Tabelle, Typ „Kaufen", Preis eintragen, **aktivieren**.
4. **Schlüssel für den Server:**
   - In der Google Cloud Console ein Projekt anlegen und die „Google Play Android Developer API" einschalten.
   - Dort ein Dienstkonto anlegen und einen Schlüssel als JSON herunterladen.
   - In der Play Console unter „Nutzer und Berechtigungen" die Adresse des Dienstkontos einladen, mit den Rechten „Finanzdaten ansehen" und „Bestellungen und Abos verwalten".
   - Den ganzen Inhalt der JSON-Datei bei Render als `GOOGLE_PLAY_SERVICE_ACCOUNT` eintragen. Danach die Datei löschen. **Nie ins Repository, nie in den Chat.**
   - Google kann bis zu einem Tag brauchen, bis die Rechte gelten. In der Startliste des Dashboards wird „Google Play beantwortet unsere Fragen" grün, sobald alles stimmt.
5. **Testkäufer:** Play Console → Einstellungen → Lizenztest, dort dein Google-Konto eintragen. Diese Käufe kosten nichts und zählen im Dashboard nicht als Einnahme.
6. **Durchspielen:** kaufen, abbrechen, wiederherstellen, in der Play Console erstatten.
7. **Shop öffnen:** Dashboard → Einstellungen → Shop an. Vorher müssen Datenschutztext (Punkt 6 „Käufe") und das Formular „Datensicherheit" (Kaufhistorie) ergänzt sein.

Erstatten machst du immer in der Play Console. Das Dashboard nimmt nur den Look weg, kein Geld geht dadurch zurück.

## Für die Technik

- App: `core/billing.gd`, Shop-Seite in `ui/online_shop.gd`. Server: `online/google_api.py`, `online/services.py`.
- Baustein: offizielles Godot-Plugin 3.3.0 mit Google-Bibliothek 9.1.0 (Google verlangt seit 31.08.2026 mindestens 8). `tools/fetch_billing.sh` baut es aus einem festen Stand, nur für die Online-Ausgabe. Die Offline-Ausgabe enthält es nicht und hat keine Kauf-Berechtigung, der Bau bricht sonst ab.
- Nur bauen, nichts veröffentlichen: derselbe Workflow mit `edition: online-test`.

## Geprüft und nicht geprüft

**Geprüft (25.12.2026):**

- Kaufablauf im echten Spiel mit echtem Server und einem Ersatz für Google (15 Punkte): kaufen, abbrechen, später bezahlen, Server weg, wiederherstellen, fremdes Spielkonto.
- Server-Tests auf SQLite und Postgres, auch für Sets, Aktionen, Event-Pakete und Erstattungen.
- Online-Ausgabe mit dem Google-Baustein auf Android 11 und 14 (Emulator): Sie startet, fragt Google und zeigt die Antwort. Dort war kein Google-Konto angemeldet, darum hieß die Antwort „nicht verfügbar".
- Das AAB der Online-Ausgabe hat die Kauf-Berechtigung, das der Offline-Ausgabe nicht.

**Nicht geprüft:** ein Kauf bei Google selbst, auch kein Testkauf. Das geht erst mit deinem Play-Konto. Auch die Namen der Menüs in der Play Console können inzwischen anders lauten.
