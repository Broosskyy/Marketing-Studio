# Simulation

Führt den echten Spielcode ohne Unity aus. Kleine Nachbauten ersetzen die Unity-Klassen: Szene, Koroutinen, Kollision, Fahrzeugräder, Oberfläche, Eingabe. Darin spielt derselbe automatische Testlauf wie im fertigen Build (`Runtime/Dev/Walkthrough.cs`).

```sh
sh Tools/sim/run.sh                          # alle sechs Teile parallel, knapp eine Minute
PARTS="opening arms" sh Tools/sim/run.sh     # nur einzelne Teile
SIM_SEED=3 sh Tools/sim/run.sh               # anderer Zufall, deckt seltene Fehler auf
```

Sie findet Abstürze, hängende Aufträge, unerreichbare Orte und kaputte Menüs. **Sie ersetzt keinen Test in Unity:** Grafik, Klang, Leistung, Import und das genaue Verhalten der Physik bleiben ungeprüft.

Statt Screenshots schreibt sie JSON-Dateien nach `/tmp/nexus-sim`. Ältere Dateien bleiben dort liegen, also auf das Datum achten.

- `draw_ui.py` zeichnet daraus die Oberfläche und meldet überlaufenden Text.
- `render_scene.py` rendert die Szene mit Blender. Es fehlen Partikel, Wasser und die Shader des Spiels. Solche Bilder sind Kontrollbilder und keine Unity-Screenshots.
