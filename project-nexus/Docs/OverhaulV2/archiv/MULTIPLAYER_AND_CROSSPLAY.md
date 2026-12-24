# Mehrspieler und plattformübergreifendes Spiel

> **Archiv.** Abgelöst am 24. Dezember 2026 durch [MULTIVERSE_MULTIPLAYER_ARCHITECTURE.md](../MULTIVERSE_MULTIPLAYER_ARCHITECTURE.md). Der Text bleibt unverändert als Vorgeschichte.

## Fünf Stufen, die nicht verwechselt werden dürfen

| Stufe | Bedeutung | Stand 0.2.4 |
|---|---|---|
| 1. Lokal nachgestellt | Server läuft als Thread im Spiel, Gegner sind Bots | **vorhanden** |
| 2. Echte Verbindung | getrennte Prozesse, echte UDP-Pakete | **vorhanden, aber nur auf einem Rechner** (`localhost`) |
| 3. Spielbarer Koop | mehrere Menschen, Heimnetz und Internet | **nicht geprüft** |
| 4. Dauerhafte Online-Welt | gemeinsame Orte, die ohne einen weiterlaufen | nicht vorhanden |
| 5. Skalierendes MMORPG | viele Regionen, Übergabe, Betrieb | nicht vorhanden |

**Klartext:** Das Projekt hat heute einen gut gebauten Raum-Server mit fünf Modi und Bots. Es ist kein MMORPG, und kein Mensch hat bisher über ein echtes Netz gegen einen anderen gespielt.

## Was der Server schon kann

Serverautoritative Bewegung und Treffer, Vorhersage beim Client, Rückrechnung bei Schüssen bis 0,3 s, 45 s Zeit zum Wiederverbinden, Räume, Gruppen, Freunde, Chat, Laden, Tausch, Auktion mit doppelter Buchung. Gemessen auf einem Rechner: 64 Testclients in 8 Räumen, Rechenschritt im Median 0,59 ms, 32 kbit/s Empfang je Client. Quelle ist `Docs/Online.md`.

## Was fehlt

| Lücke | Folge | Gehört zu |
|---|---|---|
| Fähigkeiten, Flug, Fahrzeuge und Stadt gibt es online nicht | Online ist ein anderes Spiel als die Kampagne | gemeinsamer Bewegungskern, Phase 1 |
| Jeder bekommt alle Positionen im Raum | Durch-Wände-Sehen möglich, nicht skalierbar | Phase 6 |
| Eigene Verschlüsselung aus bekannten Bausteinen, nicht unabhängig geprüft | darf so nicht öffentlich ins Netz | vor Stufe 3: durch DTLS oder QUIC ersetzen oder prüfen lassen |
| Gastkonto mit Geheimnis in einer Datei | Gerät weg, Konto weg | Phase 6 |
| Keine Berührungssteuerung online | kein Spiel zwischen Handy und PC | Phase 6, Vorarbeit in Phase 1 |

## Schritte

| Schritt | Inhalt | Nachweis |
|---|---|---|
| N1 | Windows-Build gegen Server auf einem **zweiten Gerät im Heimnetz** | 30 Minuten ohne Abbruch, Messwerte |
| N2 | Kampagnen-Bewegung im Online-Raum, dieselbe Motorfassung | gleiche Eingaben ergeben gleiche Bahn auf Client und Server |
| N3 | Koop für zwei: ein Kapitel aus Harrenmark | zwei Menschen beenden es |
| N4 | Handy gegen PC im selben Raum | echtes Gerät, Zeit bis zum Treffer verglichen |
| N5 | Harrenmark als gemeinsame Zone, 40 Bots, dann Menschen | nur Sichtbares gesendet, Rechenschritt P99 unter 20 ms |
| N6 | Übergabe zwischen zwei Regionen | 1.000 Wechsel ohne verlorenen Gegenstand |
| N7 | Gilden, Verlies mit Anmeldung, Weltboss | Lastprobe über echte Leitung |

N1 ist klein und kann jederzeit eingeschoben werden. Dafür brauche ich nur ein zweites Gerät von dir.

## Plattformübergreifend

- **Ein Protokoll, eine Regelfassung.** Unterschiedliche Versionen dürfen sich nicht verbinden. Die Prüfsumme dafür ist vorhanden.
- **Gleiche Welt, getrennte Wettkämpfe.** Abenteuer und Koop mischen Handy und PC. Ranglisten trennen nach Eingabeart.
- **Zielhilfe** gilt für Berührung und Controller, steht in den Regeln des Servers und nicht im Client.
- **Fortschritt** hängt am Konto. Der Einzelspieler-Spielstand bleibt auf dem Gerät und lässt sich später freiwillig übertragen.
- Pakete dürfen von der Bildrate nicht abhängen, damit 30 Bilder am Handy keinen Nachteil bringen.

## Bedingungen vor jeder Öffnung nach außen

Geprüfte Verschlüsselung, Meldeweg und Moderation, Löschung und Auskunft nach DSGVO, geübte Wiederherstellung aus einer Sicherung, Altersfreigabe und **von dir freigegebene laufende Kosten**. Bis dahin entsteht kein öffentlicher Server.
