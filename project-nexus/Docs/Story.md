# Geschichte

Dieses Dokument trennt zwei Dinge: **Teil 1** beschreibt den ersten Akt, wie er im Code steht und gespielt werden kann. **Teil 2** ist Planung. Davon ist nichts gebaut.

## Teil 1: Akt 1 „Zurück an Absender“ (gebaut)

Neunzehn Jahre nach dem Fold, einem Riss, der Dinge aus anderen Welten bringt, liefert Juno Varr in Meridian Pakete aus. Eins davon öffnet sich von selbst. Sie will nur wissen, wer es verschickt hat.

### Figuren

| Figur | Wer | Ton |
|---|---|---|
| Juno Varr | Kurierin mit Flügelanzug, 27 | trocken, kurz, weicht mit Witzen aus |
| Halcyon | Stimme im Anzug | höflich, genau, komischer, als es zugibt |
| Ondra | Leitet die Zentrale | mürrisch, verlässlich, zählt alles in Porto |
| Teo Marsh | Früher Kurier 44, jetzt auf der falschen Seite | nervös, redet zu viel |
| Rook | Kommissariat | müde, korrekt, siezt Juno |
| Aurel Vane | Der Postmeister | sehr höflich, hat Angst vor Verspätung |

### Die sechs Kapitel

| Kapitel | Was man tut | Bonusziel | Entscheidung |
|---|---|---|---|
| 1 Noch eins | Vorhandener Auftakt: Flug, Riss, Mawgrid. Am Ende fällt der Nahtschlüssel aus dem Paket | Nicht zu Boden gehen | keine |
| 2 Rücksendeadresse | Ondra fragen, Scanner lesen, Spind 44 (optional), mit dem Kestrel den Transporter jagen, Teo stellen | Höchstens zwei Kistentreffer | Teo vertrauen oder drängen, laufen lassen oder überwachen (14 s) |
| 3 Zoll | In den Zollhof von Saltgate, leise oder laut. Drei Hafenarbeiter, Frachtliste, Tresorraum | Kein Alarm | Kassenbuch an Rook, mit fehlenden Seiten, oder verbrennen |
| 4 Unter der Stadt | Ohne Anzug: Spiegel lenken Licht, drei Ventile heben zwei Flöße, Sprungstrecke, die Maschine. Die Energieform wacht auf | Höchstens einmal ins Wasser | Maschine abschalten oder laufen lassen (16 s) |
| 5 Fallende Klötze | Klötze fallen auf eine Straße und werden Boden. Schieben, volle Reihen auflösen, fünf Leute durchbringen, Flieger in Formation | Niemand wird eingeklemmt | Wen man anruft: Rook, Teo oder Ondra (12 s) |
| 6 Der Postmeister | Drei Siegel, ein Stuhl, ein Angebot, das Duell, ein Brief in Junos eigener Handschrift | Unter vier Minuten | Ablehnen, nachfragen oder bluffen (15 s). Danach Zelle oder Entschuldigungstour |

Nach jedem Schritt mit Kontrollpunkt wird gespeichert. Wer scheitert, setzt dort wieder ein. Im Pausenmenü gibt es „Zurück zum Kontrollpunkt“ und „Auftrag verlassen“. Fertige Kapitel lassen sich wiederholen und zahlen dann ein Viertel. Bricht man eine Wiederholung ab, bleibt das alte Ergebnis.

### Folgen, die man sieht

| Entscheidung | Folge |
|---|---|
| Spind 44 gefunden | Teo mag Juno eher |
| Teo frei / überwacht | Andere Wachen im Zollhof. Teo sortiert Schrauben an der Garage oder sitzt bis zum Ende von Kapitel 6 in Rooks Zelle |
| Saltgate leise / laut | Anderer Abgang mit Rook, Vane spricht es auf dem Dach an, die Hafenarbeiterin erzählt es in der Stadt anders |
| Kassenbuch | Verhältnis zu Rook, Zeilen von Vane und Rook, Nachspiel bei Ondra |
| Maschine aus / an | Aus: langsamere Klötze, Vane ruft keine Drohnen. An: schnellere Klötze, aber mehr Energie in Kapitel 5 und volle Ladung im Duell |
| Hilfe in Kapitel 5 | Rook schießt Flieger ab und es kommen weniger. Teo steht mit dem Transporter an einem anderen Ausgang. Ondras Laster räumt die äußere Bahn |
| Vanes Angebot | Nachfragen: Er zögert sieben Sekunden. Bluffen: Er beginnt mit zwölf Prozent weniger Leben |
| Freundschaft | Im Duell hilft Rook mit Scheinwerfern, sonst Teo mit Verbandszeug, wenn sie Juno mögen |
| Vane | In der Zelle, oder er geht am Markt von Tür zu Tür |

### Nebengeschichten

- **Tote Briefe:** Vier Spuren führen zum Dieb alter Briefe. Falsche Vermutungen werden beantwortet, dann darf man neu nachdenken.
- **Drei Töpfe Suppe:** Suppe ausfliegen, ohne zu kleckern. Hinter der dritten Tür wohnt niemand mehr.
- **Erster Platz: ILA:** Drei Batteriezellen für einen alten Automaten, dessen Bestenliste an jemanden erinnert.
- **Einheit Neun möchte nicht:** Eine Drohne will nicht mehr schießen. Öffnet nach Kapitel 3.

### Ereignisse in der Stadt

Hilferuf, gestohlenes Paket und kleiner Riss entstehen beim freien Erkunden in Junos Nähe, immer nur eines. Beginnt ein Auftrag, ein Rennen, die Spielhalle oder ein Umbau, verschwinden sie.

### Aufbau im Code

| Datei | Aufgabe |
|---|---|
| `Core/Campaign.cs` | Regeln ohne Unity: Aufträge, Schritte, Bonusziele, Speicherstand, Beziehungen, Schwierigkeit |
| `Core/CampaignScript.cs` | Alle Kapitel und Nebengeschichten als Daten |
| `Core/CampaignTalks*.cs` | Alle Gespräche |
| `Core/CampaignPuzzles.cs` | Klötze, Wasser, Licht, Verfolgung, Verdacht |
| `Runtime/Story/Director.cs` | Führt Aufträge aus. Schnittstelle für Menüs |
| `Runtime/Story/Conversation.cs` | Gespräche mit Kamera, Antworten, Funk |
| `Runtime/Story/Troops.cs` | Einzige Stelle, die Syndikat und Postmeister auswählt |
| `Runtime/Story/Places.cs` | Orte. Anker der Welt gehen vor, sonst entsteht einfacher Ersatzboden an denselben Koordinaten |
| `Runtime/Story/<Kapitel>.cs` | Je Kapitel eine Szene |
| `Runtime/Story/CityEvents.cs` | Stadtereignisse und Nachspiel der Entscheidungen |

**Für Menüs:** `Director.Chapters()`, `SideQuests()`, `Log()` und `Choices()` liefern Listen, `Play(id)`, `Retry()` und `Abandon()` handeln, `Director.Changed` meldet Änderungen. Wer die Antworten selbst zeichnen will, setzt `Conversation.Panel = false` und nutzt `Asking`, `Left`, `Mark` und `Pick(i)`.

**Stimmen:** Liegt unter `Resources/Voice/<Sprache>/<Gespräch>_<Nummer>` eine Audiodatei, wird sie gespielt und bestimmt die Länge der Zeile. Noch gibt es keine. Bis dahin zählt die Textlänge.

**Eine Zeile ändern:** Das englische Original steht im Code, die deutsche Fassung in `Resources/Data/loc/de_story.json`. Beide müssen angepasst werden, sonst erscheint Englisch.

### Grenzen

- Geprüft mit Bots in der eigenen Simulation (`Tools/sim`) und mit Tests des Regelkerns. **Das ist kein Test in Unity.** Gefühl, Kameraführung, Bild, Ton und die Spieldauer von 45 bis 60 Minuten hat noch niemand gemessen.
- Bots werden an einzelnen Stellen versetzt, zum Beispiel hinter die Wachen in Kapitel 3 und neben die Klötze in Kapitel 5.
- Figuren ohne eigenes Modell nutzen eingefärbte Passanten. Sobald `heroes/ondra` und die anderen vorhanden sind, nimmt das Spiel sie von selbst.

---

## Teil 2: Akte 2 bis 10 (Plan, nicht gebaut)

### Die Wahrheit hinter dem Brief

Der Fold ist kein Unfall, sondern ein Postweg. Jemand hat ihn vor neunzehn Jahren benutzt, um etwas in Sicherheit zu bringen, und seitdem steht er offen. Der Nahtschlüssel ist eine Empfangsbestätigung: Wer ihn trägt, kann entscheiden, ob eine Sendung angenommen oder zurückgeschickt wird. Die Handschrift auf dem Brief ist Junos eigene. Geschrieben hat ihn die Juno des zehnten Akts.

| Akt | Arbeitstitel | Ort | Kern |
|---|---|---|---|
| 2 | Nachsendeantrag | Hochland, Windkraftwerke | Der Schlüssel zeigt Risse an, bevor sie aufgehen. Rook und Juno arbeiten offiziell zusammen. Ein zweiter Träger taucht auf |
| 3 | Annahme verweigert | Überflutete Vororte | Menschen, die nach dem Fold hier gestrandet sind, wollen nicht zurück. Das Syndikat verkauft ihnen Papiere |
| 4 | Porto unbekannt | Erste fremde Welt: Gärten ohne Schwerkraft | Juno verlässt Meridian zum ersten Mal. Der Anzug ist dort nur Kleidung |
| 5 | Einschreiben | Meridian im Winter | Ila Renn ist unter den Verschwundenen, die noch leben. Teo entscheidet sich endgültig für eine Seite |
| 6 | Bitte nicht knicken | Archiv zwischen den Welten | Alle verlorenen Sendungen aller Städte. Halcyon findet die eigene Bauanleitung und den Namen der Person, deren Stimme es trägt |
| 7 | Eilzustellung | Drei Orte zugleich | Der Fold reißt auf. Frühere Entscheidungen bestimmen, wer an welchem Ort hilft |
| 8 | Unzustellbar | Eine Meridian-Fassung ohne Juno | Die Stadt ist ordentlicher und einsamer. Vane ist dort Bürgermeister |
| 9 | Letzte Leerung | Unter dem Concord Plaza | Der Fold braucht einen Absender und einen Empfänger, sonst schließt er alles ein, was er kennt |
| 10 | Zurück an Absender | Die Nacht des Fold | Juno steht in der Nacht vor neunzehn Jahren und schreibt den Brief |

### Das Ende

Juno schreibt den Brief an sich selbst, und damit auch die Zeile „Entschuldige dich bei Aurel für mich“. Danach muss sie den Fold bestätigen. Drei Enden, abhängig von der letzten Wahl und davon, wem sie bis dahin geholfen hat:

- **Annehmen:** Der Postweg bleibt offen und bekommt Regeln. Meridian wird eine Stadt mit Zoll für andere Welten.
- **Zurückschicken:** Der Fold schließt sich. Alle Gestrandeten müssen wählen, auf welcher Seite sie bleiben, und einige Freunde gehen.
- **Nicht unterschreiben:** Nur mit genug Verbündeten. Juno zerbricht den Schlüssel. Niemand entscheidet mehr allein, und niemand weiß, was morgen ankommt.

Keins davon ist das falsche Ende.

### Danach

- **Zustellbezirke:** Jede Woche ein Bezirk mit eigenen Regeln, Rissen und einem Auftraggeber, gemeinsam spielbar.
- **Das Archiv:** Wiederholbarer Ort mit wechselnden Räumen aus Kapitel-Mechaniken wie Licht, Wasser und Klötzen.
- **Neue Runde:** Akt 1 mit dem Wissen aus Akt 10. Andere Gespräche, neue Antworten, gleiche Stadt.
- **Briefe:** Spieler schicken einander kurze Sendungen mit begrenztem Inhalt. Motte trägt sie aus.
