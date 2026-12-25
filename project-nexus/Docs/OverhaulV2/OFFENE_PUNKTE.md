# Offene Punkte nach 0.3.2

Stand 25. Dezember 2026. **Kein kritischer Fehler bekannt:** Die 70 Prüfteile von 0.3.1 und die 24 auf 0.3.2 wiederholten liefen ohne Absturz und ohne verlorenen Spielstand, und die Kampagne lässt sich bis zum Ende von Akt 1 spielen. Alles hier ist bekannt und in 0.3.2 noch nicht behoben.

**Neue Welten, Figuren und die endgültige Geschichte warten auf deine Entscheidung.** Am vorhandenen Spiel geht es ohne Pause weiter. Womit du anfangen kannst, steht in [deiner Abnahmeliste](ABNAHME.md). Deine Rückmeldung kann die Reihenfolge hier komplett ändern.

## Als Nächstes: Fehler im bestehenden Spiel

| Bereich | Was | Was du davon merkst |
|---|---|---|
| Kamera | Einzelne Sprünge bis rund einen Meter, zwischen Automaten, an Kiosk und Laterne, in zwei von drei Durchgängen je zwei | kurzer Ruck |
| Kamera | Direkt unter dem Riesenboss rückt sie zu nah heran | deine Figur rutscht kurz aus dem Bild |
| Kamera | Tresen im Markt ist von außen durchlässig, das Modell muss geändert werden | mit BASALT kurz ein Blick in die Wand |
| Waffen | BASALT hält GRAVEL (5 von 24 Haltungen), TRIAD Form 2 (2) und LARK (1) nicht sauber | Waffe steckt 1 bis 2 cm im Arm |
| Waffen | Juno mit GRAVEL und LONGSHORE knapp daneben, HALCYON verliert beim Ausweichen die Pumpe der GRAVEL | Hand löst sich kurz |
| Waffen | Arme und Finger wirken beim Zielen gestreckt | sieht steif aus |
| Bewegung | Unterschenkel ruckt bei schnellem Tempowechsel. HALCYON federt kaum mehr als BASALT. Ein Versuch mit kürzerem Bodenkontakt machte sie federnder, ruckte aber beim Anhalten und wurde verworfen | kleiner Ruck, Anzüge fühlen sich ähnlich an |
| Bewegung | HALCYON dreht beim Loslaufen zur Seite kurz mit 727 statt höchstens 720 Grad je Sekunde, in zwei von zwei Läufen. In 0.3.1 bestand diese Prüfung | nichts |
| Kamera | Im Kampf auf offener Straße steckt sie in einzelnen Bildern in einem Körper (2 von 1.780 und 1 von 1.029) | höchstens ein Flackern |
| Licht | Gegner heben sich in 10 von 108 Ansichten zu wenig ab, sechs davon nachts (0.3.0: 15 und elf) | Gegner spät zu sehen |
| Leistung | Modellwechsel im Atelier dauert zu lange (82 ms, erlaubt 50) | es ruckelt beim Durchblättern |
| Leistung | Berechnung der Griffe 152 statt 150 µs je Figur | nichts |

**In 0.3.2 behoben oder verbessert**

- Der Mech Colossus läuft nicht mehr in Hauswände. In zehn Ecken und Wänden stand er vorher in 102 von 3.000 Bildern in einem Haus, jetzt in keinem. Die Kamera bleibt dort frei.
- Füße sinken auf Treppen und Steinen nicht mehr ein. Vorher waren es in acht Szenen 1,5 bis 3,5 cm, jetzt überall unter einem Zentimeter.
- BASALT legt den Schaft höher an die Schulter. Fehlerhaft sind noch 10 statt 19 von 264 Haltungen, und TRIAD Form 2 steckt höchstens 1,1 statt 4,1 cm im Arm. GRAVEL hat dafür beim Gehen, Betrachten und Nachladen neue Fehler, wo vorher das Zielen betroffen war.

**An den Prüfungen selbst**

- Der Prüfteil für Warnzeichen zählt Geschosse mit, die er am Ende selbst wegräumt. Dadurch meldete er zu kurze Warnungen, die es im Spiel nicht gab.
- Ob das auch die zu früh explodierte Granate erklärt, ist nicht belegt. In vier Läufen danach kam sie nicht mehr vor.
- Im Atelier fehlt eine Messung je Modell. Erst damit lässt sich 0.3.0 mit 0.2.4 vergleichen.

## Für 0.4.0: braucht zuerst deine Entscheidung

| Was | Hängt an |
|---|---|
| Ganz neuer Spielbeginn. Der heutige ist in 0.3.1 ruhiger geworden, erzählt aber dieselbe Geschichte | deiner Wahl unter den sechs Einstiegen |
| Geschichte und Bildsprache | [Entscheidungen zu Halt 1](ENTSCHEIDUNGEN_HALT_1.md) |
| Erste drei fremde Wesen und zweite Welt | denselben Entscheidungen |
| Verwandlungen in beliebige Formen ins Spiel bringen | den drei Wesen |
| Stärke der Wesen ausgleichen (Pilot B: eines macht dreimal so viel Schaden) | Menschen, die spielen |
| Schwarm und Wasserwesen heben sich zu wenig ab (Pilot E) | der Bildsprache |
| Ruhiger Lauf für Riesen über 12 m (Pilot G) | der Frage, ob du so große Wesen willst |
| Zehn schwache Entwurfsbilder neu machen | der Vorauswahl |
| Online: dieselbe Bewegung und Kamera wie in der Kampagne | nichts, größerer Umbau |
| Android: erste APK | dem Android-Modul, das deine Administrator-Bestätigung braucht |

## Von keinem Menschen beurteilt

Spielgefühl, Klang, Verständlichkeit, Schwierigkeit und ob es Spaß macht. Handy, Controller am Gerät, andere PCs und Online über ein echtes Netz sind ebenfalls ungetestet.
