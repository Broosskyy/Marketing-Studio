# Der Stern im Nachtzug

Deutschsprachige Kurzgeschichte in sechs Kapiteln für die Vorweihnachtszeit. Der Ausgabestand umfasst ein EPUB und ein PDF mit eigenem Cover. Das verwandte Rätselspiel liegt unter stories/Stern.html.

**Angebotstext**  
Am Heiligabend fehlt der goldene Stern aus der Bahnhofsuhr. Juna hat bis zum Läuten Zeit, ihn zurückzuholen. Drei Schachteln, eine vertauschte Lieferung und eine Kerbe im Metall führen sie auf die Spur einer Frau, deren Name auf keinem Schild steht.

Digitale Kurzgeschichte auf Deutsch. Sechs Kapitel, rund 1.800 Wörter. Geeignet zum Selberlesen oder zum gemeinsamen Vorlesen.

**Ausgaben erstellen**  
Vom Repository-Ordner aus zeichnet `python books/cover.py` das Cover mit Pillow und DejaVu. `pandoc books/nachtzug.md --toc --epub-cover-image=books/nachtzug-cover.jpg -o books/Der-Stern-im-Nachtzug.epub` erzeugt das EPUB. Die PDF-Ausgabe verwendet dieselbe Quelle mit XeLaTeX und einer vorangestellten Coverseite.

EPUB-Inhaltsdateien und Kapitelanzahl wurden technisch geprüft. Das PDF enthält Cover und vollständigen Text. Freigabe und Sichtkontrolle in einer eigenständigen Lese-App stehen aus.

**Leseprobe**  
Die ersten zwei Kapitel stehen als separates EPUB und PDF bereit. Beide Dateien enden vor Kapitel drei. Die Probe eignet sich als kostenloser Einstieg vor dem Verkauf des vollständigen Buchs.

`python books/make_sample.py` erstellt die Probe aus dem Manuskript. `python books/check_editions.py` prüft Kapitelumfang, EPUB-Inhaltsverzeichnis und die PDF-Ausgaben.
