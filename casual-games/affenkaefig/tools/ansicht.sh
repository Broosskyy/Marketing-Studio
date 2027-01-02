#!/bin/bash
# Bilder an festen Orten (Liste in godot/tests/ansicht.gd): tools/ansicht.sh <praefix> <orte 1,4,6> [groesse]
# PC-Ansicht: ohne Zusatz (Vulkan, Q=2). Handy-Ansicht: M=gl_compatibility Q=1. Ziel: OUT (sonst /tmp/ansicht)
cd "$(dirname "$0")/../godot" || exit 1; G=${GODOT:-godot}; O=${OUT:-/tmp/ansicht}; mkdir -p "$O"; rm -f "$O/$1"[0-9]*.png "$O/$1.jpg"
[ -f /usr/share/vulkan/icd.d/lvp_icd.json ] && export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
timeout "${T:-900}" xvfb-run -a -s "-screen 0 1400x1000x24" "$G" --path . --rendering-method "${M:-forward_plus}" --fixed-fps 60 --audio-driver Dummy --resolution "${3:-960x540}" -- probe=ansicht q="${Q:-2}" "aus=$O/$1" orte="$2" 2>&1 | grep -E "BILD|SCRIPT|SHADER|error"
python3 - "$O/$1" "$2" <<'P'
import sys, os
from PIL import Image
p, L = sys.argv[1], sys.argv[2].split(','); o = Image.new('RGB', (1924, 542 * ((len(L) + 1) // 2)))
for i, n in enumerate(L):
    if os.path.exists(f'{p}{n}.png'): o.paste(Image.open(f'{p}{n}.png').convert('RGB').resize((960, 540)), (i % 2 * 964, i // 2 * 542))
o.save(p + '.jpg', quality=90); print(p + '.jpg')
P
