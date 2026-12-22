# Shader-Vorschau

Führt die echten Shader-Pässe des Spiels aus: DXC übersetzt sie mit den URP-Quellen nach SPIR-V, ein Vulkan-Treiber (Software genügt) rechnet das Bild. Beleuchtung, Umgebung, Schatten und Kamera sind vereinfacht nachgestellt, Nachbearbeitung ist nur ein ACES-Tonemapping.

**Das sind Shader-Vorschauen, keine Unity-Screenshots.** Sie zeigen, ob die Formeln stimmen, nicht wie das fertige Bild in Unity aussieht.

```sh
pip install vulkan numpy pillow          # dazu ein Vulkan-Treiber, etwa mesa-vulkan-drivers
python3 Tools/preview/preview.py characters   # Haut, Haar, Auge, Stoff
python3 Tools/preview/preview.py shiny | sky | water | fx | model heroes/juno
```

Die Bilder landen in `Docs/previews/shader_*.png`.

Weitere Szenen: `sky` (Himmel nach Stunde und Wetter), `shiny` (acht Familien, unten die sparsame Fassung), `water` (Brechung, Tiefe, Schaum, Spiegelung aus dem Bild), `fx` (Muster der Effekte). Nicht abgedeckt: Lichtschächte, Kontaktschatten, Wolkenschatten auf dem Boden, Lampen, Partikelbewegung und alles, was erst die Nachbearbeitung von URP macht.
