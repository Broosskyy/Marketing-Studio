# Glossar: Englisch und Deutsch

Der englische Satz im Quelltext ist der Schlüssel, die deutschen Sätze liegen nach Themen getrennt in `Unity/Assets/Nexus/Resources/Data/loc/de_*.json`. Diese Seite legt fest, wie die Dinge auf Deutsch heißen. Neue Texte richten sich danach.

## Ton

- **Du.** Das Spiel selbst duzt immer, ebenso Halcyon, Teo, Ondra, Basri, Marisol und Haas. **Sie** sagen nur vier Figuren: der Postmeister Aurel Vane, Captain Rook, Nela und Wim. Juno siezt sie zurück. Eine Figur wechselt die Anrede nie.
- Kurze, ganze Sätze. Hinweise sagen, was zu tun ist: „Zerstöre die Pylonen auf seinem Rücken“, nicht „Pylonen zerstören, um fortzufahren“.
- Knöpfe stehen in der Grundform: „Kaufen“, „Zurück“, „Neue Geschichte“.
- Kein halbes Englisch. Englisch bleiben nur Eigennamen und die unten genannten Wörter.
- Echte Umlaute, „…“ als Anführungszeichen, Leerzeichen vor Einheiten: 35 %, 120 m, 90 km/h. Zahlen schreibt das Spiel selbst: 12.500 und 1,5.
- Zusammensetzungen mit einem Eigennamen bekommen einen Bindestrich: Fold-Kern, Sprinter-Kart.
- Tasten werden nie ausgeschrieben. `[jump]` im Text wird zum Tastenbild der eingestellten Belegung, auf Tastatur, Controller und Touchscreen.

## Welt und Figuren

| Englisch | Deutsch | Hinweis |
|---|---|---|
| the Fold | der Fold | nie „Falte“. Fold-Kern, Fold-Splitter, Fold-Ring, Fold-Geist |
| Undercroft | Unterstadt | |
| Concord Plaza | Concord Plaza | Eigenname |
| the Terraces | die Terrassen | |
| Postmaster | Postmeister | sagt „Sie“ |
| Save, backup | Spielstand, Sicherung | |
| Conductor | Blitzleiter | Boss, nicht „Schaffner“ |
| Warden | Wächter | |
| Brute | Hüne | |
| Lancer | Lanzer | |
| Skitter | Huscher | |
| Kite | Drachen | das Fluggerät |
| Breacher | Brecher | |
| Marksman | Scharfschütze | |
| Juno, Halcyon, Mawgrid, Meridian, Kestrel | unverändert | Eigennamen |

## Anzug, Bewegung, Kräfte

| Englisch | Deutsch | Hinweis |
|---|---|---|
| exosuit / suit | Exoanzug / Anzug | nicht „Exosuit“ |
| Suit up | Anzug anlegen | |
| Ascended form, Ascend | Energieform | |
| Overdrive | Overdrive | bleibt |
| power, powers | Kraft, Kräfte | die vier Plätze 1 bis 4 |
| skill, skill point | Fertigkeit, Fertigkeitspunkt | der Baum im Inventar |
| Ultimate | Ultimate | bleibt |
| boost | Schub | zu Fuß: Rennen |
| dash | Ausweichen | |
| slide / descend | Rutschen / Sinken | |
| grapple line | Greifhaken | |
| block / parry | Blocken / Parieren | |
| Interact | Benutzen | |

## Waffen und Ausrüstung

| Englisch | Deutsch | Hinweis |
|---|---|---|
| Weapon form | Waffenform | bei der Triad |
| Full auto | Dauerfeuer | |
| Reload | Nachladen | |
| Melee | Nahkampf | |
| Grenade | Granate | |
| Med gel | Medigel | |
| Slot | Platz | |
| Paint | Lackierung | Lacke haben deutsche Namen: Kuriercreme, Mitternachtspost, Grünspan, Ofenglut |
| Aura, Trail, Impact | Aura, Spur, Treffer | Mehrzahl: Auren, Spuren, Treffer |
| Companion | Begleiter | |
| Materials, Supplies | Materialien, Vorräte | |
| Ember, Tide, Prism, Fold Core | Glutkern, Gezeitenkern, Prismenkern, Fold-Kern | |
| Common … Mythic | Gewöhnlich, Ungewöhnlich, Selten, Episch, Legendär, Mythisch | |
| Shiny | Shiny | bleibt |
| Namen von Waffen, Klingen und Anzügen | unverändert | Lark, Arclight, Tideblade … |

## Menüs, Fortschritt, Geld

| Englisch | Deutsch | Hinweis |
|---|---|---|
| Credits | Credits | bleibt, „12.500 Credits“ |
| Health / Energy | Gesundheit / Energie | |
| Checkpoint | Kontrollpunkt | |
| Defeats (Zähler) | Besiegt | |
| Defeat (Ergebnis) | Niederlage | |
| Trophies | Trophäen | |
| Journal | Tagebuch | |
| Collection | Sammlung | |
| Workbench, Shop | Werkbank, Laden | |
| Settings, Accessibility | Einstellungen, Bedienhilfen | |
| Resume, Continue | Weiter | |
| Party | Gruppe | |
| Atelier | Atelier | Namen von Clips und Klängen dort sind Dateinamen und bleiben |

## Tasten

Leertaste, Umschalt, Strg, Alt, Tab, Enter, Esc, LMT, RMT, MMT. Knöpfe am Controller: A, B, X, Y, LB, RB, LT, RT.

## Prüfen

`python Tools/loc_check.py` liest ohne Unity jeden Text aus dem Quelltext und meldet, was fehlt, nicht mehr gebraucht wird, doppelt ist, andere Platzhalter oder Tasten hat oder gegen dieses Glossar verstößt. Es endet mit einem Fehler, solange etwas offen ist. Neue Geräusche brauchen einen Namen in `Core/SoundNames.cs`, Zahlen gehen durch `Loc.N`. Ein Text, den kein Spieler sieht, bekommt eine Regel mit Begründung in `Tools/loc_rules.json`. Gemischte Sätze werden nicht im Code zusammengeklebt, sondern mit `Loc.F("{0} of {1} found", a, b)` gebildet, Mehrzahlen mit `{0|point|points}`. Eine weitere Sprache braucht eine Zeile in `Loc.Languages` und ihre Tabellen; `python Tools/loc_check.py --new fr` legt sie leer an. Wie es im Spiel aussieht, prüft der Testteil `texts`.
