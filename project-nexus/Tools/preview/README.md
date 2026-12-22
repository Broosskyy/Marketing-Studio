# Shader-Vorschau

Führt die echten Shader-Pässe des Spiels aus: DXC übersetzt sie mit den URP-Quellen nach SPIR-V, ein Vulkan-Treiber (Software genügt) rechnet das Bild. Beleuchtung, Umgebung, Schatten und Kamera sind vereinfacht nachgestellt, Nachbearbeitung ist nur ein ACES-Tonemapping.

**Das sind Shader-Vorschauen, keine Unity-Screenshots.** Sie zeigen, ob die Formeln stimmen, nicht wie das fertige Bild in Unity aussieht.

```sh
pip install vulkan numpy pillow          # dazu ein Vulkan-Treiber, etwa mesa-vulkan-drivers
python3 Tools/preview/preview.py characters   # Haut, Haar, Auge, Stoff
python3 Tools/preview/preview.py shiny | sky | water | fx | model heroes/juno
```

Die Bilder landen in `Docs/previews/shader_*.png`.
