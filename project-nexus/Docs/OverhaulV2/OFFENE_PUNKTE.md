# Offene Punkte nach 0.3.1

Stand 25. Dezember 2026. **Kein kritischer Fehler bekannt:** In 70 Prüfteilen gab es keinen Absturz und keinen verlorenen Spielstand, und die Kampagne lässt sich bis zum Ende von Akt 1 spielen. Alles hier ist bekannt und in 0.3.1 noch nicht behoben.

**Neue Welten, Figuren und die endgültige Geschichte warten auf deine Entscheidung.** Am vorhandenen Spiel geht es ohne Pause weiter. Womit du anfangen kannst, steht in [deiner Abnahmeliste](ABNAHME.md). Deine Rückmeldung kann die Reihenfolge hier komplett ändern.

## Als Nächstes: Fehler im bestehenden Spiel

| Bereich | Was | Was du davon merkst |
|---|---|---|
| Kamera | Einzelne Sprünge bis rund einen Meter, zwischen Automaten, an Kiosk und Laterne, in zwei von drei Durchgängen je zwei | kurzer Ruck |
| Kamera | Direkt unter dem Riesenboss rückt sie zu nah heran | deine Figur rutscht kurz aus dem Bild |
| Kamera | Tresen im Markt ist von außen durchlässig, das Modell muss geändert werden | mit BASALT kurz ein Blick in die Wand |
| Waffen | BASALT hält GRAVEL, LONGSHORE, ARCLIGHT, TRIAD Form 2 und LARK nicht sauber | Waffe steckt im Arm oder ist verdreht |
| Waffen | Juno mit GRAVEL und LONGSHORE knapp daneben, HALCYON verliert beim Ausweichen die Pumpe der GRAVEL | Hand löst sich kurz |
| Waffen | Arme und Finger wirken beim Zielen gestreckt | sieht steif aus |
| Bewegung | Unterschenkel ruckt bei schnellem Tempowechsel. HALCYON federt kaum mehr als BASALT. Ein Versuch mit kürzerem Bodenkontakt machte sie federnder, ruckte aber beim Anhalten und wurde verworfen | kleiner Ruck, Anzüge fühlen sich ähnlich an |
| Licht | Gegner heben sich in 10 von 108 Ansichten zu wenig ab, sechs davon nachts (0.3.0: 15 und elf) | Gegner spät zu sehen |
| Leistung | Modellwechsel im Atelier dauert zu lange (82 ms, erlaubt 50) | es ruckelt beim Durchblättern |
| Leistung | Berechnung der Griffe 152 statt 150 µs je Figur | nichts |

**Seit 0.3.1 behoben, kommt mit 0.3.2**

- Der Mech Colossus läuft nicht mehr in Hauswände. In zehn Ecken und Wänden stand er vorher in 102 von 3.000 Bildern in einem Haus, jetzt in keinem. Die Kamera bleibt dort frei.
- Füße sinken auf Treppen und Steinen nicht mehr ein. Vorher waren es in acht Szenen 1,5 bis 3,5 cm, jetzt überall unter einem Zentimeter.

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
