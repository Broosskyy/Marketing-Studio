# Weihnachten mit einem Rätsel

Drei Geschichten zum Lesen oder gemeinsamen Spielen. Wählt Kinder, Fantasy oder Erwachsene. Im Spielmodus liest eine Person die Szene vor und alle beraten gemeinsam. Nach der richtigen Antwort geht die Geschichte weiter. Zu jeder Szene lässt sich ein Hinweis öffnen. Im Lesemodus folgen die Auflösungen direkt auf die Szenen.

Die HTML-Datei entpacken und im Browser öffnen. Auf Mobilgeräten die Datei im Browser öffnen, wenn die Dateivorschau keine Schaltflächen ausführt. Das Spiel funktioniert offline. Die Sprache lässt sich oben umstellen, auch mitten in einer Szene.

Zum Erstellen der HTML-Dateien im Projektordner `python christmas/build.py` ausführen. `python christmas/test.py` prüft alle Spiel- und Leseabläufe mit Playwright und Chromium. Die Spielprobe enthält nur die erste Kinderszene. Die vollständige Ausgabe heißt index.html.

Die erweiterte Ausgabe umfasst acht Szenen pro Fall. Die eingebetteten Illustrationen sind auch offline verfügbar. `python christmas/export.py` erstellt die beiden EPUBs, die getrennten Rätsel- und Lösungsblätter und das ZIP-Paket. Die Druckblätter brauchen keine Farbillustrationen. Zum Umbau des illustrierten Covers lässt sich das Originalmotiv über `python christmas/prepare_art.py /pfad/zum/triptychon.png` einlesen.

Die zweisprachigen Werbemotive und Hochkantclips liegen in `marketing/`. `python christmas/promo.py` rendert sie mit Pillow und FFmpeg und erstellt das Werbe-ZIP. Die Texte und vorgesehenen Linkziele stehen in `ops/Weihnachtskampagne.md`.

Im Spielmodus lassen sich die bisher gelösten Spuren aufklappen. Die Wiedereinstiegsposition bleibt je Fall im Browser gespeichert, sofern dieser lokalen Speicher zulässt. Wenn er gesperrt ist, bleibt der Fortschritt während des geöffneten Tabs erhalten. Die Kaufdatei und die Spielprobe führen getrennte Spielstände.

Im Fantasy-Fall lässt sich der Abfahrtsruf auf drei beschrifteten Glocken spielen. Die Beschriftung reicht auch bei stummem Gerät. Im Erwachsenenfall wird die dreistellige Fachnummer über die Tastatur eingegeben. Die Druckblätter bieten für beide Aufgaben Auswahlantworten.
