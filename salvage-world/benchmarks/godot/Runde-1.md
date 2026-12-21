# Runde 1 – Delta

Godot 4.8 stable, Forward+, GDScript, Jolt, fester Seed 401. Die Erkundung führt vom Hafen über eine ehemalige Hauptstraße in die Altstadt. Im Osten liegt ein Pumpwerk, im Westen die Küste. Die Grenzen liegen bei ±125 m. Ein Teil der Fläche ist Wasser. Tiefe Stellen beenden den Lauf.

Die erste Aufnahme zeigte einen dunklen Start unter den Bäumen. Danach wurden Sonnenwinkel, Sichtachse, Fernmodelle und Schatten angepasst. Die endgültigen Testbilder werden separat abgelegt. Das Modell besteht aus segmentierten, parametrisch geformten Meshes. AnimationTree mischt die vertikale Bewegung der Jacke, Gelenkrotationen entstehen prozedural. Keine Motion-Capture-Daten oder Fuß-IK. Die Kamera nutzt eine Kugelabfrage, freien Orbit, Schulterversatz und Zoom.

Der Headless-Test prüft Boden, Laufen, Sprint, Sprung, Landung, Kisten und Kamerakollision. Das Spielgefühl und die visuelle Freigabe bleiben beim Projektinhaber.

Die explizite Jolt-Konfiguration wurde in Runde 3 gesetzt. Die frühen Durchläufe verwendeten die Projekteinstellung DEFAULT. Für die Schlussprüfung wurden alle Tests mit Jolt wiederholt. Fünf Aufnahmen unter captures/ zeigen das Hauptmenü, die Siedlung, die Stadt, die Küste und das Pumpwerk unter Linux mit Vulkan-Software-Rendering. Die Aufnahmen entstanden vor der letzten Korrektur der Zielbindung, ohne aktives Lock-on.
